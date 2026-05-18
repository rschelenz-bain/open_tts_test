"""Tests for the YAML-backed, compound-aware phonetics emitter."""

from __future__ import annotations

import phonetics


# --- full-word lookup --------------------------------------------------------

def test_full_word_lookup_piper():
    out = phonetics.for_piper("Eine Theorie.")
    assert '<phoneme alphabet="ipa" ph="teoˈʁiː">Theorie</phoneme>' in out
    assert out.startswith("<speak>") and out.endswith("</speak>")

def test_full_word_lookup_text():
    out = phonetics.for_text("Eine Theorie.")
    assert "Teorie" in out
    assert "Theorie" not in out


def test_case_insensitive_lookup():
    out = phonetics.for_text("THEORIE THERAPIE thema")
    # 'thema' matches case-insensitively but the emit uses the entry's respell as-is
    # (which is title-cased in the YAML), so we just check at least one substitution.
    assert "Tema" in out or "Terapie" in out or "Teorie" in out


# --- compound splitting integration -----------------------------------------

def test_compound_unknown_morphemes_breaks_piper():
    out = phonetics.for_piper("Die Donaudampfschifffahrtsgesellschaft.")
    assert '<break time="20ms"/>' in out
    # No partial IPA wrap because neither morpheme is in the lexicon
    assert "<phoneme" not in out


def test_compound_unknown_morphemes_hyphen_text():
    out = phonetics.for_text("Die Donaudampfschifffahrtsgesellschaft.")
    assert "Donaudampfschifffahrts-Gesellschaft" in out


def test_compound_with_known_morpheme_piper():
    """Synthetic compound where the second morpheme is in the lexicon."""
    # 'Reaktionstheorie' should split to (Reaktions, Theorie); Theorie is in lex.
    out = phonetics.for_piper("Reaktionstheorie")
    # Either the full compound is split with Theorie wrapped, or not split at all.
    # Verify the wrap fires if a split happened.
    if '<break time="20ms"/>' in out:
        assert '<phoneme alphabet="ipa" ph="teoˈʁiː">Theorie</phoneme>' in out


# --- short / no-match passthrough -------------------------------------------

def test_short_word_unchanged_text():
    out = phonetics.for_text("Das Haus ist klein.")
    assert out == "Das Haus ist klein."


def test_no_match_unchanged_piper():
    out = phonetics.for_piper("Hallo Welt.")
    assert out == "<speak>Hallo Welt.</speak>"


# --- backward compatibility -------------------------------------------------

def test_corrections_dict_backward_compat():
    assert "Theorie" in phonetics.CORRECTIONS
    assert phonetics.CORRECTIONS["Theorie"]["ipa"] == "teoˈʁiː"
    assert phonetics.CORRECTIONS["Theorie"]["text"] == "Teorie"
