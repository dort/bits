import dataclasses
import io
import json
from unittest.mock import patch

from spans.grammarc import parse_facts
from spans.tokenizer import (BundleReader, ConfigurationError, DecodedStream, LexicalError,
                             LimitError, OutputError, SourceEnd, SourcePiece, StreamEnd,
                             Token, UnitStart, compile_spec, compile_split_spec,
                             decode_lexeme, source_records, split_chunks, write_bundle)
from spans.tokenizer.serialize import record_from_json
from spans.tests.support import TempCase, envelope, lexical


class BundleTests(TempCase):
    def test_all_payloads_roundtrip_by_character_span(self):
        text = '😀 () "\\\n\t ' + "λ" * 80
        spec = compile_spec({"version": 1, "rules": [
            {"name": "all", "pattern": ".+", "flags": ["DOTALL"], "kind": "TEXT"}]})
        target = self.directory / "bundle"
        write_bundle(envelope(text, spec), target)
        reader = BundleReader(target)
        self.assertEqual("".join(r.lexeme for r in reader.iter_records() if isinstance(r, Token)), text)
        entry, = reader.iter_entries()
        stream = reader.read_stream(entry)
        facts = parse_facts(stream.mm2.decode("ascii"))
        size, = [f for f in facts if f[0] == "span-value-size"]
        self.assertEqual(size[3:5], ("0", str(len(text))))
        parts = [(int(f[5]), f[6]) for f in facts if f[0] == "span-value-part"]
        self.assertEqual(decode_lexeme(reversed(parts), byte_count=int(size[5]), chunk_count=int(size[6])), text)
        self.assertEqual(len([f for f in facts if f[0] == "span-token"]), 1)
        self.assertTrue(all(len(atom) <= 63 for f in facts for atom in f))

    def test_holes_overlaps_and_bad_counts_are_rejected_atomically(self):
        original = list(envelope("ab \tcd"))
        where = next(i for i, r in enumerate(original) if isinstance(r, Token) and r.kind == "HSPACE")
        mutations = [original[:where] + original[where+1:]]
        for start in (0, 3):
            changed = original.copy()
            record = changed[where]
            changed[where] = dataclasses.replace(record, span=dataclasses.replace(record.span, char_start=start))
            mutations.append(changed)
        changed = original.copy()
        end = next(i for i, r in enumerate(changed) if isinstance(r, StreamEnd))
        changed[end] = dataclasses.replace(changed[end], token_count=99)
        mutations.append(changed)
        for i, records in enumerate(mutations):
            target = self.directory / f"bad{i}"
            with self.subTest(i=i), self.assertRaises(OutputError):
                write_bundle(records, target)
            self.assertFalse(target.exists())
            self.assertEqual(list(self.directory.glob(f".{target.name}.*")), [])

    def test_old_contracts_and_old_record_fields_are_rejected(self):
        target = self.directory / "bundle"
        write_bundle(envelope("word"), target)
        path = target / "manifest.json"
        metadata = json.loads(path.read_text())
        metadata["bundle_version"] = 2
        path.write_text(json.dumps(metadata))
        with self.assertRaisesRegex(ConfigurationError, "version 3"):
            BundleReader(target)
        token = next(r for r in envelope("x") if isinstance(r, Token))
        old = dataclasses.asdict(token) | {"index": 0}
        with self.assertRaises(OutputError):
            record_from_json(json.dumps(old))
        old.pop("index")
        old["type"] = "skipped"
        with self.assertRaises(OutputError):
            record_from_json(json.dumps(old))

    def test_mm2_slice_cannot_substitute_ordinal_endpoints(self):
        target = self.directory / "bundle"
        write_bundle(envelope("alpha"), target)
        path = target / "tokens.mm2"
        path.write_bytes(path.read_bytes().replace(b"span-token demo s 0 5", b"span-token demo s 0 1"))
        reader = BundleReader(target)
        entry, = reader.iter_entries()
        with self.assertRaisesRegex(OutputError, "MM2 slice"):
            reader.read_stream(entry)
        with self.assertRaises(OutputError):
            list(reader.iter_records())

    def test_metadata_limits_precede_payload_reads(self):
        target = self.directory / "bundle"
        write_bundle(envelope("a b"), target)
        reader = BundleReader(target)
        entry, = reader.iter_entries()
        with patch.object(reader, "_read_range", side_effect=AssertionError("payload was read")):
            with self.assertRaises(LimitError):
                reader.read_stream(entry, max_tokens=2)
            with self.assertRaises(LimitError):
                reader.read_stream(entry, max_chars=2)

    def test_late_lexical_error_and_missing_completion_do_not_publish(self):
        target = self.directory / "bundle"
        with self.assertRaises(LexicalError):
            write_bundle(envelope("word @"), target)
        self.assertFalse(target.exists())
        self.assertEqual(list(self.directory.iterdir()), [])
        incomplete = [r for r in envelope("word") if not isinstance(r, SourceEnd)]
        with self.assertRaises(OutputError):
            write_bundle(incomplete, target)
        self.assertFalse(target.exists())

    def test_empty_source_kept_and_dropped_units_are_distinct(self):
        for policy, expected in (("keep", 1), ("drop", 0)):
            splitting = compile_split_spec({"version": 1, "separator": {"literal": "\n"},
                                            "empty_units": policy, "max_unit_chars": 64})
            target = self.directory / policy
            manifest = write_bundle(source_records(split_chunks([""], splitting), lexical(),
                                                    namespace="demo", source_id="source"), target)
            self.assertEqual(manifest["unit_count"], expected)
            self.assertEqual(manifest["source_length"], 0)
            self.assertEqual(len(list(BundleReader(target).iter_entries())), expected)
            list(BundleReader(target).iter_records())

    def test_chunk_boundaries_preserve_crlf_and_unit_provenance(self):
        text = "α \r\nβ\t\r\nz\r"
        splitting = compile_split_spec({"version": 1, "separator": {"pattern": r"\r\n|\r", "max_length": 2},
                                        "max_unit_chars": 64})
        for size in (1, 2, 3, 8, 65536):
            decoded = DecodedStream(io.BytesIO(text.encode()), chunk_size=size)
            target = self.directory / str(size)
            write_bundle(source_records(split_chunks(decoded, splitting), lexical(),
                                        namespace="demo", source_id="source"), target)
            records = list(BundleReader(target).iter_records())
            self.assertEqual("".join(r.lexeme for r in records if isinstance(r, Token)), text)
            units = [r for r in records if isinstance(r, UnitStart)]
            self.assertEqual([(u.span.char_start, u.span.char_end) for u in units], [(0, 4), (4, 8), (8, 10)])
            self.assertEqual([(u.span.line_start, u.span.line_end) for u in units], [(1, 2), (2, 3), (3, 4)])

    def test_source_errors_keep_absolute_and_unit_local_coordinates(self):
        pieces = [SourcePiece("word\n", following=" "), SourcePiece("  @")]
        with self.assertRaises(LexicalError) as caught:
            list(source_records(pieces, lexical(), namespace="demo", source_id="source"))
        error = caught.exception
        self.assertEqual((error.offset, error.line, error.column), (7, 2, 3))
        self.assertEqual((error.local_offset, error.unit_index), (2, 1))

    def test_boundary_headers_are_tokens_and_units_remain_independent(self):
        text = "UNIT 01: hello\nUNIT 02: world\n"
        splitting = compile_split_spec({"version": 1, "boundary": {
            "pattern": "^UNIT [0-9]{2}: ", "max_length": 9, "flags": ["MULTILINE"]},
            "preamble": "reject", "max_unit_chars": 64})
        compiled = compile_spec({"version": 1, "rules": [
            {"name": "header", "pattern": "^UNIT [0-9]{2}: ", "kind": "HEADER"},
            {"name": "body", "pattern": r"[a-z]+", "kind": "WORD"},
            {"name": "newline", "literal": "\n", "kind": "NEWLINE"}]})
        pieces = split_chunks(iter(text), splitting)
        records = list(source_records(pieces, compiled, namespace="demo", source_id="source"))
        tokens = [r for r in records if isinstance(r, Token)]
        self.assertEqual([t.kind for t in tokens], ["HEADER", "WORD", "NEWLINE"] * 2)
        self.assertEqual("".join(t.lexeme for t in tokens), text)
        self.assertEqual(len([r for r in records if isinstance(r, UnitStart)]), 2)
