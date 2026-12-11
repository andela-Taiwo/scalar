"""Writing JSON-compatible data as block YAML that every reader reads back unchanged.

- Mappings and sequences are written in block style, indented by two spaces, with a nested
  collection starting on the line after its key or dash. Empty ones are written `{}` and `[]`.
- A string is written plain only when `safe_plain` says readers of YAML 1.1 and 1.2 alike
  will read it back as the same text; otherwise it is double-quoted, with `\\` and `"`
  escaped and every character outside printable ASCII written as an escape, so line breaks,
  tabs and non-ASCII text survive any reader.
- Floats always carry a dot (`1.0e+16`, not `1e+16`), because YAML 1.1 readers take a float
  without one for a string; infinities and NaN are `.inf`, `-.inf` and `.nan`.
- Mapping keys are strings, written by the same rules.
"""

from __future__ import annotations

import math

from scalar.resolve import safe_plain

type Json = bool | int | float | str | list[Json] | dict[str, Json] | None

_ESCAPES = {
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\t": "\\t",
    "\r": "\\r",
    "\0": "\\0",
}


def quote(text: str) -> str:
    out = []
    for c in text:
        if c in _ESCAPES:
            out.append(_ESCAPES[c])
        elif " " <= c <= "~":
            out.append(c)
        elif ord(c) <= 0xFF:
            out.append(f"\\x{ord(c):02x}")
        elif ord(c) <= 0xFFFF:
            out.append(f"\\u{ord(c):04x}")
        else:
            out.append(f"\\U{ord(c):08x}")
    return '"' + "".join(out) + '"'


def _float(value: float) -> str:
    if math.isnan(value):
        return ".nan"
    if math.isinf(value):
        return ".inf" if value > 0 else "-.inf"
    text = repr(value)
    mantissa, e, exponent = text.partition("e")
    if "." not in mantissa:
        mantissa += ".0"
    return mantissa + e + exponent


def scalar(value: Json) -> str:
    """One scalar as YAML text."""
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return _float(value)
    if isinstance(value, str):
        return value if safe_plain(value) else quote(value)
    raise TypeError(f"{type(value).__name__} is not a scalar")


def _is_empty_or_scalar(value: Json) -> bool:
    return not isinstance(value, list | dict) or not value


def _inline(value: Json) -> str:
    if isinstance(value, list):
        return "[]"
    if isinstance(value, dict):
        return "{}"
    return scalar(value)


def _lines(value: Json, indent: int) -> list[str]:
    pad = " " * indent
    if isinstance(value, dict) and value:
        lines = []
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError(f"mapping keys must be strings, not {type(key).__name__}")
            if _is_empty_or_scalar(item):
                lines.append(f"{pad}{scalar(key)}: {_inline(item)}")
            else:
                lines.append(f"{pad}{scalar(key)}:")
                lines.extend(_lines(item, indent + 2))
        return lines
    if isinstance(value, list) and value:
        lines = []
        for item in value:
            if _is_empty_or_scalar(item):
                lines.append(f"{pad}- {_inline(item)}")
            else:
                lines.append(f"{pad}-")
                lines.extend(_lines(item, indent + 2))
        return lines
    return [pad + _inline(value)]


def dump(value: Json) -> str:
    """A whole document."""
    return "\n".join(_lines(value, 0)) + "\n"
