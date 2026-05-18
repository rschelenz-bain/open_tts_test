"""OuteTTS 0.3 — LLM-based multilingual TTS with a native German default speaker."""

import time
from pathlib import Path

from preprocess.pipeline import for_text
from text import GERMAN_TEXT

OUTPUT_FILE = Path("output/outetts.wav")
MODEL_PATH = "OuteAI/OuteTTS-0.3-1B"
MODEL_VERSION = "0.3"
SPEAKER = "de_male_1"


def main():
    print("=== OuteTTS 0.3 ===")
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    import outetts  # noqa: PLC0415

    print(f"  Loading {MODEL_PATH!r} via HuggingFace transformers backend ...")
    cfg = outetts.HFModelConfig_v2(
        model_path=MODEL_PATH,
        tokenizer_path=MODEL_PATH,
    )
    interface = outetts.InterfaceHF(model_version=MODEL_VERSION, cfg=cfg)
    speaker = interface.load_default_speaker(SPEAKER)

    corrected = for_text(GERMAN_TEXT)
    print(f"  Synthesizing ({SPEAKER}): {corrected!r}")
    t0 = time.perf_counter()
    output = interface.generate(
        config=outetts.GenerationConfig(text=corrected, speaker=speaker),
    )
    elapsed = time.perf_counter() - t0

    output.save(str(OUTPUT_FILE))
    print(f"  Output: {OUTPUT_FILE}")
    print(f"  Time:   {elapsed:.2f}s")


if __name__ == "__main__":
    main()
