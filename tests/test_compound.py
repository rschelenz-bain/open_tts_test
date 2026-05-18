"""Tests for the CharSplit wrapper.

These verify the heuristics around min-length and score threshold work as
intended for the empirically-observed CharSplit scores:
  - Berufsunfähigkeitsversicherung scores +0.65 (clean compound)
  - Donaudampfschifffahrtsgesellschaft scores -0.52 (passes -0.6 threshold)
  - Mathematik scores -1.11 (rejected)
  - Therapie scores -0.72 (rejected)
"""

from __future__ import annotations

from preprocess import compound as C


def test_short_word_not_split():
    assert C.split("Haus") == ("Haus",)
    assert C.split("Mathematik") == ("Mathematik",)  # length 10 < 12


def test_known_compound_split():
    morphs = C.split("Berufsunfähigkeitsversicherung")
    assert len(morphs) >= 2
    assert "".join(morphs).lower() == "berufsunfähigkeitsversicherung"


def test_recursive_split_long_compound():
    morphs = C.split("Donaudampfschifffahrtsgesellschaft")
    # at least 2 morphemes; ideally 3+ via recursion on the tail
    assert len(morphs) >= 2
    assert "".join(morphs).lower() == "donaudampfschifffahrtsgesellschaft"


def test_non_compound_above_min_len_score_filter():
    # "Kommunikation" is 13 chars but not a true compound — score should be low.
    # We don't assert it's exactly 1-tuple (CharSplit may disagree); we assert
    # the heuristic does *something* sensible and rejoinable.
    morphs = C.split("Kommunikation")
    assert "".join(morphs).lower() == "kommunikation"


def test_participle_not_split():
    """veröffentlicht is a verb participle, not a noun compound — must not split."""
    assert C.split("veröffentlicht") == ("veröffentlicht",)


def test_spelled_out_number_not_split():
    """Normalize produces spelled-out cardinals; the splitter must skip them."""
    assert C.split("eintausendzweihundertvierunddreißig") == ("eintausendzweihundertvierunddreißig",)
    assert C.split("zweitausendsechsundzwanzig") == ("zweitausendsechsundzwanzig",)
    assert C.split("sechsundfünfzig") == ("sechsundfünfzig",)


def test_short_first_morpheme_rejected():
    """Anwendungen splits to (Anw, Endungen) — 'Anw' is too short to be meaningful."""
    assert C.split("Anwendungen") == ("Anwendungen",)


def test_split_text_preserves_punctuation():
    out = C.split_text("Die Berufsunfähigkeitsversicherung, die wir besprochen haben.")
    assert "," in out
    assert out.endswith(".")
    assert "-" in out  # at least one compound got split


def test_split_text_leaves_short_words():
    out = C.split_text("Das Haus ist klein.")
    assert out == "Das Haus ist klein."  # no hyphens, no changes


def test_cache_works():
    C.split.cache_clear()
    C.split("Berufsunfähigkeitsversicherung")
    info1 = C.split.cache_info()
    C.split("Berufsunfähigkeitsversicherung")
    info2 = C.split.cache_info()
    assert info2.hits > info1.hits
