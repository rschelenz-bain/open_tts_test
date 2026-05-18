"""End-to-end German TTS preprocessing pipeline.

Pipeline:  text -> normalize -> (compound-split + lexicon-lookup + emit)

The compound-split and lookup stages are folded into phonetics.for_piper /
phonetics.for_text — each token is checked against the lexicon first, and
falls through to compound-split only when the full word isn't a known term.

Use:
    from preprocess.pipeline import for_piper, for_text
    ssml      = for_piper("Heute um 14:30 Uhr beginnt die Therapie.")
    plain     = for_text("Heute um 14:30 Uhr beginnt die Therapie.")
"""

from __future__ import annotations

import argparse
import statistics
import time

import phonetics
from preprocess import normalize


def for_piper(text: str) -> str:
    """Full preprocess + SSML emit for Piper / engines that honor <phoneme>."""
    return phonetics.for_piper(normalize.normalize(text))


def for_text(text: str) -> str:
    """Full preprocess + text-respell emit for Coqui/XTTS/Bark/etc."""
    return phonetics.for_text(normalize.normalize(text))


def _benchmark(text: str, runs: int = 1000) -> dict[str, float]:
    """Time the pipeline; return min/median/p95/max in milliseconds."""
    samples: list[float] = []
    for _ in range(runs):
        t0 = time.perf_counter()
        for_piper(text)
        for_text(text)
        samples.append((time.perf_counter() - t0) * 1000)
    samples.sort()
    return {
        "runs": runs,
        "min_ms": samples[0],
        "median_ms": statistics.median(samples),
        "p95_ms": samples[int(0.95 * len(samples))],
        "max_ms": samples[-1],
    }


def _cli() -> None:
    parser = argparse.ArgumentParser(description="Run or benchmark the TTS preprocessing pipeline.")
    parser.add_argument("--benchmark", action="store_true", help="Run latency benchmark on the test corpus.")
    parser.add_argument("--runs", type=int, default=1000)
    parser.add_argument("--text", type=str, help="Custom input (default: use text.GERMAN_TEXT)")
    args = parser.parse_args()

    if args.text:
        sample = args.text
    else:
        from text import GERMAN_TEXT
        sample = GERMAN_TEXT

    if args.benchmark:
        stats = _benchmark(sample, runs=args.runs)
        print(f"Pipeline latency over {stats['runs']} runs (both emit paths per run):")
        print(f"  min:    {stats['min_ms']:.2f} ms")
        print(f"  median: {stats['median_ms']:.2f} ms")
        print(f"  p95:    {stats['p95_ms']:.2f} ms")
        print(f"  max:    {stats['max_ms']:.2f} ms")
        budget_ms = 30.0
        verdict = "PASS" if stats["p95_ms"] < budget_ms else "FAIL"
        print(f"  budget: {budget_ms} ms p95 -> {verdict}")
    else:
        print("=== normalize ===")
        print(normalize.normalize(sample))
        print()
        print("=== for_piper ===")
        print(for_piper(sample))
        print()
        print("=== for_text ===")
        print(for_text(sample))


if __name__ == "__main__":
    _cli()
