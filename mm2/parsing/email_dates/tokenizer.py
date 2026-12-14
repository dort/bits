"""Date lexical classes over the shared whitespace-preserving Python lexer."""

from pathlib import Path

from spans.tokenizer import load_spec, tokenize
from spans.tokenizer.__main__ import main as tokenize_main

PROJECT = Path(__file__).resolve().parent
TOKEN_SPEC = PROJECT / "specs/tokens.json"
LINE_SPEC = PROJECT / "specs/lines.json"


def tokenize_value(text, *, namespace="mail", stream_id="date"):
    """Tokenize one complete date value, retaining folding and all characters."""
    return tokenize(text, load_spec(TOKEN_SPEC), namespace=namespace,
                    stream_id=stream_id, max_chars=4096)


def tokenize_file(input_path, output_dir, *, namespace="mail", stream_id="dates",
                  single_value=False):
    """Publish a span bundle using the standard decoding and splitting path."""
    arguments = ["--spec", str(TOKEN_SPEC), "--input", str(input_path),
                 "--output-dir", str(output_dir), "--namespace", namespace,
                 "--stream-id", stream_id]
    if single_value:
        arguments += ["--max-chars", "4096"]
    else:
        arguments += ["--split-spec", str(LINE_SPEC)]
    return tokenize_main(arguments)
