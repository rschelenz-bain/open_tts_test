"""SpeechT5 — German synthesis using a community fine-tune of microsoft/speecht5_tts."""

import time
from pathlib import Path

import soundfile as sf
import torch

from preprocess.pipeline import for_text
from text import GERMAN_TEXT

OUTPUT_FILE = Path("output/speecht5.wav")
MODEL_NAME = "Sandiago21/speecht5_finetuned_mozilla_foundation_common_voice_13_german"
VOCODER_NAME = "microsoft/speecht5_hifigan"
XVECTOR_DATASET = "Matthijs/cmu-arctic-xvectors"


def main():
    print("=== SpeechT5 (German fine-tune) ===")
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    from datasets import load_dataset  # noqa: PLC0415
    from transformers import (  # noqa: PLC0415
        SpeechT5ForTextToSpeech,
        SpeechT5HifiGan,
        SpeechT5Processor,
    )

    print(f"  Loading processor + model {MODEL_NAME!r} ...")
    processor = SpeechT5Processor.from_pretrained(MODEL_NAME)
    model = SpeechT5ForTextToSpeech.from_pretrained(MODEL_NAME)
    vocoder = SpeechT5HifiGan.from_pretrained(VOCODER_NAME)

    print(f"  Loading speaker x-vectors from {XVECTOR_DATASET!r} ...")
    xvec = load_dataset(XVECTOR_DATASET, split="validation")
    speaker_emb = torch.tensor(xvec[7306]["xvector"]).unsqueeze(0)

    corrected = for_text(GERMAN_TEXT)
    print(f"  Synthesizing: {corrected!r}")
    inputs = processor(text=corrected, return_tensors="pt")
    t0 = time.perf_counter()
    with torch.no_grad():
        speech = model.generate_speech(
            inputs["input_ids"], speaker_emb, vocoder=vocoder
        )
    elapsed = time.perf_counter() - t0

    sf.write(str(OUTPUT_FILE), speech.numpy(), samplerate=16000)
    print(f"  Output: {OUTPUT_FILE}")
    print(f"  Time:   {elapsed:.2f}s")


if __name__ == "__main__":
    main()
