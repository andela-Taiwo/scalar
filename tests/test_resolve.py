"""Core-schema resolution by the specification's own table, and safe plain words checked
against a real YAML 1.1 reader (PyYAML).
"""

import math

import pytest
import yaml
from hypothesis import given, settings
from hypothesis import strategies as st

from scalar.resolve import Scalar, resolve, safe_plain

SETTINGS = settings(max_examples=3000, deadline=None, derandomize=True)


@pytest.mark.parametrize(
    ("text", "value"),
    [
        # The YAML 1.2 core schema's examples (specification section 10.3.2).
        ("null", None),
        ("Null", None),
        ("NULL", None),
        ("~", None),
        ("", None),
        ("true", True),
        ("True", True),
        ("TRUE", True),
        ("false", False),
        ("0", 0),
        ("0o7", 7),
        ("0x3A", 58),
        ("-19", -19),
        ("+12", 12),
        ("0.", 0.0),
        ("-0.0", -0.0),
        (".5", 0.5),
        ("+12e03", 12000.0),
        ("-2E+05", -200000.0),
        (".inf", math.inf),
        ("-.Inf", -math.inf),
        ("+.INF", math.inf),
        # Words that YAML 1.1 reads differently, but 1.2 reads as text.
        ("yes", "yes"),
        ("No", "No"),
        ("on", "on"),
        ("0b101", "0b101"),
        ("1_000", "1_000"),
        ("1:30", "1:30"),
        ("2001-12-14", "2001-12-14"),
        ("tRUE", "tRUE"),
        ("0o8", "0o8"),
        ("0x", "0x"),
    ],
)
def test_the_core_schema(text: str, value: Scalar) -> None:
    got = resolve(text)
    assert type(got) is type(value)
    assert got == value


def test_not_a_number_is_a_float() -> None:
    for text in (".nan", ".NaN", ".NAN"):
        got = resolve(text)
        assert isinstance(got, float)
        assert math.isnan(got)


@pytest.mark.parametrize("text", ["yes", "No", "OFF", "y", "N", "null", "True", "~", " a", "a "])
def test_words_some_reader_would_misread_are_not_safe(text: str) -> None:
    assert not safe_plain(text)


@pytest.mark.parametrize("text", ["hello", "a b", "x-1.2/y", "_private", "Yesterday"])
def test_ordinary_words_are_safe(text: str) -> None:
    assert safe_plain(text)


words = st.one_of(
    st.text(alphabet="abyYnNoOeEsStTrRuUfFlL019_.-/: ~", max_size=8),
    st.sampled_from(["yes", "Yes", "no", "on", "Off", "y", "n", "true", "null", "~", "1e3"]),
)


@SETTINGS
@given(words)
def test_every_safe_word_reads_back_as_text_in_yaml_1_1(text: str) -> None:
    if not safe_plain(text):
        return
    assert resolve(text) == text
    assert yaml.safe_load(f"v: {text}\n") == {"v": text}
