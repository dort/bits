import os
import random
import subprocess

from spans.grammarc import parse_facts
from spans.tokenizer import (BundleReader, OutputError, SourcePiece, compile_spec,
                             decode_lexeme, encode_lexeme, iter_mm2, source_records,
                             write_bundle)
from spans.tests.support import TempCase, envelope


class ReadableValueTests(TempCase):
    def test_ordinary_values_are_unquoted_unicode_atoms(self):
        spec = compile_spec({"version": 1, "rules": [
            {"name": "text", "pattern": ".+", "kind": "TEXT"}]})
        for value in ("abc", "β", "alpha", "123"):
            with self.subTest(value=value):
                facts = "".join(iter_mm2(envelope(value, spec)))
                self.assertIn(f"(span-value-part demo s 0 {len(value)} 0 {value})\n", facts)
                self.assertNotIn("h" + value.encode("utf-8").hex(), facts)
                self.assertNotIn('"', facts)
                self.assertNotIn("'", facts)

    def test_named_runs_preserve_order_and_distinguish_literal_names(self):
        text = "SPACE  \t\r\nβ($x);\\\"'\u00a0\x1c"
        byte_count, parts = encode_lexeme(text)
        parts = list(parts)
        self.assertEqual([value for _, value in parts], [
            "SPACE", ("SPACE", 2), ("TAB", 1), ("NEWLINE", 1), ("LINEFEED", 1),
            "β", ("LPAREN", 1), ("DOLLAR", 1), "x", ("RPAREN", 1),
            ("SEMICOLON", 1), ("BACKSLASH", 1), ("DQUOTE", 1), ("APOSTROPHE", 1),
            ("NBSP", 1), ("CODEPOINT", 28, 1),
        ])
        self.assertEqual(decode_lexeme(reversed(parts), byte_count=byte_count, part_count=len(parts)), text)

    def test_long_symbols_are_not_split_for_the_deferred_runtime_limit(self):
        # Serialization only: the non-interning MORK binary can truncate this.
        for text in ("a" * 200, "β" * 80, "😀" * 30):
            byte_count, parts = encode_lexeme(text)
            parts = list(parts)
            self.assertEqual(parts, [(0, text)])
            self.assertEqual(decode_lexeme(parts, byte_count=byte_count, part_count=1), text)

    def test_random_unicode_round_trips_without_text_normalization(self):
        randomizer = random.Random(106)
        alphabet = "abcβ123😀e\u0301 \t\r\n()$;\\\"'\0\b\x1b\x1c\u2003\u200d\u2028"
        for _ in range(200):
            text = "".join(randomizer.choice(alphabet) for _ in range(randomizer.randrange(150)))
            byte_count, parts = encode_lexeme(text)
            parts = list(parts)
            randomizer.shuffle(parts)
            self.assertEqual(decode_lexeme(parts, byte_count=byte_count, part_count=len(parts)), text)

    def test_malformed_parts_and_expansion_are_rejected(self):
        cases = [
            ([(0, "abc")], 3, 2),
            ([(0, "a"), (0, "b")], 2, 2),
            ([(1, "a")], 1, 1),
            ([(0, "a b")], 3, 1),
            ([(0, ("SPACE", 0))], 1, 1),
            ([(0, ("SPACE", True))], 1, 1),
            ([(0, ("SPACE", 10**30))], 1, 1),
            ([(0, ("UNKNOWN", 1))], 1, 1),
            ([(0, ("CODEPOINT", 0xd800, 1))], 3, 1),
            ([(0, ("CODEPOINT", 0x110000, 1))], 4, 1),
            ([(0, ("CODEPOINT", 97, 1))], 1, 1),
            ([(0, "β")], 1, 1),
        ]
        for parts, byte_count, part_count in cases:
            with self.subTest(parts=parts), self.assertRaises(OutputError):
                decode_lexeme(parts, byte_count=byte_count, part_count=part_count)

    def test_mork_preserves_literal_and_named_values_without_executing_payloads(self):
        texts = ["abc", "β", "alpha", "123", "SPACE", "  \t\r\n", "+()$;\\\"'",
                 "(exec injected (, ) (, (unexpected)))", "😀e\u0301\u00a0\u2028\0\x1c"]
        spec = compile_spec({"version": 1, "rules": [
            {"name": "text", "pattern": ".+", "flags": ["DOTALL"], "kind": "TEXT"}]})
        pieces = [SourcePiece(text, following=texts[i+1][0] if i+1 < len(texts) else "")
                  for i, text in enumerate(texts)]
        bundle = self.directory / "bundle"
        write_bundle(source_records(pieces, spec, namespace="demo", source_id="values"), bundle)
        reader = BundleReader(bundle)
        list(reader.iter_records())
        entries = list(reader.iter_entries())
        self.assertEqual(len(entries), len(texts))
        for entry in entries:
            reader.read_stream(entry)
        source = bundle / "tokens.mm2"
        dump = self.directory / "dump.mm2"
        result = subprocess.run([os.environ.get("MORK", "/home/ni/repos/m/MORK/target/release/mork"),
                                 "run", str(source), str(dump)], capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
        before = parse_facts(source.read_text(encoding="utf-8"))
        after = parse_facts(dump.read_text(encoding="utf-8"))
        self.assertEqual(set(before), set(after))
        self.assertFalse(any(fact[0] in ("exec", "unexpected") for fact in after))
        for index, expected in enumerate(texts):
            key = ("demo", f"values_u{index}")
            size, = [f for f in after if f[0] == "span-value-size" and f[1:3] == key]
            parts = [(int(f[5]), f[6]) for f in after if f[0] == "span-value-part" and f[1:3] == key]
            self.assertEqual(decode_lexeme(parts, byte_count=int(size[5]), part_count=int(size[6])), expected)
