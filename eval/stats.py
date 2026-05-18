"""Analyze paired baseline-vs-treatment scores.

Inputs: one or more rating CSVs produced by eval.rate (columns:
utterance_id, category, condition, score, rater, ts_iso).

Reports per-category and overall:
  - Median (baseline, treatment) and median delta
  - 95% bootstrap CI on median delta (10k resamples by default)
  - Wilcoxon signed-rank p-value on paired deltas
  - Krippendorff's alpha across raters (ordinal metric) if multiple raters present

Decision rule from the plan: ship Phase 1 if median delta >= +0.5 and
Wilcoxon p < 0.05 overall.
"""

from __future__ import annotations

import argparse
import csv
import random
import statistics
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from scipy import stats as scipy_stats


def _load_rows(csv_paths: list[Path]) -> list[dict]:
    rows: list[dict] = []
    for p in csv_paths:
        with p.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                r["score"] = int(r["score"])
                rows.append(r)
    return rows


def _pair_by_utterance(rows: list[dict]) -> dict[tuple[str, str], dict[str, list[int]]]:
    """Group scores by (utterance, rater) and zip baseline/treatment.

    Returns {(utterance, rater): {"baseline": [scores], "treatment": [scores]}}.
    """
    grouped: dict[tuple[str, str], dict[str, list[int]]] = defaultdict(
        lambda: {"baseline": [], "treatment": []}
    )
    for r in rows:
        key = (r["utterance_id"], r["rater"])
        grouped[key][r["condition"]].append(r["score"])
    return grouped


def _bootstrap_median_delta_ci(deltas: list[float], n: int = 10000, alpha: float = 0.05) -> tuple[float, float]:
    if not deltas:
        return (float("nan"), float("nan"))
    rng = random.Random(0xC0FFEE)
    medians: list[float] = []
    for _ in range(n):
        sample = [rng.choice(deltas) for _ in deltas]
        medians.append(statistics.median(sample))
    medians.sort()
    lo = medians[int((alpha / 2) * n)]
    hi = medians[int((1 - alpha / 2) * n)]
    return lo, hi


def _krippendorff_alpha_ordinal(units: dict[str, dict[str, int]]) -> float:
    """Krippendorff's alpha for ordinal data across multiple raters.

    `units` maps unit-id -> {rater_id: score}. Returns NaN if fewer than 2 raters
    have at least one shared unit.
    """
    pairs: list[tuple[int, int]] = []
    for ratings in units.values():
        rs = list(ratings.values())
        if len(rs) < 2:
            continue
        pairs.extend(combinations(rs, 2))
    if not pairs:
        return float("nan")
    # Ordinal disagreement: squared rank difference, normalized.
    Do = sum((a - b) ** 2 for a, b in pairs) / len(pairs)
    all_scores = [s for r in units.values() for s in r.values()]
    if len(all_scores) < 2:
        return float("nan")
    mean = sum(all_scores) / len(all_scores)
    De = sum((s - mean) ** 2 for s in all_scores) * 2 / (len(all_scores) - 1)
    if De == 0:
        return float("nan")
    return 1 - Do / De


def analyze(csv_paths: list[Path]) -> None:
    rows = _load_rows(csv_paths)
    if not rows:
        print("no data")
        return

    pairs = _pair_by_utterance(rows)
    by_category: dict[str, list[float]] = defaultdict(list)
    overall_deltas: list[float] = []
    utterance_category: dict[str, str] = {r["utterance_id"]: r["category"] for r in rows}

    # Pair baseline/treatment per (utterance, rater): use mean if multiple scores per condition.
    for (uid, _rater), conds in pairs.items():
        if not conds["baseline"] or not conds["treatment"]:
            continue
        b = statistics.mean(conds["baseline"])
        t = statistics.mean(conds["treatment"])
        d = t - b
        overall_deltas.append(d)
        by_category[utterance_category[uid]].append(d)

    def _report(label: str, deltas: list[float]) -> None:
        if not deltas:
            print(f"  {label}: no paired data")
            return
        med = statistics.median(deltas)
        lo, hi = _bootstrap_median_delta_ci(deltas)
        try:
            w_stat, w_p = scipy_stats.wilcoxon(deltas, zero_method="zsplit")
            p_str = f"p={w_p:.4f}"
        except ValueError:
            p_str = "p=N/A"
        print(f"  {label:<18} n={len(deltas):3d}  median Δ = {med:+.2f}  "
              f"95% CI [{lo:+.2f}, {hi:+.2f}]  Wilcoxon {p_str}")

    print("=== Treatment minus baseline (per (utterance, rater)) ===")
    for cat in sorted(by_category):
        _report(cat, by_category[cat])
    print()
    _report("OVERALL", overall_deltas)

    # Krippendorff alpha across raters per condition
    print("\n=== Inter-rater reliability (Krippendorff α, ordinal) ===")
    for cond in ("baseline", "treatment"):
        units: dict[str, dict[str, int]] = defaultdict(dict)
        for r in rows:
            if r["condition"] != cond:
                continue
            units[r["utterance_id"]][r["rater"]] = r["score"]
        a = _krippendorff_alpha_ordinal(units)
        print(f"  {cond:<10} α = {a:.3f}  (target ≥ 0.6 to trust mean deltas)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path, nargs="+", help="One or more rating CSVs from eval.rate")
    args = parser.parse_args()
    analyze(args.csv)


if __name__ == "__main__":
    main()
