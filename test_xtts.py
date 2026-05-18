"""XTTS-v2 — multilingual German synthesis via Coqui's xtts_v2 model."""

import os
import time
from pathlib import Path

# Accept Coqui Public Model License non-interactively (required for XTTS).
os.environ["COQUI_TOS_AGREED"] = "1"

from preprocess.pipeline import for_text  # noqa: E402
from text import GERMAN_TEXT  # noqa: E402

OUTPUT_FILE = Path("output/xtts.wav")
MODEL_NAME = "tts_models/multilingual/multi-dataset/xtts_v2"
SPEAKER = "Ana Florence"


def main():
    print("=== XTTS-v2 (Coqui multilingual) ===")
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    from TTS.api import TTS  # noqa: PLC0415

    print(f"  Loading model {MODEL_NAME!r} (downloads ~1.8GB on first run) ...")
    tts = TTS(model_name=MODEL_NAME, progress_bar=True, gpu=False)

    corrected = for_text(GERMAN_TEXT)
    print(f"  Synthesizing: {corrected!r}")
    t0 = time.perf_counter()
    tts.tts_to_file(
        text=corrected,
        file_path=str(OUTPUT_FILE),
        speaker=SPEAKER,
        language="de",
        split_sentences=True,
    )
    elapsed = time.perf_counter() - t0

    print(f"  Output: {OUTPUT_FILE}")
    print(f"  Time:   {elapsed:.2f}s")


if __name__ == "__main__":
    main()
