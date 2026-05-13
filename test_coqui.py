"""Coqui TTS — German synthesis test using tts_models/de/thorsten/vits."""

import time
from pathlib import Path

from phonetics import for_text

OUTPUT_FILE = Path("output/coqui.wav")
GERMAN_TEXT = "Hallo! Dies ist ein Test der Sprachsynthese. Ich kann auf Deutsch sprechen."
MODEL_NAME = "tts_models/de/thorsten/vits"


def main():
    print("=== Coqui TTS (community fork) ===")
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    from TTS.api import TTS  # noqa: PLC0415

    print(f"  Loading model {MODEL_NAME!r} (downloads ~100MB on first run) ...")
    tts = TTS(model_name=MODEL_NAME, progress_bar=True, gpu=False)

    corrected = for_text(GERMAN_TEXT)
    print(f"  Synthesizing: {corrected!r}")
    t0 = time.perf_counter()
    tts.tts_to_file(text=corrected, file_path=str(OUTPUT_FILE))
    elapsed = time.perf_counter() - t0

    print(f"  Output: {OUTPUT_FILE}")
    print(f"  Time:   {elapsed:.2f}s")


if __name__ == "__main__":
    main()
