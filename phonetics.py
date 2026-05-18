"""German pronunciation corrections for TTS engines.

Lookup precedence per token:
  1. full surface form    -> single emit (SSML <phoneme> or respelling)
  2. compound morphemes   -> per-morpheme emit, joined by:
                              - <break time="20ms"/> for Piper SSML
                              - "-" (ASCII hyphen) for non-SSML engines
  3. neither              -> token passes through unchanged

Lexicon entries live in lexicon/glossary.yaml. Reload by re-importing.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from preprocess import compound

LEXICON_PATH = Path(__file__).parent / "lexicon" / "glossary.yaml"


def _load_lexicon() -> dict[str, dict]:
    with open(LEXICON_PATH, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    # Key by lowercase for case-insensitive lookup; preserve original casing in 'key'.
    return {k.lower(): {"key": k, **(v or {})} for k, v in data.items()}


LEXICON: dict[str, dict] = _load_lexicon()

# Backward-compat: expose the old CORRECTIONS dict shape for any external caller.
CORRECTIONS: dict[str, dict[str, str]] = {
    entry["key"]: {"ipa": entry["ipa"], "text": entry.get("respell", entry["key"])}
    for entry in LEXICON.values()
}

# Match runs of word characters (Unicode-aware in py3); strips surrounding punctuation.
_TOKEN_RE = re.compile(r"\w+", flags=re.UNICODE)


def _lookup(token: str) -> dict | None:
    return LEXICON.get(token.lower())


def _emit_piper_token(token: str) -> str:
    """Full -> <phoneme>. Compound -> mix of <phoneme> and plain, joined by <break>."""
    if entry := _lookup(token):
        return f'<phoneme alphabet="ipa" ph="{entry["ipa"]}">{token}</phoneme>'
    morphs = compound.split(token)
    if len(morphs) == 1:
        return token
    parts: list[str] = []
    for m in morphs:
        if entry := _lookup(m):
            parts.append(f'<phoneme alphabet="ipa" ph="{entry["ipa"]}">{m}</phoneme>')
        else:
            parts.append(m)
    return '<break time="20ms"/>'.join(parts)


def _emit_text_token(token: str) -> str:
    """Full -> respell. Compound -> mix of respellings + raw morphemes, hyphen-joined."""
    if entry := _lookup(token):
        return entry.get("respell", token)
    morphs = compound.split(token)
    if len(morphs) == 1:
        return token
    parts = [(_lookup(m) or {}).get("respell", m) for m in morphs]
    return "-".join(parts)


def for_piper(text: str) -> str:
    """Return SSML with known terms in <phoneme> and compound boundaries marked by <break>."""
    return f"<speak>{_TOKEN_RE.sub(lambda m: _emit_piper_token(m.group()), text)}</speak>"


def for_text(text: str) -> str:
    """Return text with respellings applied and compound boundaries marked by hyphens."""
    return _TOKEN_RE.sub(lambda m: _emit_text_token(m.group()), text)
