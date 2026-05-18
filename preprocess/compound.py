"""German compound splitter wrapping CharSplit.

CharSplit returns BINARY splits ranked by a log-prob-like score. We:
  - skip short words (< MIN_LEN chars) — splitting "Therapie" or "Mathematik"
    is almost always wrong (smoke-tested: scores -0.72 / -1.11)
  - accept the top-1 split only if its score >= SCORE_THRESHOLD
  - recursively split the longer half if it's still >= MIN_LEN, building an
    n-way decomposition out of the binary primitives
  - LRU-cache per-word to keep p95 well under the 30ms budget on real text
"""

from __future__ import annotations

from functools import lru_cache

from charsplit import Splitter

MIN_LEN = 12               # words shorter than this don't get split
MIN_FIRST_MORPHEME_LEN = 4  # first-level split must yield both halves >= this
MIN_MORPHEME_LEN = 8        # recursive splits must produce morphemes at least this
SCORE_THRESHOLD = -0.5      # CharSplit top-1 must score at least this
LONG_WORD_LEN = 25          # words this long get a relaxed threshold
LONG_WORD_THRESHOLD = -0.7  # ... because real giant compounds tend to score lower

# Substring markers that indicate the token is a spelled-out cardinal number
# (German numbers connect with "und" and stack "hundert"/"tausend"/"million").
_NUMBER_STEMS = ("tausend", "hundert", "million", "milliard")

_splitter = Splitter()


def _looks_like_spelled_number(word: str) -> bool:
    """True if the token is almost certainly a normalized German number."""
    w = word.lower()
    if any(s in w for s in _NUMBER_STEMS):
        return True
    # 21-99 cardinals: lowercase, "und"-connected, long enough to not be a real word.
    if word.islower() and "und" in w and len(w) >= MIN_LEN:
        return True
    return False


def _binary_split(word: str) -> tuple[str, str] | None:
    """Return the top-ranked (head, tail) if it clears the heuristics, else None."""
    if len(word) < MIN_LEN:
        return None
    if _looks_like_spelled_number(word):
        return None
    ranked = _splitter.split_compound(word)
    if not ranked:
        return None
    score, head, tail = ranked[0]
    threshold = LONG_WORD_THRESHOLD if len(word) >= LONG_WORD_LEN else SCORE_THRESHOLD
    if score < threshold:
        return None
    # Reject splits with very short head/tail — these are usually nonsense ("Anw"+"Endungen").
    if len(head) < MIN_FIRST_MORPHEME_LEN or len(tail) < MIN_FIRST_MORPHEME_LEN:
        return None
    return head, tail


@lru_cache(maxsize=4096)
def split(word: str) -> tuple[str, ...]:
    """Return morphemes for `word`. If the word doesn't look like a compound,
    returns a 1-tuple with the original word unchanged.

    Recursion only fires when the resulting morphemes would both still be at
    least MIN_MORPHEME_LEN. This prevents pathological over-splits like
    "Versicherung" -> "Ver-Sicherung" or "Gesellschaft" -> "Gesell-Schaft".
    """
    primary = _binary_split(word)
    if primary is None:
        return (word,)
    head, tail = primary
    head_cased = head.lower() if word[0].islower() else head[0].upper() + head[1:]
    # Only recurse on the tail when the next split would yield two reasonably-long parts.
    if len(tail) >= MIN_LEN:
        sub = _binary_split(tail)
        if sub and len(sub[0]) >= MIN_MORPHEME_LEN and len(sub[1]) >= MIN_MORPHEME_LEN:
            return (head_cased, *split(tail))
    return (head_cased, tail)


def split_text(text: str, sep: str = "-") -> str:
    """Apply `split` to each whitespace-separated token, joining morphemes with `sep`."""
    out = []
    for tok in text.split(" "):
        morphs = split(tok.strip(".,;:!?\"'"))
        if len(morphs) == 1:
            out.append(tok)
        else:
            # preserve trailing punctuation
            trailing = ""
            for ch in reversed(tok):
                if ch in ".,;:!?\"'":
                    trailing = ch + trailing
                else:
                    break
            out.append(sep.join(morphs) + trailing)
    return " ".join(out)
