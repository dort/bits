"""Shared record checks and lossless token transport primitives."""

import ctypes
from dataclasses import asdict, fields
import json
import os
import re

from .config import loads_json
from .model import (CONTRACT_VERSION, ConfigurationError, DroppedEmpty,
                    OutputError, SourceEnd, SourceStart, Span, StreamEnd,
                    StreamStart, Token, UnitStart, advance_location,
                    validate_identifier)


DIGEST = re.compile(r"[0-9a-f]{64}")
NAMED_CHARACTERS = {
    "SPACE": " ", "TAB": "\t", "NEWLINE": "\r", "LINEFEED": "\n",
    "VTAB": "\v", "FORMFEED": "\f", "NBSP": "\u00a0",
    "LINE_SEPARATOR": "\u2028", "PARAGRAPH_SEPARATOR": "\u2029",
    "LPAREN": "(", "RPAREN": ")", "DQUOTE": '"', "APOSTROPHE": "'",
    "DOLLAR": "$", "SEMICOLON": ";", "BACKSLASH": "\\",
    "NUL": "\0", "BACKSPACE": "\b", "ESCAPE": "\x1b",
}
CHARACTER_NAMES = {character: name for name, character in NAMED_CHARACTERS.items()}


def _bare_character(character):
    return (character.isprintable() and not character.isspace()
            and character not in "()\"'$;\\")


def checked_atom(value):
    """Validate one unquoted Unicode atom; MORK length limits are deferred."""
    if type(value) is int and value >= 0:
        value = str(value)
    if not isinstance(value, str) or not value or not all(map(_bare_character, value)):
        raise OutputError("expected a nonempty unquoted MM2 atom without syntax or whitespace")
    return value


def _fact(*atoms):
    def render(value):
        if isinstance(value, tuple):
            return "(" + " ".join(map(render, value)) + ")"
        return checked_atom(value)
    return render(atoms) + "\n"


def encode_lexeme(text):
    """Return UTF-8 byte count and ordered bare-text/named-character parts."""
    _check_text(text)

    def parts():
        offset = index = 0
        while offset < len(text):
            start = offset
            character = text[offset]
            if _bare_character(character):
                offset += 1
                while offset < len(text) and _bare_character(text[offset]):
                    offset += 1
                value = text[start:offset]
            else:
                offset += 1
                while offset < len(text) and text[offset] == character:
                    offset += 1
                count = offset - start
                name = CHARACTER_NAMES.get(character)
                value = (name, count) if name is not None else ("CODEPOINT", ord(character), count)
            yield index, value
            index += 1

    return len(text.encode("utf-8")), parts()


def decode_lexeme(parts, *, byte_count, part_count):
    """Reassemble unordered readable parts, checking counts before expansion."""
    if (type(byte_count) is not int or byte_count < 0 or
            type(part_count) is not int or not 0 <= part_count <= byte_count):
        raise OutputError("invalid lexeme byte/part counts")

    def integer(value):
        if type(value) is int and value >= 0:
            return value
        if isinstance(value, str) and re.fullmatch(r"0|[1-9][0-9]*", value):
            try:
                return int(value)
            except ValueError as error:
                raise OutputError("invalid part integer") from error
        raise OutputError("invalid part integer")

    decoded = {}
    used_bytes = 0
    for index, value in parts:
        if type(index) is not int or not 0 <= index < part_count or index in decoded:
            raise OutputError("duplicate or out-of-range lexeme part index")
        if isinstance(value, str):
            text, count = checked_atom(value), 1
        elif isinstance(value, tuple) and len(value) == 2 and isinstance(value[0], str) and value[0] in NAMED_CHARACTERS:
            text, count = NAMED_CHARACTERS[value[0]], integer(value[1])
        elif isinstance(value, tuple) and len(value) == 3 and value[0] == "CODEPOINT":
            codepoint, count = integer(value[1]), integer(value[2])
            if not 0 <= codepoint <= 0x10ffff or 0xd800 <= codepoint <= 0xdfff:
                raise OutputError("invalid Unicode scalar value")
            text = chr(codepoint)
            if _bare_character(text) or text in CHARACTER_NAMES:
                raise OutputError("character requires its readable representation")
        else:
            raise OutputError("invalid readable lexeme part")
        if count < 1:
            raise OutputError("character repetition must be positive")
        used_bytes += len(text.encode("utf-8")) * count
        if used_bytes > byte_count:
            raise OutputError("lexeme parts exceed declared byte count")
        decoded[index] = text * count
    if len(decoded) != part_count or used_bytes != byte_count:
        raise OutputError("missing lexeme parts or incorrect byte count")
    return "".join(decoded[index] for index in range(part_count))


def _identifier(value, label, *, terminal=False):
    try:
        return validate_identifier(value, label, terminal=terminal)
    except ConfigurationError as error:
        raise OutputError(str(error)) from error


def _count(value):
    return type(value) is int and value >= 0


def _check_span(span):
    if (not isinstance(span, Span) or not _count(span.char_start) or
            not _count(span.char_end) or span.char_end < span.char_start or
            any(type(value) is not int or value < 1 for value in
                (span.line_start, span.column_start, span.line_end, span.column_end))):
        raise OutputError("invalid source span")


def _check_text(text, *, empty=True):
    if not isinstance(text, str) or (not empty and not text):
        raise OutputError("expected text" + ("" if empty else " of nonzero length"))
    if re.search("[\ud800-\udfff]", text):
        raise OutputError("text contains an isolated surrogate code point")


def _check_metadata(record):
    for name in ("source", "python_implementation", "python_version", "unicode_version"):
        _check_text(getattr(record, name))
    if record.encoding is not None:
        _check_text(record.encoding, empty=False)
    if (type(record.contract_version) is not int or record.contract_version != CONTRACT_VERSION or
            record.fingerprint_algorithm != "sha256"):
        raise OutputError("unsupported lexical contract or fingerprint algorithm")
    if not isinstance(record.kinds, tuple):
        raise OutputError("declared kinds must be a tuple")
    for kind in record.kinds:
        _identifier(kind, "kind", terminal=True)
    if record.kinds != tuple(sorted(set(record.kinds))):
        raise OutputError("declared kinds must be sorted and distinct")
    if not isinstance(record.spec_fingerprint, str) or DIGEST.fullmatch(record.spec_fingerprint) is None:
        raise OutputError("specification fingerprint must be a full SHA-256 digest")


class TextPosition:
    """Track text pieces while deferring a trailing CR until right context exists."""

    def __init__(self, line=1, column=1):
        self.line, self.column = line, column
        self.pending_cr = False

    def resolve(self, following):
        if self.pending_cr:
            self.line, self.column = advance_location("\r", 0, 1, self.line, self.column,
                                                     following=following)
            self.pending_cr = False

    def advance(self, text):
        if not text:
            return
        self.resolve(text[0])
        end = len(text) - int(text.endswith("\r"))
        self.line, self.column = advance_location(text, 0, end, self.line, self.column)
        self.pending_cr = end != len(text)

    @property
    def coordinates(self):
        return self.line, self.column


class StreamValidator:
    """Validate one stream incrementally; envelope code decides when to emit ends."""

    def __init__(self):
        self.start = self.end = None
        self.token_count = self.char_count = 0
        self.position = TextPosition()
        self.pending_end = None

    def _resolve(self, following):
        self.position.resolve(following)
        if self.pending_end is not None and self.pending_end != self.position.coordinates:
            raise OutputError("local source coordinates disagree with text")
        self.pending_end = None

    def push(self, record):
        if self.end is not None:
            raise OutputError("records follow stream completion")
        if self.start is None:
            if not isinstance(record, StreamStart):
                raise OutputError("first record must start a stream")
            _identifier(record.namespace, "namespace")
            _identifier(record.stream_id, "stream_id")
            _check_metadata(record)
            self.start = record
        elif not isinstance(record, (Token, StreamEnd)):
            raise OutputError("unexpected record inside stream")
        if (record.namespace, record.stream_id) != (self.start.namespace, self.start.stream_id):
            raise OutputError("records mix stream identities")
        if isinstance(record, Token):
            _check_text(record.lexeme, empty=False)
            _check_span(record.span)
            _identifier(record.rule, "rule")
            if (record.span.char_start != self.char_count or
                    record.span.char_end != self.char_count + len(record.lexeme)):
                raise OutputError("source spans must cover the input consecutively")
            self._resolve(record.lexeme[0])
            if (record.span.line_start, record.span.column_start) != self.position.coordinates:
                raise OutputError("local source start disagrees with text")
            self.position.advance(record.lexeme)
            self.pending_end = (record.span.line_end, record.span.column_end)
            if not self.position.pending_cr:
                self._resolve("")
            self.char_count = record.span.char_end
            if record.kind not in self.start.kinds:
                raise OutputError("token kind is absent from declared catalog")
            self.token_count += 1
        elif isinstance(record, StreamEnd):
            if (type(record.token_count) is not int or type(record.source_length) is not int or
                    record.token_count != self.token_count or record.source_length != self.char_count or
                    record.complete is not True):
                raise OutputError("completion counts disagree with stream records")
            self._resolve("")
            self.end = record


def _mm2_lines(record):
    namespace, stream = record.namespace, record.stream_id
    if isinstance(record, StreamStart):
        yield _fact("span-stream", namespace, stream, record.contract_version)
        digest = record.spec_fingerprint
        yield _fact("span-spec", namespace, stream, "sha256", "h" + digest[:32], "h" + digest[32:])
        for kind in record.kinds:
            yield _fact("span-kind", namespace, stream, kind)
    elif isinstance(record, Token):
        start, end = record.span.char_start, record.span.char_end
        yield _fact("span-token", namespace, stream, start, end, record.kind)
        byte_count, parts = encode_lexeme(record.lexeme)
        part_count = 0
        for part_index, value in parts:
            yield _fact("span-value-part", namespace, stream, start, end, part_index, value)
            part_count += 1
        yield _fact("span-value-size", namespace, stream, start, end, byte_count, part_count)
    elif isinstance(record, StreamEnd):
        yield _fact("span-end", namespace, stream, record.source_length)


def _json_line(record):
    return json.dumps(asdict(record), ensure_ascii=True, separators=(",", ":"), allow_nan=False) + "\n"


def record_from_json(text):
    """Read the exact dataclass schema, including fixed fields, without coercion."""
    try:
        value = loads_json(text, source="token bundle")
    except (ConfigurationError, ValueError, RecursionError) as error:
        raise OutputError(f"invalid bundle JSON: {error}") from error
    classes = (SourceStart, UnitStart, DroppedEmpty, SourceEnd,
               StreamStart, Token, StreamEnd)
    if not isinstance(value, dict):
        raise OutputError("bundle record must be a JSON object")
    cls = next((cls for cls in classes if value.get("type") == cls.__dataclass_fields__["type"].default), None)
    if cls is None or set(value) != {field.name for field in fields(cls)}:
        raise OutputError("unknown bundle record type or fields")
    for field in fields(cls):
        if not field.init and (type(value[field.name]) is not type(field.default) or
                               value[field.name] != field.default):
            raise OutputError(f"invalid fixed record field {field.name}")
    if "span" in value:
        span = value["span"]
        if not isinstance(span, dict) or set(span) != {field.name for field in fields(Span)}:
            raise OutputError("invalid span fields")
        value["span"] = Span(**span)
    if "kinds" in value:
        if not isinstance(value["kinds"], list):
            raise OutputError("declared kinds must be an array")
        value["kinds"] = tuple(value["kinds"])
    return cls(**{field.name: value[field.name] for field in fields(cls) if field.init})


def publish_directory(staging, destination):
    """Linux renameat2 prevents overwriting a destination created concurrently."""
    library = ctypes.CDLL(None, use_errno=True)
    rename = getattr(library, "renameat2", None)
    if rename is None:
        raise OutputError("atomic bundle publication requires Linux renameat2")
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    # AT_FDCWD = -100; RENAME_NOREPLACE = 1. Paths here are absolute.
    if rename(-100, os.fsencode(staging), -100, os.fsencode(destination), 1) != 0:
        number = ctypes.get_errno()
        raise OSError(number, os.strerror(number), str(destination))
