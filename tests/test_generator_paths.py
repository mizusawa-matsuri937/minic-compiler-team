"""Input protection and all-output preflight at both generator entry points."""
import tempfile
from pathlib import Path
import unittest
from support import generate, python


class GeneratorPathTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.lex = self.root / 'input.lex'
        self.grammar = self.root / 'input.grammar'
        self.lex.write_text('X x\n', encoding='utf-8')
        self.grammar.write_text('S -> X\n', encoding='utf-8')

    def rejected(self, out, lex=None, grammar=None):
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        result = generate(out, lex or self.lex, grammar or self.grammar)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('路径冲突', result.stderr)
        self.assertEqual({p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}, before)

    def test_ac01_lexical_input_named_as_output(self):
        lex = self.root / 'lexer.py'
        lex.write_bytes(self.lex.read_bytes())
        self.rejected(self.root, lex=lex)

    def test_ac01_grammar_input_named_as_output(self):
        grammar = self.root / 'report.html'
        grammar.write_bytes(self.grammar.read_bytes())
        self.rejected(self.root, grammar=grammar)

    def test_ac01_symlink_to_input_is_preserved(self):
        (self.root / 'parser.py').symlink_to(self.grammar)
        self.rejected(self.root)

    def test_ac01_hardlink_to_input_is_preserved(self):
        (self.root / 'lexer.py').hardlink_to(self.lex)
        self.rejected(self.root)

    def test_ac01_output_alias_and_late_directory_preflight(self):
        for variant in ('alias', 'directory'):
            with self.subTest(variant=variant), tempfile.TemporaryDirectory() as d:
                out = Path(d)
                (out / 'lexer.py').write_text('keep', encoding='utf-8')
                if variant == 'alias':
                    (out / 'report.html').symlink_to(out / 'lexer.py')
                else:
                    (out / 'report.html').mkdir()
                result = generate(out, self.lex, self.grammar)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual((out / 'lexer.py').read_text(encoding='utf-8'), 'keep')
                self.assertFalse((out / 'parser.py').exists())

    def test_ac01_lexcli_protection_and_normal_regeneration(self):
        lex = self.root / 'lexer.py'
        lex.write_bytes(self.lex.read_bytes())
        result = python('-m', 'ccgen.lexcli', '--lex', lex, '--out', self.root)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(lex.read_bytes(), b'X x\n')
        out = self.root / 'good'
        for _ in range(2):
            result = generate(out, self.lex, self.grammar)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(list(out.iterdir())), 5)
