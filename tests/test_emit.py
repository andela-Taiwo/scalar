"""The emitter, checked by reading what it writes back with PyYAML, a YAML 1.1 reader."""

import math

import pytest
import yaml
from hypothesis import given, settings
from hypothesis import strategies as st

from scalar.emit import Json, dump, quote, scalar

SETTINGS = settings(max_examples=1500, deadline=None, derandomize=True)


def test_a_small_document_by_hand() -> None:
    data: Json = {"name": "web", "replicas": 3, "ports": [80, 443], "env": {"DEBUG": "no"}, "x": []}
    assert dump(data) == (
        'name: web\nreplicas: 3\nports:\n  - 80\n  - 443\nenv:\n  DEBUG: "no"\nx: []\n'
    )


@pytest.mark.parametrize(
    ("value", "text"),
    [
        ("no", '"no"'),
        ("0777", '"0777"'),
        ("1:30", '"1:30"'),
        ("2001-12-14", '"2001-12-14"'),
        ("", '""'),
        (" padded", '" padded"'),
        ("a\nb", '"a\\nb"'),
        ("café", '"caf\\xe9"'),
        ("🙂", '"\\U0001f642"'),
        (1e16, "1.0e+16"),
        (0.1, "0.1"),
        (-0.0, "-0.0"),
        (math.inf, ".inf"),
        (-math.inf, "-.inf"),
        (None, "null"),
        (True, "true"),
    ],
)
def test_scalars_that_readers_would_misread_are_quoted_or_spelled_safely(
    value: Json, text: str
) -> None:
    assert scalar(value) == text


def test_quoted_strings_read_back_in_pyyaml() -> None:
    for text in ("no", "a\tb\x85c\u2028d", "\x00\x7f", "\\\"'", "🙂 ok"):
        assert yaml.safe_load(f"v: {quote(text)}\n") == {"v": text}


keys = st.text(st.characters(codec="utf-8", exclude_categories=["Cs"]), max_size=6)
strings = st.one_of(
    st.text(st.characters(codec="utf-8", exclude_categories=["Cs"]), max_size=10),
    st.sampled_from(["yes", "No", "on", "y", "~", "null", "0777", "1e3", "1_0", "1:30", "#x"]),
)
scalars = st.one_of(
    st.none(),
    st.booleans(),
    st.integers(-(10**20), 10**20),
    st.floats(allow_nan=False),
    strings,
)
documents = st.recursive(
    scalars,
    lambda inner: st.one_of(st.lists(inner, max_size=4), st.dictionaries(keys, inner, max_size=4)),
    max_leaves=15,
)


def _same(a: object, b: object) -> bool:
    """Equal, and of the same type all the way down (so 1 is not True, nor 1.0)."""
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b, strict=True))
    if isinstance(a, dict) and isinstance(b, dict):
        return list(a) == list(b) and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, float) and isinstance(b, float) and a == 0 == b:
        return math.copysign(1, a) == math.copysign(1, b)
    return type(a) is type(b) and a == b


@SETTINGS
@given(documents)
def test_pyyaml_reads_back_exactly_what_was_written(data: Json) -> None:
    text = dump(data)
    assert _same(yaml.safe_load(text), data), text
