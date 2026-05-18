"""Blind rating CLI.

Plays baseline + treatment audio for each utterance in shuffled order; asks
the rater for a 1-5 pronunciation score per clip. Records results to a CSV.

Blinding: condition label is hidden from the rater (clips are presented as
"clip A" / "clip B" with order randomized per utterance). The CSV stores the
true label so analysis can unblind.

Usage:
    uv run python -m eval.rate \
        --engine piper \
        --rater alice \
        --out eval/results/piper_alice.csv

CSV columns: utterance_id, category, condition, score, rater, ts_iso
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import random
import shutil
import subprocess
import sys
from pathlib import Path

from eval.dataset import ALL


def _play(path: Path) -> None:
    """Best-effort cross-platform playback. macOS gets afplay; otherwise tries ffplay."""
    if shutil.which("afplay"):
        subprocess.run(["afplay", str(path)], check=False)
    elif shutil.which("ffplay"):
        subprocess.run(
            ["ffplay", "-nodisp", "-autoexit", "-loglevel", "error", str(path)],
            check=False,
        )
    else:
        print(f"  (no audio player found; manually play {path})", file=sys.stderr)
        input("  press enter when done...")


def _prompt_score(prompt: str) -> int:
    while True:
        s = input(prompt).strip().lower()
        if s == "r":
            return -1  # replay sentinel
        try:
            n = int(s)
            if 1 <= n <= 5:
                return n
        except ValueError:
            pass
        print("  enter 1-5, or 'r' to replay")


def rate_one(audio_root: Path, engine: str, utterance_id: str) -> dict[str, int]:
    """Play both conditions in randomized order; return {condition: score}."""
    files = {
        "baseline": audio_root / engine / "baseline" / f"{utterance_id}.wav",
        "treatment": audio_root / engine / "treatment" / f"{utterance_id}.wav",
    }
    order = list(files.items())
    random.shuffle(order)
    scores: dict[str, int] = {}
    for label, (cond, path) in zip(["A", "B"], order):
        while True:
            print(f"\n  [clip {label}]")
            _play(path)
            score = _prompt_score(f"  score (1=bad … 5=perfect, r=replay) > ")
            if score == -1:
                continue
            scores[cond] = score
            break
    return scores


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", required=True)
    parser.add_argument("--rater", required=True, help="Rater ID for the CSV")
    parser.add_argument("--audio-root", type=Path, default=Path("output/eval"))
    parser.add_argument("--out", type=Path, required=True, help="CSV output path")
    parser.add_argument("--seed", type=int, default=None, help="RNG seed for utterance order")
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    utts = list(ALL)
    random.shuffle(utts)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["utterance_id", "category", "condition", "score", "rater", "ts_iso"])
        for i, u in enumerate(utts, 1):
            print(f"\n--- {i}/{len(utts)}: {u.id} ({u.category}) ---")
            print(f"  text: {u.text}")
            scores = rate_one(args.audio_root, args.engine, u.id)
            ts = dt.datetime.now().isoformat(timespec="seconds")
            for cond, score in scores.items():
                w.writerow([u.id, u.category, cond, score, args.rater, ts])
            f.flush()
    print(f"\nWrote {args.out}")


if __name__ == "__main__":
    main()
