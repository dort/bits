"""Tokenize email date values in Python, then parse their fields in MM2."""

import argparse
import sys

from spans.grammarc.runner import (DEFAULT_INITIAL_ROUNDS, DEFAULT_MAX_SWEEPS,
                                  DEFAULT_MAX_TOKENS, DEFAULT_MORK,
                                  DEFAULT_TIMEOUT_SECONDS)
from spans.tokenizer.model import LexerError, require_python314

from .pipeline import parse_bundle
from .tokenizer import tokenize_file


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    tokenize = commands.add_parser("tokenize", help="emit a standard span bundle")
    tokenize.add_argument("--input", required=True, help="file path, or - for stdin")
    tokenize.add_argument("--output-dir", required=True)
    tokenize.add_argument("--namespace", default="mail")
    tokenize.add_argument("--stream-id", default="dates")
    tokenize.add_argument("--single-value", action="store_true",
                          help="one complete value, allowing folded continuation lines")
    parse = commands.add_parser("parse", help="emit MM2 date elements")
    parse.add_argument("--tokens", required=True)
    parse.add_argument("--output-dir", required=True)
    parse.add_argument("--mork", default=DEFAULT_MORK)
    parse.add_argument("--initial-rounds", type=int, default=DEFAULT_INITIAL_ROUNDS)
    parse.add_argument("--max-sweeps", type=int, default=DEFAULT_MAX_SWEEPS)
    parse.add_argument("--timeout-seconds", type=float, default=DEFAULT_TIMEOUT_SECONDS)
    parse.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS)
    args = parser.parse_args(argv)
    try:
        require_python314()
        if args.command == "tokenize":
            return tokenize_file(args.input, args.output_dir, namespace=args.namespace,
                                 stream_id=args.stream_id, single_value=args.single_value)
        summary, code = parse_bundle(
            args.tokens, args.output_dir, mork=args.mork,
            initial_rounds=args.initial_rounds, max_sweeps=args.max_sweeps,
            timeout_seconds=args.timeout_seconds, max_tokens=args.max_tokens)
        counts = summary["counts"]
        print(f"Processed {summary['units']} dates: {counts['accepted']} accepted, "
              f"{counts['rejected']} rejected, {summary['incomplete_results']} incomplete")
        return code
    except LexerError as error:
        print(f"error[{error.category}]: {error}", file=sys.stderr)
        return 2
    except (OSError, RuntimeError, ValueError) as error:
        print(f"error[runtime]: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("error[interrupted]: processing cancelled", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
