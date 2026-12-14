from contextlib import redirect_stdout
from datetime import datetime
import io
import json
from pathlib import Path
import tempfile
import unittest

from email_dates.__main__ import main
from email_dates.pipeline import (PROJECT, RULES_PATH, SEMANTIC_HEADS, date_runner,
                                  parse_bundle, result_row)
from email_dates.tokenizer import TOKEN_SPEC, tokenize_file, tokenize_value
from spans.grammarc.facts import parse_facts, select
from spans.tokenizer import (BundleReader, SourcePiece, Token, load_spec,
                             source_records, write_bundle)


class DateTests(unittest.TestCase):
    def setUp(self):
        root = PROJECT / "output/tests"
        root.mkdir(parents=True, exist_ok=True)
        temporary = tempfile.TemporaryDirectory(dir=root)
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.sequence = 0

    def bundle(self, text):
        self.sequence += 1
        destination = self.directory / f"tokens{self.sequence}"
        records = source_records([SourcePiece(text, stream_id="date")],
                                 load_spec(TOKEN_SPEC), namespace="mail", source_id="source",
                                 identity_policy="caller", max_units=1, max_unit_chars=4096)
        write_bundle(records, destination)
        return destination

    def parse(self, text, **options):
        unit, = date_runner(**options).run_bundle(self.bundle(text))
        row, facts = result_row(unit)
        return row, facts, unit

    def test_tokens_preserve_text_and_have_no_semantic_field_assignments(self):
        text = "sat, 07 Nov 2026\r\n\t16:25:40 +0545 (comment)\r\n"
        records = list(tokenize_value(text))
        tokens = [r for r in records if isinstance(r, Token)]
        self.assertEqual("".join(t.lexeme for t in tokens), text)
        self.assertEqual([t.lexeme for t in tokens if t.kind == "NUMBER"],
                         ["07", "2026", "16", "25", "40", "0545"])
        self.assertEqual([t.kind for t in tokens if t.lexeme in " \t\r\n"],
                         ["SPACE", "SPACE", "SPACE", "NEWLINE", "LINEFEED", "TAB",
                          "SPACE", "SPACE", "NEWLINE", "LINEFEED"])
        bundle = self.bundle(text)
        reader = BundleReader(bundle)
        self.assertEqual("".join(r.lexeme for r in reader.iter_records()
                                 if isinstance(r, Token)), text)
        entry, = reader.iter_entries()
        stream = reader.read_stream(entry)
        self.assertIn(b" 0 07)", stream.mm2)
        self.assertIn(b"(SPACE 1)", stream.mm2)
        self.assertNotIn(b"(email-date ", stream.mm2)

    def test_convergence_tracks_every_predicate_written_by_the_mm2_module(self):
        written = set()
        for rule in parse_facts(RULES_PATH.read_text(encoding="utf-8")):
            if not isinstance(rule[0], tuple) or rule[0][0] != "prule":
                continue
            template = rule[2]
            if template[0] == ",":
                outputs = template[1:]
            else:
                self.assertEqual(template[0], "O")
                self.assertTrue(all(sink[0] == "pure" for sink in template[1:]))
                outputs = [sink[1] for sink in template[1:]]
            for fact in outputs:
                self.assertEqual(fact[1:4], ("$ns", "$s", "$g"))
                written.add(fact[0])
        self.assertEqual(written, set(SEMANTIC_HEADS))

    def test_first_fixture_has_all_fields_and_character_spans(self):
        text = "Sat, 07 Nov 2026 16:25:40 -0500\n"
        row, facts, unit = self.parse(text)
        self.assertEqual(row["status"], "accepted")
        self.assertTrue(row["complete"])
        self.assertEqual(row["fields"], {
            "day": "Sat", "date": "7", "month": "Nov", "year": "2026",
            "hour": "16", "minute": "25", "second": "40",
            "anchor": ["negative", "5", "0"],
        })
        self.assertEqual(row["field_spans"]["anchor"], [26, 31])
        self.assertEqual(text[slice(*row["field_spans"]["date"])], "07")
        self.assertEqual(len(facts), 1)
        # All intermediate predicates really are included in convergence.
        self.assertLessEqual({f[0] for f in unit.semantic_facts}, set(SEMANTIC_HEADS))

    def test_offsets_include_quarter_hours_and_preserve_negative_zero(self):
        cases = {
            "+0530": ["positive", "5", "30"],
            "+0545": ["positive", "5", "45"],
            "-1245": ["negative", "12", "45"],
            "-0030": ["negative", "0", "30"],
            "+0015": ["positive", "0", "15"],
            "+0000": ["positive", "0", "0"],
            "-0000": ["negative", "0", "0"],
            "+9959": ["positive", "99", "59"],
            "GMT": ["none", "0", "0"],
            "ut": ["none", "0", "0"],
            "EDT": ["negative", "4", "0"],
        }
        for zone, expected in cases.items():
            with self.subTest(zone=zone):
                row, _, _ = self.parse(f"7 Nov 2026 16:25 {zone}")
                self.assertEqual(row["status"], "accepted")
                self.assertEqual(row["fields"]["anchor"], expected)
                self.assertEqual(row["fields"]["day"], "none")
                self.assertEqual(row["fields"]["second"], "none")
                self.assertNotIn("day", row["field_spans"])
                self.assertNotIn("second", row["field_spans"])

    def test_case_folding_and_nested_escaped_comments(self):
        text = "\tsaT,\r\n 7\tnoV 2026\r\n\t16:25:40 +0545 (outer (inner) escaped\\) Sat 99)\r\n"
        row, _, _ = self.parse(text)
        self.assertEqual(row["status"], "accepted")
        self.assertEqual(row["fields"]["day"], "Sat")
        self.assertEqual(row["fields"]["month"], "Nov")
        self.assertEqual(row["fields"]["date"], "7")
        self.assertEqual(text[slice(*row["field_spans"]["anchor"])], "+0545")

    def test_gregorian_leap_years_and_weekdays_against_standard_library(self):
        # datetime is an independent test oracle; production parsing is MM2.
        for year, month, day in [(1900, 3, 1), (2000, 2, 29), (2100, 3, 1),
                                 (2400, 2, 29), (2026, 1, 1), (9999, 12, 31)]:
            expected = datetime(year, month, day, 23, 59, 59)
            text = expected.strftime("%a, %d %b %Y %H:%M:%S") + " +0000"
            with self.subTest(date=text):
                row, _, _ = self.parse(text)
                self.assertEqual(row["status"], "accepted")
                self.assertEqual(row["fields"]["year"], str(year))
                self.assertEqual(row["fields"]["date"], str(day))
        leap, _, _ = self.parse("31 Dec 2016 23:59:60 +0000")
        self.assertEqual(leap["fields"]["second"], "60")

    def test_invalid_dates_emit_no_semantic_date(self):
        for text in [
            "31 Apr 2026 16:25 -0500", "29 Feb 1900 16:25 -0500",
            "29 Feb 2100 16:25 -0500", "29 Feb 2026 16:25 -0500",
            "Mon, 07 Nov 2026 16:25 -0500", "0 Nov 2026 16:25 -0500",
            "32 Nov 2026 16:25 -0500", "007 Nov 2026 16:25 -0500",
            "7 Nov 1899 16:25 -0500", "7 Nov 10000 16:25 -0500",
            "7 Nov 2026 24:25 -0500", "7 Nov 2026 16:60 -0500",
            "7 Nov 2026 16:25:61 -0500", "7 Nov 2026 6:25 -0500",
            "7 Nov 2026 16:25 +0560", "7 Nov 2026 16:25 +500",
        ]:
            with self.subTest(text=text):
                row, facts, _ = self.parse(text)
                self.assertEqual(row["status"], "rejected")
                self.assertTrue(row["complete"])
                self.assertEqual(row["syntax"], "accepted")
                self.assertFalse(facts)
                self.assertFalse(row["field_spans"])

    def test_syntax_rejection_is_full_value_and_never_guesses_a_zone(self):
        for text in ["", "7 Foo 2026 16:25 -0500", "7 Nov 2026 16:25",
                     "7 Nov 2026 16:25 XYZ", "7 Nov 2026 16:25 +05:45",
                     "7 Nov 2026 16:25 0500", "Sat 7 Nov 2026 16:25 -0500",
                     "7 Nov 2026 16:25 -0500 trailing", "7 Nov 2026 16:25 -0500 (unclosed",
                     "7 Nov 2026\n 16:25 -0500", "7 Nov 2026\r\n16:25 -0500",
                     "7\u00a0Nov 2026 16:25 -0500", "Date: 7 Nov 2026 16:25 -0500"]:
            with self.subTest(text=text):
                row, facts, _ = self.parse(text)
                self.assertEqual(row["status"], "rejected")
                self.assertEqual(row["syntax"], "rejected")
                self.assertTrue(row["complete"])
                self.assertFalse(facts)

    def test_limits_report_incomplete_instead_of_invalid_date(self):
        for options in ({"max_tokens": 2}, {"initial_rounds": 1, "max_sweeps": 1}):
            row, facts, _ = self.parse("Sat, 07 Nov 2026 16:25:40 -0500", **options)
            self.assertEqual(row["status"], "incomplete")
            self.assertFalse(row["complete"])
            self.assertFalse(facts)

    def test_single_value_cli_retains_folding_and_publishes_invalid_results(self):
        source = self.directory / "input"
        source.write_bytes(b"Sat, 07 Nov 2026\r\n\t16:25:40 -0500\r\n")
        tokens, parsed = self.directory / "tokens", self.directory / "parsed"
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(["tokenize", "--input", str(source), "--single-value",
                                   "--output-dir", str(tokens)]), 0)
            self.assertEqual(main(["parse", "--tokens", str(tokens),
                                   "--output-dir", str(parsed)]), 0)
        self.assertEqual(json.loads((parsed / "summary.json").read_text())["units"], 1)
        invalid = self.bundle("31 Apr 2026 16:25 -0500")
        summary, code = parse_bundle(invalid, self.directory / "invalid")
        self.assertEqual(code, 1)
        self.assertEqual(summary["counts"]["rejected"], 1)
        self.assertFalse(select(parse_facts((self.directory / "invalid/dates.mm2").read_text()),
                                "email-date"))

    def test_supplied_corpus_all_fields_order_and_source_ranges(self):
        source = PROJECT.parents[1] / "email/input"
        text = source.read_bytes().decode("utf-8")
        lines = text.splitlines(keepends=True)
        tokens, output = self.directory / "corpus", self.directory / "parsed"
        with redirect_stdout(io.StringIO()):
            self.assertEqual(tokenize_file(source, tokens), 0)
        summary, code = parse_bundle(tokens, output)
        self.assertEqual(code, 0)
        self.assertEqual(summary["counts"]["accepted"], len(lines))
        rows = [json.loads(line) for line in (output / "results.jsonl").read_text().splitlines()]
        output_facts = parse_facts((output / "dates.mm2").read_text())
        self.assertEqual(len(select(output_facts, "email-date")), len(lines))
        offset = 0
        for index, (line, row) in enumerate(zip(lines, rows, strict=True)):
            expected = datetime.strptime(line.strip(), "%a, %d %b %Y %H:%M:%S %z")
            self.assertEqual(row["source_span"], [offset, offset + len(line)])
            self.assertEqual(row["unit_index"], index)
            self.assertEqual(row["stream_id"], f"dates_u{index}")
            offset_seconds = abs(int(expected.utcoffset().total_seconds()))
            self.assertEqual(row["fields"], {
                "day": expected.strftime("%a"), "date": str(expected.day),
                "month": expected.strftime("%b"), "year": str(expected.year),
                "hour": str(expected.hour), "minute": str(expected.minute),
                "second": str(expected.second),
                "anchor": ["negative" if line.split()[-1].startswith("-") else "positive",
                           str(offset_seconds // 3600), str(offset_seconds % 3600 // 60)],
            })
            self.assertTrue(row["complete"])
            offset += len(line)
        self.assertEqual(offset, len(text))
