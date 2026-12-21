"""Local classroom workbench. Reuses the real generator and compiler CLI."""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from . import frontend, semantic, astviz, irgen, backend
from .diagnostics import parse_diagnostic

ROOT = Path(__file__).resolve().parents[1]
MAX_BODY = 96 * 1024
MAX_SOURCE = 32 * 1024
MAX_STDIN = 8 * 1024
MAX_OUTPUT = 128 * 1024
COMPILE_SECONDS = 20
RUN_SECONDS = 3
STATIC = {'/': ('index.html', 'text/html'),
          '/app.js': ('app.js', 'text/javascript'),
          '/style.css': ('style.css', 'text/css'),
          '/favicon.svg': ('favicon.svg', 'image/svg+xml')}
GENERATED = {'lexer.py', 'parser.py', 'lexer_tables.json', 'parser_tables.json'}
STAGES = ('tokens', 'ast', 'ir', 'output')


def stop_process(process):
    """Also stop clang children when a compiler request exceeds its budget."""
    if os.name == 'nt':
        subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.wait()


def limited_run(arguments, directory, stdin='', timeout=COMPILE_SECONDS):
    """Files bound memory use; a short poll bounds disk use and runtime."""
    with tempfile.TemporaryFile() as incoming, tempfile.TemporaryFile() as output, \
            tempfile.TemporaryFile() as errors:
        incoming.write(stdin.encode('utf-8'))
        incoming.seek(0)
        started = time.monotonic()
        process = subprocess.Popen([str(x) for x in arguments], cwd=directory,
                                   stdin=incoming, stdout=output, stderr=errors,
                                   start_new_session=os.name != 'nt',
                                   env=dict(os.environ, PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1'))
        reason = None
        while True:
            finished = process.poll() is not None
            if os.fstat(output.fileno()).st_size + os.fstat(errors.fileno()).st_size > MAX_OUTPUT:
                reason = 'output_limit'
            elif not finished and time.monotonic() - started > timeout:
                reason = 'timeout'
            if reason:
                if not finished:
                    stop_process(process)
                break
            if finished:
                break
            time.sleep(0.01)
        output.seek(0)
        errors.seek(0)
        return dict(returncode=process.returncode, reason=reason,
                    stdout=output.read(MAX_OUTPUT).decode('utf-8', errors='replace'),
                    stderr=errors.read(MAX_OUTPUT).decode('utf-8', errors='replace'))


def validate_request(payload):
    if not isinstance(payload, dict):
        raise ValueError('请求必须是 JSON 对象')
    if set(payload) == {'session'}:
        if not isinstance(payload['session'], str):
            raise ValueError('session 必须是文本')
        return
    if set(payload) - {'source', 'stdin', 'optimization'}:
        raise ValueError('请求包含不支持的参数')
    source, stdin = payload.get('source'), payload.get('stdin', '')
    level = payload.get('optimization', 2)
    if not isinstance(source, str) or not isinstance(stdin, str):
        raise ValueError('source 和 stdin 必须是文本')
    if '\x00' in source or '\x00' in stdin:
        raise ValueError('源码和输入不能包含 NUL 字符')
    if len(source.encode('utf-8')) > MAX_SOURCE or len(stdin.encode('utf-8')) > MAX_STDIN:
        raise ValueError('源码最多 32 KiB，标准输入最多 8 KiB')
    if type(level) is not int or level not in (0, 1, 2, 3):
        raise ValueError('optimization 必须为 0–3 的整数')
    return source, stdin, level


class Workbench:
    def __init__(self, directory, clang='clang'):
        self.directory = Path(directory)
        self.frontend = self.directory / 'frontend'
        self.clang = shutil.which(clang)
        self.lock = threading.Lock()
        self.lex = self.parser = None
        self.session = None
        self.generate()

    def reset(self):
        if self.session:
            self.session['temporary'].cleanup()
            self.session = None

    def generate(self):
        self.reset()
        result = limited_run([sys.executable, '-B', '-m', 'ccgen', '--lex', ROOT / 'rules/minic.lex',
                              '--grammar', ROOT / 'rules/minic.grammar', '--out', self.frontend], ROOT)
        if result['returncode'] or result['reason']:
            raise RuntimeError('生成分析器失败：' + result['stderr'] + (result['reason'] or ''))
        self.lex = json.loads((self.frontend / 'lexer_tables.json').read_text(encoding='utf-8'))
        self.parser = json.loads((self.frontend / 'parser_tables.json').read_text(encoding='utf-8'))
        self.lexer, self.analyzer = frontend.load(self.frontend)
        return dict(stats=self.stats())

    def stats(self):
        return dict(self.lex['stats'], lr1_states=self.parser['states'],
                    productions=len(self.parser['productions']) - 1,
                    conflicts=len(self.parser['conflicts']))

    def info(self):
        return dict(stats=self.stats(), backend=bool(self.clang), python=sys.version.split()[0],
                    limits=dict(source=MAX_SOURCE, stdin=MAX_STDIN, runtime=RUN_SECONDS),
                    rules=dict(lex=(ROOT / 'rules/minic.lex').read_text(encoding='utf-8'),
                               grammar=(ROOT / 'rules/minic.grammar').read_text(encoding='utf-8')),
                    samples=[
                        dict(id='demo', name='完整演示 · 求和与阶乘', stdin='5\n',
                             description='声明、赋值、分支、循环、输入输出；输入 5，输出 15、120、1。',
                             source=(ROOT / 'examples/demo.mc').read_text(encoding='utf-8')),
                        dict(id='arithmetic', name='表达式 · 运算优先级', stdin='',
                             description='先乘除后加减，对照 AST 与 LLVM IR。',
                             source='// 先乘后加，结果为 7\nint x = 1 + 2 * 3;\nwrite(x);\n'),
                        dict(id='scope', name='作用域 · 同名变量', stdin='',
                             description='内层变量不影响外层，输出 2、1。',
                             source='int x = 1;\n{\n    int x = 2;\n    write(x);\n}\nwrite(x);\n'),
                        dict(id='error', name='错误定位 · 未声明变量', stdin='',
                             description='第 2 行使用未声明变量，观察语义诊断。',
                             source='int x = 1;\nwrite(missing);\n')])

    def compile(self, payload):
        settings = validate_request(payload)
        if settings is not None:
            self.reset()
            source, stdin, level = settings
            temporary = tempfile.TemporaryDirectory(prefix='request-', dir=self.directory)
            directory = Path(temporary.name)
            (directory / 'source.mc').write_text(source, encoding='utf-8')
            self.session = dict(temporary=temporary, directory=directory, source=source,
                                stdin=stdin, level=level, index=0,
                                result=dict(session=uuid.uuid4().hex, status='ok', tokens=[], ast=None,
                                            ir='', optimized='', assembly='', diagnostics=[],
                                            execution=None, artifacts={}))
        elif not self.session or payload['session'] != self.session['result']['session']:
            raise ValueError('流程已重置，请重新运行')
        session = self.session
        result = session['result']
        if result['status'] != 'ok' or session['index'] == len(STAGES):
            raise ValueError('请重新开始')
        started = time.monotonic()
        stage = STAGES[session['index']]
        directory = session['directory']
        result['stage'] = stage

        def save(name, content):
            (directory / name).write_text(content, encoding='utf-8')
            result['artifacts'][name] = content

        def save_json(name, value):
            save(name, json.dumps(value, ensure_ascii=False, indent=2) + '\n')

        if stage == 'tokens':
            tokens, errors = self.lexer.tokenize(session['source'].removeprefix('\ufeff'))
            result['tokens'] = tokens
            result['diagnostics'] = errors
            save_json('tokens.json', dict(tokens=tokens, errors=errors))
            save('tokens.txt', self.lexer.tokens_text(tokens))
        elif stage == 'ast':
            try:
                tree = self.analyzer.parse(result['tokens'])
                result['ast'] = tree
                save('ast.json', self.analyzer.json_text(tree))
                for suffix, render in [('txt', astviz.text_tree), ('html', astviz.html_tree), ('dot', astviz.dot_tree)]:
                    save('ast.' + suffix, render(tree))
            except self.analyzer.ParseError as error:
                result['diagnostics'] = [parse_diagnostic(error)]
        elif stage == 'ir':
            tree = json.loads(result['artifacts']['ast.json'])
            result['diagnostics'] = semantic.check(tree)
            if not result['diagnostics']:
                result['ir'] = irgen.generate(tree, 'source.mc')
                save('source.ll', result['ir'])
        else:
            self.build_and_run(session)
        if result['diagnostics']:
            result.update(status='source_error', message='请修改标出的错误')
        elif result['status'] == 'ok':
            session['index'] += 1
            result['message'] = {'tokens': '词法分析完成', 'ast': '语法分析完成',
                                 'ir': 'IR 已生成', 'output': '运行完成'}[stage]
        result.update(completed=list(STAGES[:session['index']]),
                      next_stage=STAGES[session['index']] if result['status'] == 'ok' and session['index'] < len(STAGES) else None,
                      elapsed_ms=round((time.monotonic() - started) * 1000))
        return result

    def build_and_run(self, session):
        result, directory = session['result'], session['directory']
        if not self.clang:
            result.update(status='backend_unavailable', message='未找到 clang，请用 Docker 启动网页')
            return
        compilation = limited_run([sys.executable, '-B', '-c',
                                  'from minic.backend import build; import sys; build(sys.argv[1], int(sys.argv[2]), sys.argv[3])',
                                  directory / 'source.ll', session['level'], self.clang], ROOT)
        if compilation['reason'] or compilation['returncode']:
            result.update(status=compilation['reason'] or 'backend_error',
                          message=compilation['stderr'][-2000:] or '编译未完成')
            return
        paths = backend.output_paths(directory / 'source.ll')
        for field in ('optimized', 'assembly'):
            content = paths[field].read_text(encoding='utf-8')
            result[field] = result['artifacts'][paths[field].name] = content
        execution = limited_run([paths['executable']], directory, stdin=session['stdin'], timeout=RUN_SECONDS)
        result['execution'] = execution
        if execution['reason']:
            result.update(status=execution['reason'], message={
                'timeout': '运行超过 3 秒，请检查循环条件',
                'output_limit': '输出过多，请检查循环中的 write'}[execution['reason']])
        elif execution['returncode']:
            result.update(status='runtime_error', message=f"程序退出码 {execution['returncode']}")


class Handler(BaseHTTPRequestHandler):
    server_version = 'MiniC/1.0'

    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def send_content(self, status, content, mime, *, attachment=None):
        if isinstance(content, str):
            content = content.encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('X-Frame-Options', 'SAMEORIGIN')
        if mime != 'text/html' or self.path != '/report':
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; "
                             "img-src 'self' blob:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'self'")
        if attachment:
            self.send_header('Content-Disposition', f'attachment; filename="{attachment}"')
        self.end_headers()
        try:
            self.wfile.write(content)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def send_json(self, status, value):
        self.send_content(status, json.dumps(value, ensure_ascii=False), 'application/json')

    def valid_host(self):
        authority = self.headers.get('Host', '')
        try:
            parsed = urlsplit('http://' + authority)
            return (parsed.hostname in ('localhost', '127.0.0.1', '::1')
                    and parsed.port == self.server.server_port and not parsed.username
                    and not parsed.password and parsed.netloc == authority)
        except ValueError:
            return False

    def do_GET(self):
        if not self.valid_host():
            return self.send_json(403, dict(error='仅允许本机访问'))
        path = urlsplit(self.path).path
        if path in STATIC:
            name, mime = STATIC[path]
            return self.send_content(200, (ROOT / 'web' / name).read_bytes(), mime)
        if path == '/api/info':
            return self.send_json(200, self.server.workbench.info())
        if path == '/report':
            return self.send_content(200, (self.server.workbench.frontend / 'report.html').read_bytes(), 'text/html')
        if path.startswith('/generated/') and path.removeprefix('/generated/') in GENERATED:
            name = path.removeprefix('/generated/')
            return self.send_content(200, (self.server.workbench.frontend / name).read_bytes(),
                                     'text/plain', attachment=name)
        self.send_json(404, dict(error='页面不存在'))

    def do_POST(self):
        if not self.valid_host():
            return self.send_json(403, dict(error='仅允许本机访问'))
        origin = self.headers.get('Origin')
        if origin and origin != 'http://' + self.headers.get('Host', ''):
            return self.send_json(403, dict(error='不允许跨源请求'))
        if self.headers.get('Sec-Fetch-Site') in ('cross-site', 'same-site'):
            return self.send_json(403, dict(error='请从本机演示页面发起请求'))
        path = urlsplit(self.path).path
        if path not in ('/api/compile', '/api/generate'):
            return self.send_json(404, dict(error='接口不存在'))
        try:
            if self.headers.get_content_type() != 'application/json' or self.headers.get('Transfer-Encoding'):
                raise ValueError('请使用 application/json 请求')
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= MAX_BODY:
                return self.send_json(413, dict(error='请求需为非空 JSON，且不超过 96 KiB'))
            payload = json.loads(self.rfile.read(size).decode('utf-8'))
            if path == '/api/compile':
                validate_request(payload)
            elif payload != {}:
                raise ValueError('生成接口不接受自定义路径或参数')
        except (ValueError, UnicodeError, RecursionError) as error:
            return self.send_json(400, dict(error=str(error)))
        if not self.server.workbench.lock.acquire(blocking=False):
            return self.send_json(429, dict(error='正在处理上一个任务，请稍后重试'))
        try:
            result = (self.server.workbench.compile(payload) if path == '/api/compile'
                      else self.server.workbench.generate())
            self.send_json(200, result)
        except ValueError as error:
            self.send_json(400, dict(error=str(error)))
        except (OSError, RuntimeError, RecursionError) as error:
            self.send_json(500, dict(error=str(error)[-2000:]))
        finally:
            self.server.workbench.lock.release()


def make_server(workbench, host='127.0.0.1', port=8080):
    server = ThreadingHTTPServer((host, port), Handler)
    server.workbench = workbench
    return server


def main():
    parser = argparse.ArgumentParser(description='mini-C 本地绿色编译实验台')
    parser.add_argument('--host', choices=('127.0.0.1', '0.0.0.0'), default='127.0.0.1',
                        help='容器使用 0.0.0.0；只向宿主 127.0.0.1 发布端口')
    parser.add_argument('--port', type=int, default=8080)
    parser.add_argument('--clang', default='clang')
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error('port 必须在 1–65535 之间')
    try:
        with tempfile.TemporaryDirectory(prefix='minic-web-') as directory:
            workbench = Workbench(directory, args.clang)
            with make_server(workbench, args.host, args.port) as server:
                print(f'mini-C 编译实验台 http://127.0.0.1:{args.port}', flush=True)
                print('按 Ctrl+C 停止；运行上限 3 秒；仅用于本机演示。', flush=True)
                try:
                    server.serve_forever()
                except KeyboardInterrupt:
                    pass
        return 0
    except (OSError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
