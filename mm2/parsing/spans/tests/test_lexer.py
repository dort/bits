import dataclasses
import random
import unittest

from spans.tokenizer import (ConfigurationError, LexicalError, LimitError, SourceError,
                             Token, compile_spec, loads_spec, tokenize)
from spans.tokenizer.config import canonical_json_bytes, loads_json
from spans.tests.support import lexical


def scan(text, spec=None, **options):
    return list(tokenize(text, spec or lexical(), namespace="demo", stream_id="s", **options))


class LexerTests(unittest.TestCase):
    def test_longest_match_tie_order_and_repeated_kinds(self):
        compiled = compile_spec({"version": 1, "rules": [
            {"name": "keyword", "literal": "if", "kind": "KEYWORD"},
            {"name": "identifier", "pattern": "[a-z]+", "kind": "WORD"},
            {"name": "space", "literal": " ", "kind": "HSPACE"},
            {"name": "tab", "literal": "\t", "kind": "HSPACE"},
        ]})
        tokens = [r for r in scan("if iffy\tif", compiled) if isinstance(r, Token)]
        self.assertEqual([(t.kind, t.lexeme) for t in tokens],
                         [("KEYWORD", "if"), ("HSPACE", " "), ("WORD", "iffy"),
                          ("HSPACE", "\t"), ("KEYWORD", "if")])

    def test_whitespace_without_a_matching_rule_is_an_error(self):
        compiled = compile_spec({"version": 1, "rules": [
            {"name": "word", "pattern": "[a-z]+", "kind": "WORD"}]})
        with self.assertRaises(LexicalError) as caught:
            scan("abc def", compiled)
        self.assertEqual((caught.exception.offset, caught.exception.line, caught.exception.column),
                         (3, 1, 4))

    def test_unicode_whitespace_and_locations_are_exact(self):
        text = "αλ\t\u00a0\u2003\r\nx\ry\n"
        tokens = [r for r in scan(text) if isinstance(r, Token)]
        self.assertEqual("".join(t.lexeme for t in tokens), text)
        self.assertEqual(tokens[1].lexeme, "\t\u00a0\u2003")
        self.assertEqual(dataclasses.astuple(tokens[2].span), (5, 7, 1, 6, 2, 1))
        self.assertEqual((tokens[-1].span.line_end, tokens[-1].span.column_end), (4, 1))

    def test_astral_and_combining_characters_count_code_points(self):
        compiled = compile_spec({"version": 1, "rules": [
            {"name": "char", "pattern": ".", "flags": ["DOTALL"], "kind": "CHAR"}]})
        text = "😀e\u0301 \r\n"
        tokens = [r for r in scan(text, compiled) if isinstance(r, Token)]
        self.assertEqual([(t.span.char_start, t.span.char_end) for t in tokens],
                         [(i, i+1) for i in range(6)])
        self.assertEqual(tokens[4].span.line_end, 1)
        self.assertEqual(tokens[5].span.line_end, 2)

    def test_random_token_partitions_reconstruct_the_source(self):
        randomizer = random.Random(53)
        for _ in range(100):
            text = "".join(randomizer.choice(("abc", "λ", "123", " ", "\t", "\r\n", "+"))
                           for _ in range(randomizer.randrange(30)))
            tokens = [r for r in scan(text) if isinstance(r, Token)]
            self.assertEqual("".join(t.lexeme for t in tokens), text)
            end = 0
            for token in tokens:
                self.assertEqual(token.span.char_start, end)
                self.assertEqual(text[token.span.char_start:token.span.char_end], token.lexeme)
                end = token.span.char_end
            self.assertEqual(end, len(text))

    def test_zero_width_and_invalid_rules_are_rejected(self):
        bad = [
            {"name": "s", "literal": " "},
            {"name": "s", "literal": " ", "kind": "HSPACE", "skip": False},
            {"name": "s", "pattern": "a*", "kind": "WORD"},
            {"name": "s", "pattern": "[", "kind": "WORD"},
            {"name": "s", "literal": "x", "kind": None},
            {"name": "s", "literal": "x", "kind": "word"},
        ]
        for rule in bad:
            with self.subTest(rule=rule), self.assertRaises(ConfigurationError):
                compile_spec({"version": 1, "rules": [rule]})
        late = compile_spec({"version": 1, "rules": [
            {"name": "zero", "pattern": "(?=x)", "kind": "WORD"},
            {"name": "word", "literal": "x", "kind": "WORD"}]})
        with self.assertRaises(ConfigurationError):
            scan("x", late)

    def test_json_and_fingerprints_preserve_rule_order(self):
        for text in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}'):
            with self.assertRaises(ConfigurationError):
                loads_json(text)
        first = '{"version":1,"rules":[{"name":"space","literal":" ","kind":"A"},{"name":"other","literal":" ","kind":"B"}]}'
        second = first.replace('"A"', '"TEMP"').replace('"B"', '"A"').replace('"TEMP"', '"B"')
        self.assertNotEqual(loads_spec(first).fingerprint, loads_spec(second).fingerprint)
        self.assertEqual(canonical_json_bytes({"text": " \tλ"}), b'{"text":" \\t\\u03bb"}')

    def test_limits_and_surrogates_fail_before_scanning(self):
        with self.assertRaises(LimitError):
            scan("   ", max_chars=2)
        with self.assertRaises(SourceError):
            scan("\ud800")
