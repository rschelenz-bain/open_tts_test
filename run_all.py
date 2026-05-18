"""Run all TTS tests sequentially and report results."""

import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = [
    ("Piper TTS", "test_piper.py"),
    ("Bark TTS", "test_bark.py"),
    ("Coqui TTS", "test_coqui.py"),
    ("XTTS-v2", "test_xtts.py"),
    ("SpeechT5 (DE)", "test_speecht5.py"),
    ("Fish Speech", "test_fish_speech.py"),
    ("OuteTTS", "test_outetts.py"),
]


def main():
    results = []
    for label, script in SCRIPTS:
        print(f"\n{'='*50}")
        print(f"Running: {label}")
        print(f"{'='*50}")
        t0 = time.perf_counter()
        proc = subprocess.run([sys.executable, script])
        elapsed = time.perf_counter() - t0
        results.append((label, script, proc.returncode, elapsed))

    print(f"\n{'='*50}")
    print("SUMMARY")
    print(f"{'='*50}")
    for label, script, code, elapsed in results:
        status = "OK" if code == 0 else f"FAILED (exit {code})"
        print(f"  {label:<20} {elapsed:6.1f}s  {status}")

    print("\nOutput files:")
    for f in sorted(Path("output").glob("*.wav")):
        size_kb = f.stat().st_size // 1024
        print(f"  {f}  ({size_kb} KB)")

    print("\nPlay with: afplay output/<model>.wav")


if __name__ == "__main__":
    main()
