"""Piper TTS — German synthesis test using de_DE-thorsten-medium ONNX voice."""

import time
import wave
from pathlib import Path

import requests

from phonetics import for_text

MODELS_DIR = Path("models/piper")
OUTPUT_FILE = Path("output/piper.wav")
MODEL_NAME = "de_DE-thorsten-high"
BASE_URL = (
    "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0"
    "/de/de_DE/thorsten/high"
)
GERMAN_TEXT = "Hallo! Dies ist ein Test der Sprachsynthese. Ich kann auf Deutsch sprechen."


def download_if_missing(filename: str) -> Path:
    dest = MODELS_DIR / filename
    if dest.exists():
        return dest
    url = f"{BASE_URL}/{filename}"
    print(f"  Downloading {filename} ...")
    resp = requests.get(url, stream=True, timeout=60)
    resp.raise_for_status()
    dest.write_bytes(resp.content)
    print(f"  Saved to {dest}")
    return dest


def main():
    print("=== Piper TTS ===")
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    onnx_path = download_if_missing(f"{MODEL_NAME}.onnx")
    download_if_missing(f"{MODEL_NAME}.onnx.json")

    from piper import PiperVoice  # noqa: PLC0415

    voice = PiperVoice.load(str(onnx_path))

    corrected = for_text(GERMAN_TEXT)
    print(f"  Synthesizing: {corrected!r}")
    t0 = time.perf_counter()
    with wave.open(str(OUTPUT_FILE), "wb") as wav_file:
        voice.synthesize_wav(corrected, wav_file)
    elapsed = time.perf_counter() - t0

    print(f"  Output: {OUTPUT_FILE}")
    print(f"  Time:   {elapsed:.2f}s")


if __name__ == "__main__":
    main()
