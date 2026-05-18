"""Fish Speech — currently skipped.

The pip-installed `fish-speech` package (HEAD of fishaudio/fish-speech) only
exposes its internal `TTSInferenceEngine`, which expects a pre-launched llama
worker thread + DAC decoder. There is no high-level synthesize() API; the
project is designed to be driven by its HTTP server (`tools/api_server.py`),
which is not shipped in the pip install.

In addition, the installed code targets the newer S2 architecture
(default checkpoint `checkpoints/s2-pro`), while fish-speech-1.5 weights use a
different VQ-GAN decoder and are incompatible. The S1-mini replacement on HF
is gated behind a content agreement, so it cannot be auto-downloaded.

To actually run Fish Speech against this test passage, the recommended path is:

    git clone https://github.com/fishaudio/fish-speech.git
    cd fish-speech && pip install -e .[cpu]
    # accept HF agreement for fishaudio/openaudio-s1-mini
    huggingface-cli download fishaudio/openaudio-s1-mini --local-dir checkpoints/s1-mini
    python tools/api_server.py --listen 127.0.0.1:8080 --llama-checkpoint-path checkpoints/s1-mini
    # then POST text in another shell

Until that's wired up, this script exits cleanly with code 0 so `run_all.py`
keeps going.
"""

import sys


def main():
    print("=== Fish Speech (skipped) ===")
    print("  Fish Speech requires a running HTTP server (see file docstring).")
    print("  No output produced.")


if __name__ == "__main__":
    main()
    sys.exit(0)
