"""Unit tests for preprocess.normalize.

Each test asserts a substring is present rather than full equality, because
num2words output may include " und " connectors that vary by version.
"""

from __future__ import annotations

import pytest

from preprocess import normalize as N


# --- currency ----------------------------------------------------------------

@pytest.mark.parametrize(
    "text, must_contain",
    [
        ("1.234,56 €", ["eintausendzweihundertvierunddreißig", "Euro", "sechsundfünfzig", "Cent"]),
        ("1234,56 €", ["eintausendzweihundertvierunddreißig", "Euro", "sechsundfünfzig", "Cent"]),
        ("500 €", ["fünfhundert", "Euro"]),
        ("€ 99,99", ["neunundneunzig", "Euro", "neunundneunzig", "Cent"]),
    ],
)
def test_currency(text, must_contain):
    out = N.expand_currency(text)
    for s in must_contain:
        assert s in out, f"missing {s!r} in {out!r}"
    assert "€" not in out


# --- dates -------------------------------------------------------------------

def test_date_with_year():
    out = N.expand_date_long("13. Mai 2026")
    assert "Mai" in out
    assert "zweitausendsechsundzwanzig" in out
    assert "dreizehn" in out

def test_date_without_year():
    out = N.expand_date_long("13. Mai")
    assert "Mai" in out
    assert "dreizehn" in out
    assert "zweitausend" not in out


# --- time --------------------------------------------------------------------

@pytest.mark.parametrize(
    "text, must_contain, must_not",
    [
        ("14:30 Uhr", ["vierzehn", "Uhr", "dreißig"], []),
        ("09:00", ["neun", "Uhr"], ["null"]),
        ("00:05", ["null", "Uhr", "fünf"], []),
    ],
)
def test_time(text, must_contain, must_not):
    out = N.expand_time(text)
    for s in must_contain:
        assert s in out, f"missing {s!r} in {out!r}"
    for s in must_not:
        assert s not in out


# --- ordinals ----------------------------------------------------------------

def test_ordinal_standalone():
    out = N.expand_ordinal("der 3. Platz")
    assert "drit" in out

def test_ordinal_long_date_handled_separately():
    # full pipeline: date should win
    out = N.normalize("am 13. Mai 2026")
    assert "Mai" in out
    assert "zweitausendsechsundzwanzig" in out


# --- abbreviations -----------------------------------------------------------

@pytest.mark.parametrize(
    "text, must_contain",
    [
        ("z.B. heute", ["zum Beispiel"]),
        ("z. B. heute", ["zum Beispiel"]),
        ("Dr. Müller", ["Doktor"]),
        ("bzw. später", ["beziehungsweise"]),
        ("ggf. nicht", ["gegebenenfalls"]),
    ],
)
def test_abbreviations(text, must_contain):
    out = N.expand_abbreviations(text)
    for s in must_contain:
        assert s in out


# --- full pipeline -----------------------------------------------------------

def test_full_pipeline_corpus():
    """Smoke-test against the shared test corpus."""
    from text import GERMAN_TEXT
    out = N.normalize(GERMAN_TEXT)
    # critical substitutions present:
    assert "Euro" in out and "Cent" in out
    assert "zum Beispiel" in out
    assert "Mai" in out and "zweitausendsechsundzwanzig" in out
    assert "Uhr" in out
    # no digits left over (except in "Donaudampfschifffahrtsgesellschaft" which has none anyway):
    import re
    leftover_digits = re.findall(r"\d", out)
    assert not leftover_digits, f"digits not normalized: {leftover_digits}, full text: {out}"
    # no euro symbol left:
    assert "€" not in out
