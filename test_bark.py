"""Bark TTS — German synthesis test using suno/bark with de_speaker_0 preset."""

import time
from pathlib import Path

import numpy as np
import scipy.io.wavfile as wavfile
import torch

from preprocess.pipeline import for_text
from text import GERMAN_TEXT

OUTPUT_FILE = Path("output/bark.wav")
VOICE_PRESET = "v2/de_speaker_0"


def main():
    print("=== Bark TTS (suno/bark via transformers) ===")
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    device = (
        "mps" if torch.backends.mps.is_available()
        else "cuda" if torch.cuda.is_available()
        else "cpu"
    )
    print(f"  Device: {device}")

    from transformers import AutoProcessor, BarkModel  # noqa: PLC0415

    print("  Loading model (downloads ~1.5GB on first run) ...")
    processor = AutoProcessor.from_pretrained("suno/bark")
    model = BarkModel.from_pretrained("suno/bark", torch_dtype=torch.float32)
    model = model.to(device)

    corrected = for_text(GERMAN_TEXT)
    inputs = processor(corrected, voice_preset=VOICE_PRESET)
    inputs = {k: v.to(device) for k, v in inputs.items()}

    print(f"  Synthesizing: {corrected!r}")
    t0 = time.perf_counter()
    with torch.no_grad():
        audio_array = model.generate(**inputs)
    elapsed = time.perf_counter() - t0

    audio_np = audio_array.cpu().numpy().squeeze().astype(np.float32)
    # normalize to int16
    audio_int16 = (audio_np / np.max(np.abs(audio_np)) * 32767).astype(np.int16)
    sample_rate = model.generation_config.sample_rate
    wavfile.write(str(OUTPUT_FILE), sample_rate, audio_int16)

    print(f"  Output: {OUTPUT_FILE}")
    print(f"  Time:   {elapsed:.2f}s")


if __name__ == "__main__":
    main()
