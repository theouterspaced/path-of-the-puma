"""Compare a freshly synthesized bank to the shipped Ogg recordings by PCM."""
import argparse
from pathlib import Path

import numpy as np
import soundfile as sf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank", type=Path, help="game/sound in the independent --audio build")
    target = parser.parse_args().bank
    reference = Path(__file__).resolve().parents[1] / "game/sound"
    expected = {p.name for p in reference.glob("*.snd")}
    names = {p.name for p in target.glob("*.snd")}
    if not names or names != expected:
        raise SystemExit(f"Differing sound set: {sorted(names ^ expected)[:10]}")
    seconds = 0.0
    bad = []
    for key in sorted(names):
        a, sa = sf.read(reference / key, dtype="float32")
        b, sb = sf.read(target / key, dtype="float32")
        if sa != sb or not np.array_equal(a, b):
            bad.append(key)
        seconds += len(a) / sa
    if bad:
        raise SystemExit(f"Different PCM for {len(bad)} tracks: {', '.join(bad[:12])}")
    print(f"Matched {len(names)} recordings, {seconds:.3f} s of PCM.")


if __name__ == "__main__":
    main()
