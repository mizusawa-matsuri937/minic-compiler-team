"""Workbench integration and resource limits; uses real generated analyzers."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from minic.web import Workbench, limited_run, make_server, validate_request


class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.workbench = Workbench(cls.temp.name)
        cls.server = make_server(cls.workbench, port=0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        cls.workbench.reset()
        cls.temp.cleanup()

    def request(self, path, payload=None, headers=None, raw=None):
        data = raw if raw is not None else None if payload is None else json.dumps(payload).encode('utf-8')
        request = Request(self.url + path, data=data,
                          headers={'Content-Type': 'application/json', **(headers or {})})
        try:
            with urlopen(request, timeout=30) as response:
                return response.status, response.read(), response.headers
        except HTTPError as error:
            return error.code, error.read(), error.headers

    def step(self, payload):
        status, body, _ = self.request('/api/compile', payload)
        self.assertEqual(status, 200, body.decode())
        return json.loads(body)

    def compile(self, source, run=False, **kwargs):
        result = self.step(dict(source=source, **kwargs))
        target = 'output' if run else 'ir'
        while result['status'] == 'ok' and result['stage'] != target:
            result = self.step(dict(session=result['session']))
        return result

    def test_ac02_real_artifacts_and_isolation(self):
        result = self.compile('int x = 7; write(x);')
        self.assertEqual(result['status'], 'ok')
        self.assertTrue(any(t['attr'] == 'x' and t['line'] == 1 and t['col'] == 5 for t in result['tokens']))
        self.assertEqual([item['type'] for item in result['ast']['body']], ['VarDecl', 'Write'])
        self.assertIn('store i32 7', result['ir'])
        self.assertIn('@printf', result['ir'])
        self.assertIn('<svg', result['artifacts']['ast.html'])
        self.assertEqual(result['ir'], result['artifacts']['source.ll'])
        self.assertIsNone(result['execution'])
        self.assertEqual(len(list(Path(self.temp.name).glob('request-*'))), 1)
        self.workbench.reset()
        self.assertEqual(list(Path(self.temp.name).glob('request-*')), [])

    def test_ac03_generator_and_full_demo(self):
        status, body, _ = self.request('/api/info')
        self.assertEqual(status, 200)
        info = json.loads(body)
        self.assertEqual(info['stats']['productions'], 37)
        self.assertGreater(info['stats']['nfa_states'], info['stats']['min_dfa_states'])
        result = self.compile(info['samples'][0]['source'])
        pending, kinds = [result['ast']], set()
        while pending:
            node = pending.pop()
            if isinstance(node, dict):
                if 'type' in node:
                    kinds.add(node['type'])
                pending.extend(node.values())
            elif isinstance(node, list):
                pending.extend(node)
        self.assertTrue({'VarDecl', 'Assign', 'If', 'While', 'Read', 'Write'} <= kinds)
        status, body, _ = self.request('/api/generate', {})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)['stats'], info['stats'])
        for path, expected in [('/report', b'ACTION'), ('/generated/lexer.py', b'def tokenize'),
                               ('/generated/parser.py', b'def parse')]:
            with self.subTest(path=path):
                status, body, _ = self.request(path)
                self.assertEqual(status, 200)
                self.assertIn(expected, body)

    def test_ac04_missing_clang_keeps_ir(self):
        original = self.workbench.clang
        self.workbench.clang = None
        try:
            result = self.compile('write(7);', run=True)
        finally:
            self.workbench.clang = original
        self.assertEqual(result['status'], 'backend_unavailable')
        self.assertTrue(result['tokens'] and result['ast'] and result['ir'])
        self.assertIsNone(result['execution'])

    @unittest.skipUnless(shutil.which('clang'), '需要clang验证机器码执行')
    def test_ac04_demo_o0_o2(self):
        source = json.loads(self.request('/api/info')[1])['samples'][0]['source']
        for level in (0, 2):
            with self.subTest(optimization=level):
                result = self.compile(source, stdin='5\n', optimization=level, run=True)
                self.assertEqual(result['status'], 'ok', result['message'])
                self.assertEqual(result['execution']['stdout'], '15\n120\n1\n')
                self.assertEqual(result['execution']['returncode'], 0)
                self.assertTrue(result['optimized'] and result['assembly'])

    def test_ac05_diagnostics_do_not_reuse_old_results(self):
        self.assertTrue(self.compile('write(7);')['ir'])
        for source, code, line in [('@', 'L001', 1), ('int x = 1', 'P001', 1),
                                   ('int x = 1;\nwrite(missing);', 'S001', 2)]:
            with self.subTest(code=code):
                result = self.compile(source)
                self.assertEqual(result['status'], 'source_error')
                self.assertEqual(result['diagnostics'][0]['code'], code)
                self.assertEqual(result['diagnostics'][0]['line'], line)
                self.assertGreater(result['diagnostics'][0]['col'], 0)
                self.assertEqual(result['ir'], '')
                self.assertIsNone(result['execution'])

    def test_ac06_static_routes_and_headers(self):
        for path, content_type in [('/', 'text/html'), ('/app.js', 'text/javascript'),
                                   ('/style.css', 'text/css'), ('/favicon.svg', 'image/svg+xml')]:
            with self.subTest(path=path):
                status, body, headers = self.request(path)
                self.assertEqual(status, 200)
                self.assertTrue(headers['Content-Type'].startswith(content_type))
                self.assertTrue(body)
                self.assertEqual(headers['X-Content-Type-Options'], 'nosniff')
                self.assertIn("default-src 'self'", headers['Content-Security-Policy'])

    def test_ac07_invalid_payloads(self):
        for payload in [[], {}, {'source': 7}, {'source': 'x' * 32769}, {'source': '\x00'},
                        {'source': '', 'stdin': 'x' * 8193}, {'source': '', 'optimization': True},
                        {'source': '', 'optimization': 9}, {'source': '', 'run': 'true'},
                        {'source': '', 'path': '../../etc/passwd'}]:
            with self.subTest(payload=str(payload)[:100]):
                with self.assertRaises(ValueError):
                    validate_request(payload)
        self.assertEqual(self.request('/api/compile', raw=b'{')[0], 400)
        self.assertEqual(self.request('/api/compile', raw=b'x' * 98305)[0], 413)
        self.assertEqual(self.request('/api/generate', {'out': '/etc'})[0], 400)
        self.assertEqual(self.request('/api/compile', {'source': ''}, {'Content-Type': 'text/plain'})[0], 400)

    def test_ac07_host_origin_and_paths(self):
        self.assertEqual(self.request('/api/compile', {'source': ''}, {'Origin': 'https://example.com'})[0], 403)
        self.assertEqual(self.request('/api/compile', {'source': ''}, {'Sec-Fetch-Site': 'cross-site'})[0], 403)
        self.assertEqual(self.request('/api/info', headers={'Host': 'example.com:8080'})[0], 403)
        for path in ['/../AGENTS.md', '/generated/../../AGENTS.md', '/generated/%2e%2e/AGENTS.md',
                     '/minic/web.py', '/out', '/api/unknown']:
            self.assertEqual(self.request(path)[0], 404, path)

    def test_ac07_concurrent_request_rejected_then_recovers(self):
        self.workbench.lock.acquire()
        try:
            self.assertEqual(self.request('/api/compile', {'source': ''})[0], 429)
        finally:
            self.workbench.lock.release()
        self.assertEqual(self.compile('write(1);')['status'], 'ok')

    def test_ac07_timeout_output_and_recovery(self):
        result = limited_run([sys.executable, '-c', 'while True: pass'], self.temp.name, timeout=.1)
        self.assertEqual(result['reason'], 'timeout')
        result = limited_run([sys.executable, '-c', 'import sys; sys.stdout.write("x" * 300000)'], self.temp.name)
        self.assertEqual(result['reason'], 'output_limit')
        self.assertLessEqual(len(result['stdout']), 131072)
        self.assertEqual(self.compile('write(2);')['status'], 'ok')

    @unittest.skipUnless(shutil.which('clang'), '需要clang验证运行约束')
    def test_ac07_runtime_limits_and_recovery(self):
        for source, expected in [('while (1) {}', 'timeout'),
                                 ('while (1) { write(123456789); }', 'output_limit')]:
            with self.subTest(expected=expected):
                result = self.compile(source, run=True)
                self.assertEqual(result['status'], expected)
                self.assertEqual(result['execution']['reason'], expected)
        self.assertEqual(self.compile('write(3);', run=True)['execution']['stdout'], '3\n')

    @unittest.skipUnless(shutil.which('clang'), '需要clang验证最后阶段')
    def test_ac11_stages_execute_once_and_only_on_continue(self):
        from minic import irgen
        with patch.object(self.workbench.lexer, 'tokenize', wraps=self.workbench.lexer.tokenize) as lex, \
                patch.object(self.workbench.analyzer, 'parse', wraps=self.workbench.analyzer.parse) as parse, \
                patch('minic.web.irgen.generate', wraps=irgen.generate) as ir, \
                patch('minic.web.limited_run', wraps=limited_run) as processes:
            result = self.step(dict(source='int x = 7; write(x);'))
            session = result['session']
            self.assertEqual(result['stage'], 'tokens')
            self.assertEqual(result['next_stage'], 'ast')
            self.assertEqual(set(result['artifacts']), {'tokens.txt', 'tokens.json'})
            self.assertIsNone(result['ast'])
            self.assertEqual(result['ir'], '')
            self.assertEqual((lex.call_count, parse.call_count, ir.call_count, processes.call_count), (1, 0, 0, 0))
            result = self.step(dict(session=session))
            self.assertEqual(result['stage'], 'ast')
            self.assertTrue(result['ast'])
            self.assertEqual(result['ir'], '')
            self.assertEqual((lex.call_count, parse.call_count, ir.call_count, processes.call_count), (1, 1, 0, 0))
            result = self.step(dict(session=session))
            self.assertEqual(result['stage'], 'ir')
            self.assertIn('store i32 7', result['ir'])
            self.assertIsNone(result['execution'])
            self.assertEqual((lex.call_count, parse.call_count, ir.call_count, processes.call_count), (1, 1, 1, 0))
            result = self.step(dict(session=session))
            self.assertEqual(result['stage'], 'output')
            self.assertEqual(result['completed'], ['tokens', 'ast', 'ir', 'output'])
            self.assertIsNone(result['next_stage'])
            self.assertEqual(result['execution']['stdout'], '7\n')
            self.assertEqual((lex.call_count, parse.call_count, ir.call_count, processes.call_count), (1, 1, 1, 2))
            self.assertEqual(len(result['artifacts']), 9)

    def test_ac11_reset_and_generator_replace_session(self):
        result = self.step(dict(source='write(1);'))
        old_directory = self.workbench.session['directory']
        replacement = self.step(dict(source='write(2);'))
        self.assertNotEqual(result['session'], replacement['session'])
        self.assertFalse(old_directory.exists())
        self.assertEqual(self.request('/api/compile', dict(session=result['session']))[0], 400)
        self.assertEqual(self.request('/api/generate', {})[0], 200)
        self.assertEqual(self.request('/api/compile', dict(session=replacement['session']))[0], 400)
        result = self.compile('')
        self.assertEqual(result['status'], 'ok')
        self.assertEqual(result['ast']['body'], [])

    def test_ac11_error_stops_at_its_stage(self):
        for source, stage, code in [('@', 'tokens', 'L001'), ('int x = 1', 'ast', 'P001'),
                                     ('write(missing);', 'ir', 'S001')]:
            with self.subTest(stage=stage):
                result = self.compile(source)
                self.assertEqual(result['stage'], stage)
                self.assertEqual(result['diagnostics'][0]['code'], code)
                self.assertIsNone(result['next_stage'])
                self.assertEqual(self.request('/api/compile', dict(session=result['session']))[0], 400)
