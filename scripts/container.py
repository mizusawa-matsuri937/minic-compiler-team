"""Container commands. Source stays read-only; only /artifacts holds products."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def execute(*arguments):
    return subprocess.run([str(x) for x in arguments], cwd=ROOT, check=False).returncode


def main():
    parser = argparse.ArgumentParser(description='mini-C Docker runner')
    parser.add_argument('command', choices=('demo', 'test', 'generate', 'compile', 'stage', 'web'))
    parser.add_argument('arguments', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command == 'web':
        return execute(sys.executable, '-B', '-m', 'minic.web', *args.arguments)
    products = Path(os.environ.get('MINIC_ARTIFACTS', '/artifacts'))
    if args.command == 'test':
        return execute(sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-v', *args.arguments)
    if args.command == 'stage':
        return execute(sys.executable, '-B', 'scripts/stage_check.py', *args.arguments)
    frontend = products / 'frontend'
    if args.command in ('generate', 'demo'):
        status = execute(sys.executable, '-B', '-m', 'ccgen', '--lex', 'rules/minic.lex',
                         '--grammar', 'rules/minic.grammar', '--out', frontend)
        if status or args.command == 'generate':
            return status
    if args.command == 'demo':
        return execute(sys.executable, '-B', '-m', 'minic', 'examples/demo.mc',
                       '--frontend', frontend, '--out', products / 'demo', '--run')
    if not args.arguments:
        parser.error('compile 需要源文件路径，例如 examples/demo.mc --run')
    source, *options = args.arguments
    return execute(sys.executable, '-B', '-m', 'minic', source, '--frontend', frontend,
                   '--out', products / Path(source).stem, *options)


if __name__ == '__main__':
    sys.exit(main())
