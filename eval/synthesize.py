"""Generate baseline + treatment audio files for every utterance × engine.

Layout under output/eval/:
  output/eval/<engine>/<condition>/<utterance_id>.wav
    condition ∈ {baseline, treatment}
    baseline  = raw text into the engine, no preprocessing
    treatment = preprocess.pipeline.for_text(text) into the engine

Only Piper is wired by default — it's the fastest engine for iteration.
Add other engines by extending the ENGINES dict; each entry is a callable that
takes (text: str, out_path: Path) and writes a WAV file.
"""

from __future__ import annotations

import argparse
import wave
from pathlib import Path

from eval.dataset import ALL, Utterance
from preprocess.pipeline import for_text


def _piper_synth(text: str, out_path: Path) -> None:
    """Synthesize with Piper using the same voice as test_piper.py."""
    from piper import PiperVoice  # noqa: PLC0415
    onnx = Path("models/piper/de_DE-thorsten-high.onnx")
    if not onnx.exists():
        raise FileNotFoundError(f"Run test_piper.py first to download {onnx}")
    voice = PiperVoice.load(str(onnx))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wav_file:
        voice.synthesize_wav(text, wav_file)


ENGINES: dict[str, callable] = {
    "piper": _piper_synth,
    # add coqui/xtts/etc. here once their baseline synth path is factored out
}


def render_all(engine: str, root: Path, utterances: list[Utterance]) -> None:
    synth = ENGINES[engine]
    for u in utterances:
        for condition, text in [("baseline", u.text), ("treatment", for_text(u.text))]:
            out = root / engine / condition / f"{u.id}.wav"
            if out.exists():
                continue
            print(f"  [{engine}/{condition}] {u.id}: {text[:60]}...")
            synth(text, out)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", choices=list(ENGINES), default="piper")
    parser.add_argument("--out-root", type=Path, default=Path("output/eval"))
    args = parser.parse_args()
    render_all(args.engine, args.out_root, ALL)
    print(f"\nDone. {2 * len(ALL)} files under {args.out_root}/{args.engine}/")


if __name__ == "__main__":
    main()
