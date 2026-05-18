"""German text normalization for TTS.

Expands numbers, dates, times, currency, and abbreviations into spoken form
before the text reaches compound-splitter or lexicon-lookup stages.

Order of operations matters: currency must run before plain numbers because
"1.234,56 €" contains a number that should not be expanded standalone.
"""

from __future__ import annotations

import re

from num2words import num2words

# German month names indexed 1-12.
MONTHS = (
    "",
    "Januar", "Februar", "März", "April", "Mai", "Juni",
    "Juli", "August", "September", "Oktober", "November", "Dezember",
)

# Common abbreviations the TTS mishandles. Keep this list small and curated;
# expand only when an entry is demonstrably mispronounced in the eval set.
ABBREVIATIONS: dict[str, str] = {
    "z.B.":   "zum Beispiel",
    "z. B.":  "zum Beispiel",
    "u.a.":   "unter anderem",
    "u. a.":  "unter anderem",
    "bzw.":   "beziehungsweise",
    "ggf.":   "gegebenenfalls",
    "usw.":   "und so weiter",
    "etc.":   "et cetera",
    "d.h.":   "das heißt",
    "d. h.":  "das heißt",
    "ca.":    "circa",
    "Dr.":    "Doktor",
    "Prof.":  "Professor",
    "Nr.":    "Nummer",
    "Str.":   "Straße",
    "Mio.":   "Millionen",
    "Mrd.":   "Milliarden",
    "Tsd.":   "Tausend",
    "Hr.":    "Herr",
    "Fr.":    "Frau",
}

_ABBREV_PATTERN = re.compile(
    "|".join(re.escape(k) for k in sorted(ABBREVIATIONS, key=len, reverse=True))
)

# "1.234,56 €" / "1234,56 €" / "1234 €" / "€ 1234,56"
_CURRENCY_PATTERN = re.compile(
    r"(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{1,2}))?\s*€"
    r"|€\s*(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{1,2}))?"
)

# "13. Mai 2026" or "13. Mai" (year optional)
_DATE_LONG_PATTERN = re.compile(
    r"\b(\d{1,2})\.\s*(" + "|".join(MONTHS[1:]) + r")(?:\s+(\d{4}))?\b"
)

# "14:30" or "14:30 Uhr"
_TIME_PATTERN = re.compile(r"\b([01]?\d|2[0-3]):([0-5]\d)(?:\s*Uhr)?\b")

# Standalone ordinal: "13." not followed by a month name. Use after _DATE_LONG_PATTERN.
_ORDINAL_PATTERN = re.compile(r"\b(\d{1,3})\.(?!\d)")

# Plain integer or decimal with German comma. Use last.
_NUMBER_PATTERN = re.compile(r"\b(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?\b")


def _de(n: int | float, **kw) -> str:
    return num2words(n, lang="de", **kw)


def _strip_thousands(s: str) -> int:
    return int(s.replace(".", ""))


def expand_currency(text: str) -> str:
    def repl(m: re.Match) -> str:
        whole = m.group(1) or m.group(3)
        frac = m.group(2) or m.group(4)
        euros = _strip_thousands(whole)
        out = f"{_de(euros)} Euro"
        if frac:
            cents = int(frac.ljust(2, "0"))
            out += f" {_de(cents)} Cent"
        return out
    return _CURRENCY_PATTERN.sub(repl, text)


def expand_date_long(text: str) -> str:
    def repl(m: re.Match) -> str:
        day = int(m.group(1))
        month = m.group(2)
        year = m.group(3)
        out = f"{_de(day, to='ordinal')}r {month}"
        if year:
            out += f" {_de(int(year), to='year')}"
        return out
    return _DATE_LONG_PATTERN.sub(repl, text)


def expand_time(text: str) -> str:
    def repl(m: re.Match) -> str:
        h, mm = int(m.group(1)), int(m.group(2))
        if mm == 0:
            return f"{_de(h)} Uhr"
        return f"{_de(h)} Uhr {_de(mm)}"
    return _TIME_PATTERN.sub(repl, text)


def expand_ordinal(text: str) -> str:
    def repl(m: re.Match) -> str:
        n = int(m.group(1))
        if n == 0 or n > 999:
            return m.group(0)
        return f"{_de(n, to='ordinal')}r"
    return _ORDINAL_PATTERN.sub(repl, text)


def expand_numbers(text: str) -> str:
    def repl(m: re.Match) -> str:
        whole = _strip_thousands(m.group(1))
        frac = m.group(2)
        out = _de(whole)
        if frac:
            digits = " ".join(_de(int(d)) for d in frac)
            out += f" Komma {digits}"
        return out
    return _NUMBER_PATTERN.sub(repl, text)


def expand_abbreviations(text: str) -> str:
    return _ABBREV_PATTERN.sub(lambda m: ABBREVIATIONS[m.group(0)], text)


def normalize(text: str) -> str:
    """Run the full normalization pipeline in dependency order.

    Currency before numbers (€-bearing numbers shouldn't be re-expanded).
    Long dates before ordinals (so "13. Mai" wins over standalone "13.").
    Abbreviations last so expanded text isn't re-matched.
    """
    text = expand_currency(text)
    text = expand_date_long(text)
    text = expand_time(text)
    text = expand_ordinal(text)
    text = expand_numbers(text)
    text = expand_abbreviations(text)
    return text
