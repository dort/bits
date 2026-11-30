from pathlib import Path
import tempfile
import unittest

from spans.tokenizer import SourcePiece, compile_spec, source_records


PROJECT = Path(__file__).resolve().parents[1]


def lexical():
    return compile_spec({"version": 1, "rules": [
        {"name": "word", "pattern": r"[^\W\d]+", "kind": "WORD"},
        {"name": "integer", "pattern": "[0-9]+", "kind": "INT"},
        {"name": "plus", "literal": "+", "kind": "PLUS"},
        {"name": "horizontal", "pattern": r"[^\S\r\n]+", "kind": "HSPACE"},
        {"name": "newline", "pattern": r"\r\n|[\r\n]", "kind": "NEWLINE"},
    ]})


def envelope(text, compiled=None, **options):
    return source_records([SourcePiece(text, stream_id="s")], compiled or lexical(),
                          namespace="demo", source_id="source", identity_policy="caller",
                          max_units=1, **options)


class TempCase(unittest.TestCase):
    def setUp(self):
        root = PROJECT / "output/test-tmp"
        root.mkdir(parents=True, exist_ok=True)
        temporary = tempfile.TemporaryDirectory(dir=root)
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
