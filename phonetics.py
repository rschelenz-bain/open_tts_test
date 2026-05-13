"""German pronunciation corrections for TTS engines.

Add entries to CORRECTIONS for words that are mispronounced.
Each entry needs:
  - 'ipa'  : IPA string used in Piper SSML <phoneme> tags
  - 'text' : phonetic respelling used for text-substitution engines (e.g. Coqui)

Common culprits: Greek/Latin loan words where 'th' is mispronounced as English θ
instead of German /t/, or 'y' is anglicised instead of rendered as /ʏ/.
"""

import re

# fmt: off
CORRECTIONS: dict[str, dict[str, str]] = {
    "Synthese":     {"ipa": "zʏnˈteːzə",   "text": "Syntese"},
    "Synthesen":    {"ipa": "zʏnˈteːzən",  "text": "Syntesen"},
    "synthetisch":  {"ipa": "zʏnˈteːtɪʃ",  "text": "Syntetisch"},
    "Synthetik":    {"ipa": "zʏnˈteːtɪk",  "text": "Syntetik"},
    "Therapie":     {"ipa": "teʁaˈpiː",    "text": "Terapie"},
    "Thema":        {"ipa": "ˈteːma",      "text": "Tema"},
    "Themen":       {"ipa": "ˈteːmən",     "text": "Temen"},
    "Theorie":      {"ipa": "teoˈʁiː",     "text": "Teorie"},
    "Theorien":     {"ipa": "teoˈʁiːən",   "text": "Teorien"},
    "Mathematik":   {"ipa": "mateˈmaːtɪk", "text": "Matematik"},
    "Rhythmus":     {"ipa": "ˈʁʏtmʊs",    "text": "Rütmus"},
}
# fmt: on


# Pre-compiled pattern: longest words first so "Theorien" beats "Theorie" at the
# same position, and "Mathematik" is consumed whole before "Thema" can fire inside it.
_SORTED_WORDS = sorted(CORRECTIONS, key=len, reverse=True)
_PATTERN = re.compile(
    "|".join(re.escape(w) for w in _SORTED_WORDS),
    flags=re.IGNORECASE,
)


def for_piper(text: str) -> str:
    """Return SSML with mispronounced words wrapped in <phoneme> tags (single pass)."""
    def _replace(m: re.Match) -> str:
        key = next(k for k in CORRECTIONS if k.lower() == m.group().lower())
        return f'<phoneme alphabet="ipa" ph="{CORRECTIONS[key]["ipa"]}">{m.group()}</phoneme>'

    return f"<speak>{_PATTERN.sub(_replace, text)}</speak>"


def for_text(text: str) -> str:
    """Return text with mispronounced substrings replaced by phonetic respellings (single pass)."""
    def _replace(m: re.Match) -> str:
        key = next(k for k in CORRECTIONS if k.lower() == m.group().lower())
        return CORRECTIONS[key]["text"]

    return _PATTERN.sub(_replace, text)
