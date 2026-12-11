"""What a plain (unquoted) scalar means, under the YAML 1.2 core schema.

    null    null | Null | NULL | ~ | (empty)
    bool    true | True | TRUE | false | False | FALSE
    int     [-+]?[0-9]+ | 0o[0-7]+ | 0x[0-9a-fA-F]+
    float   [-+]?(\\.[0-9]+ | [0-9]+(\\.[0-9]*)?)([eE][-+]?[0-9]+)?
            [-+]?(\\.inf | \\.Inf | \\.INF) | \\.nan | \\.NaN | \\.NAN
    str     anything else

YAML 1.1 readers, still common (PyYAML is one), read many more words as something other than
text: `yes`, `no`, `on`, `off`, `y` and `n` as booleans, `0777` as octal, `1_000` as a
thousand, `1:30` as ninety, and dates as dates. A word is safe to write unquoted only when
readers of both versions read it back as the same text.
"""

from __future__ import annotations

import re

type Scalar = bool | int | float | str | None

_NULL = {"null", "Null", "NULL", "~", ""}
_TRUE = {"true", "True", "TRUE"}
_FALSE = {"false", "False", "FALSE"}
_INT = re.compile(r"[-+]?[0-9]+")
_OCT = re.compile(r"0o[0-7]+")
_HEX = re.compile(r"0x[0-9a-fA-F]+")
_FLOAT = re.compile(r"[-+]?(\.[0-9]+|[0-9]+(\.[0-9]*)?)([eE][-+]?[0-9]+)?")
_INF = re.compile(r"([-+]?)\.(inf|Inf|INF)")
_NAN = re.compile(r"\.(nan|NaN|NAN)")

# The words YAML 1.1 reads as booleans or null (the 1.1 type repository lists y and n too).
_YAML11_WORDS = {
    *(f(w) for w in ("yes", "no", "on", "off", "true", "false", "null") for f in
      (str.lower, str.title, str.upper)),
    "y", "Y", "n", "N", "~",
}  # fmt: skip
_SAFE_PLAIN = re.compile(r"[A-Za-z_](?:[A-Za-z0-9_./ -]*[A-Za-z0-9_./-])?")


def resolve(text: str) -> Scalar:
    """The value of a plain scalar under the YAML 1.2 core schema."""
    if text in _NULL:
        return None
    if text in _TRUE:
        return True
    if text in _FALSE:
        return False
    if _INT.fullmatch(text):
        return int(text)
    if _OCT.fullmatch(text):
        return int(text[2:], 8)
    if _HEX.fullmatch(text):
        return int(text[2:], 16)
    if _FLOAT.fullmatch(text):
        return float(text)
    m = _INF.fullmatch(text)
    if m:
        return float("-inf") if m[1] == "-" else float("inf")
    if _NAN.fullmatch(text):
        return float("nan")
    return text


def safe_plain(text: str) -> bool:
    """Whether a string can be written unquoted and read back as the same text by YAML 1.1
    and 1.2 readers alike.

    Deliberately narrow: a letter or underscore first; then letters, digits, `_ . / -` and
    inner spaces; never a word either version reads as a boolean or null.
    """
    return (
        bool(_SAFE_PLAIN.fullmatch(text)) and text not in _YAML11_WORDS and (resolve(text) == text)
    )
