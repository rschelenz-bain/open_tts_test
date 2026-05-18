"""Shared test passage used by every TTS engine script.

Designed to stress-test:
  - Date (ordinal + month name) and 24-h time
  - German-formatted currency (1.234,56 €)
  - Abbreviations (z.B., GmbH)
  - Greek/Latin loanwords covered by phonetics.py (Theorie, Synthese, Rhythmus, Mathematik)
  - Em-dash and colon punctuation
  - Long compound noun (Donaudampfschifffahrtsgesellschaft)
"""

GERMAN_TEXT = (
    "Guten Morgen! Heute ist der 13. Mai 2026, und es ist 14:30 Uhr. "
    "Eine neue Theorie zur Synthese natürlicher Sprache wurde an der "
    "Universität Heidelberg veröffentlicht. "
    "Können moderne Modelle mit Zahlen wie 1.234,56 €, Abkürzungen wie "
    "z.B. oder GmbH, sowie Fremdwörtern wie Rhythmus und Mathematik "
    "korrekt umgehen? "
    "Das ist eine spannende Frage — vor allem für mehrsprachige Anwendungen. "
    "Übrigens: Die Donaudampfschifffahrtsgesellschaft ist ein klassisches "
    "Beispiel für deutsche Komposita. "
    "Wir werden sehen, ob alle Modelle das gut meistern."
)
