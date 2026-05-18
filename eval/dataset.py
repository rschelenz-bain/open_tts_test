"""Evaluation utterances across five failure-mode categories.

Each utterance is a single short German sentence chosen to stress one specific
preprocessing concern. The goal is differential scoring: an utterance should
score higher on the treatment path than the baseline path *if and only if*
preprocessing helps with that failure mode.

Categories (target: 20 utterances each for the full 100-item harness):
  KNOWN_SME       — terms covered by lexicon/glossary.yaml
  NOVEL_COMPOUND  — long compounds NOT in the glossary (splitter has to carry)
  LOANWORD        — Greek/Latin loanwords (Synthese, Therapie, ...)
  ACRONYM_NUMBER  — dates, currency, IBAN-like, abbreviations
  CONTROL         — general sentences without target stress; should score the
                    same on baseline and treatment (regression detector)

This file ships ~5 per category as a starter; expand to 20 each before running
a real eval. The constants are deliberately Python (not YAML) so a domain SME
can extend them inline without touching schema or build steps.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Utterance:
    id: str
    category: str
    text: str


KNOWN_SME: list[Utterance] = [
    Utterance("sme-01", "KNOWN_SME", "Eine neue Theorie zur Synthese natürlicher Sprache."),
    Utterance("sme-02", "KNOWN_SME", "Die Therapie beginnt morgen."),
    Utterance("sme-03", "KNOWN_SME", "Das Thema der heutigen Sitzung ist Mathematik."),
    Utterance("sme-04", "KNOWN_SME", "Der Rhythmus dieser Komposition ist ungewöhnlich."),
    Utterance("sme-05", "KNOWN_SME", "Synthetische Materialien finden in der Synthetik Anwendung."),
]

NOVEL_COMPOUND: list[Utterance] = [
    Utterance("nov-01", "NOVEL_COMPOUND", "Die Donaudampfschifffahrtsgesellschaft betreibt mehrere Schiffe."),
    Utterance("nov-02", "NOVEL_COMPOUND", "Ihre Berufsunfähigkeitsversicherung deckt diesen Fall ab."),
    Utterance("nov-03", "NOVEL_COMPOUND", "Die Krankenversicherungsbeitragsbemessungsgrenze wurde angehoben."),
    Utterance("nov-04", "NOVEL_COMPOUND", "Das Arbeitsunfähigkeitsbescheinigungsformular liegt vor."),
    Utterance("nov-05", "NOVEL_COMPOUND", "Wir besprechen die Sachschadenhaftpflichtversicherungsbedingungen."),
]

LOANWORD: list[Utterance] = [
    Utterance("loan-01", "LOANWORD", "Die Theorie zur Therapie ist umstritten."),
    Utterance("loan-02", "LOANWORD", "Die Mathematik der Synthese ist komplex."),
    Utterance("loan-03", "LOANWORD", "Synthese und Synthetik sind verwandte Begriffe."),
    Utterance("loan-04", "LOANWORD", "Welche Themen interessieren Sie am meisten?"),
    Utterance("loan-05", "LOANWORD", "Der Rhythmus der Sprache ist wichtig."),
]

ACRONYM_NUMBER: list[Utterance] = [
    Utterance("num-01", "ACRONYM_NUMBER", "Heute ist der 13. Mai 2026, es ist 14:30 Uhr."),
    Utterance("num-02", "ACRONYM_NUMBER", "Der Betrag beträgt 1.234,56 € pro Monat."),
    Utterance("num-03", "ACRONYM_NUMBER", "z.B. die GmbH oder Dr. Müllers Praxis."),
    Utterance("num-04", "ACRONYM_NUMBER", "Bitte zahlen Sie ggf. 500 € bis zum 31. Januar."),
    Utterance("num-05", "ACRONYM_NUMBER", "Termin am 03. Oktober 2026 um 09:00 Uhr."),
]

CONTROL: list[Utterance] = [
    Utterance("ctrl-01", "CONTROL", "Guten Morgen, schön dass Sie da sind."),
    Utterance("ctrl-02", "CONTROL", "Wie kann ich Ihnen heute weiterhelfen?"),
    Utterance("ctrl-03", "CONTROL", "Vielen Dank für Ihren Anruf."),
    Utterance("ctrl-04", "CONTROL", "Einen schönen Tag noch."),
    Utterance("ctrl-05", "CONTROL", "Bitte warten Sie einen Moment."),
]

ALL: list[Utterance] = [*KNOWN_SME, *NOVEL_COMPOUND, *LOANWORD, *ACRONYM_NUMBER, *CONTROL]


def by_category() -> dict[str, list[Utterance]]:
    out: dict[str, list[Utterance]] = {}
    for u in ALL:
        out.setdefault(u.category, []).append(u)
    return out


if __name__ == "__main__":
    cats = by_category()
    for cat, items in cats.items():
        print(f"{cat}: {len(items)} utterances")
        for u in items:
            print(f"  {u.id}: {u.text}")
    print(f"\nTotal: {len(ALL)} utterances ({len(cats)} categories)")
