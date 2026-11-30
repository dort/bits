import dataclasses
import json

from spans.tokenizer import (BundleReader, ConfigurationError, OutputError, SourcePiece, Token,
                             compile_spec, compile_split_spec, iter_mm2,
                             source_records, tokenize, write_bundle)
from spans.tests.support import TempCase, envelope, lexical


class ContractTests(TempCase):
    def test_skip_is_not_a_rule_field(self):
        for value in (True, False):
            with self.subTest(value=value), self.assertRaises(ConfigurationError):
                compile_spec({"version": 1, "rules": [
                    {"name": "space", "pattern": r"\s+", "skip": value}]})

    def test_tokens_have_character_identity_and_preserve_whitespace(self):
        text = "αλ  \t+ 123\r\n"
        records = list(tokenize(text, lexical(), namespace="demo", stream_id="s"))
        tokens = [record for record in records if isinstance(record, Token)]
        self.assertEqual([t.kind for t in tokens],
                         ["WORD", "HSPACE", "PLUS", "HSPACE", "INT", "NEWLINE"])
        self.assertEqual([(t.span.char_start, t.span.char_end) for t in tokens],
                         [(0, 2), (2, 5), (5, 6), (6, 7), (7, 10), (10, 12)])
        self.assertEqual("".join(t.lexeme for t in tokens), text)
        self.assertNotIn("index", dataclasses.asdict(tokens[0]))
        self.assertEqual(records[-1].token_count, 6)
        self.assertEqual(records[-1].source_length, 12)

    def test_mm2_joins_character_endpoints(self):
        text = "αλ  + 123"
        facts = "".join(iter_mm2(envelope(text)))
        self.assertIn("(span-stream demo s 2)\n", facts)
        self.assertIn("(span-token demo s 0 2 WORD)\n", facts)
        self.assertIn("(span-token demo s 2 4 HSPACE)\n", facts)
        self.assertIn("(span-token demo s 6 9 INT)\n", facts)
        self.assertIn("(span-value-size demo s 0 2 4 1)\n", facts)
        self.assertIn("(span-value-part demo s 0 2 0 hceb1cebb)\n", facts)
        self.assertIn("(span-end demo s 9)\n", facts)
        self.assertNotIn("(lex-", facts)

    def test_bundle_has_no_skipped_or_token_ordinal_fields(self):
        target = self.directory / "bundle"
        manifest = write_bundle(envelope("abc \t\r\n"), target)
        self.assertEqual(manifest["contract_version"], 2)
        self.assertEqual(manifest["bundle_version"], 3)
        self.assertNotIn("skipped_span_count", manifest)
        reader = BundleReader(target)
        records = list(reader.iter_records())
        self.assertTrue(records[-1].complete)
        entry, = reader.iter_entries()
        self.assertNotIn("skipped_span_count", entry)
        stream = reader.read_stream(entry)
        self.assertEqual(stream.end.token_count, 3)
        rows = [json.loads(line) for line in (target / "tokens.jsonl").read_text().splitlines()]
        self.assertFalse(any(row["type"] == "skipped" for row in rows))
        self.assertTrue(all("index" not in row for row in rows if row["type"] == "token"))

    def test_split_separators_cannot_bypass_lexing(self):
        with self.assertRaises(ConfigurationError):
            compile_split_spec({"version": 1, "separator": {"literal": "\n"},
                                "max_unit_chars": 64, "retain": "gap"})
        with self.assertRaises(OutputError):
            list(source_records([SourcePiece(" ", "gap")], lexical(),
                                namespace="demo", source_id="source"))
