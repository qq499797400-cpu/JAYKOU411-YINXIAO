"""Lay the climax stem set into one preview mix, climax at CLIMAX seconds.

Run from the project root (the folder that holds audio_out/ and stems/):
    python scripts/build_climax.py

Stems live in audio_out/climax_kit/ (rendered with `earshot sfx render`, see README).
Each layer gets a target peak level (dBFS) so the balance is reproducible;
the summed mix is normalised to -1 dBFS at the end.
"""
import os

import numpy as np
import soundfile as sf

SR = 48000
CLIMAX = 3.5          # the hit lands here
TOTAL = 6.5           # preview length

# (file, start time, target peak dBFS)
STEMS = [
    ("audio_out/climax_kit/01_build_riser_3s.wav", CLIMAX - 3.0, -7.0),    # build ends at the cut
    ("audio_out/climax_kit/02_wing_whoosh_1.4s.wav", CLIMAX - 1.4, -10.0),   # wing peaks 0.24 s before the cut
    ("audio_out/climax_kit/03_impact_body_1.3s.wav", CLIMAX, -1.0),           # body: loudest
    ("audio_out/climax_kit/04_impact_air_0.85s.wav", CLIMAX, -15.0),         # crack on top
    ("audio_out/sub_drop_3s.wav", CLIMAX, -3.0),         # low end tail
]


def load(path):
    y, sr = sf.read(path)
    if y.ndim > 1:
        y = y.mean(1)
    assert sr == SR, (path, sr)
    return y.astype(np.float64)


def main():
    mix = np.zeros(int(TOTAL * SR))
    print("layer gains:")
    for path, start, target in STEMS:
        y = load(path)
        pk = 20 * np.log10(np.abs(y).max() + 1e-12)
        gain = target - pk
        print("  %-26s peak %6.1f -> %5.1f dB (gain %+.1f)"
              % (os.path.basename(path), pk, target, gain))
        i = int(round(start * SR))
        if i < 0:
            y, i = y[-i:], 0
        n = min(len(y), len(mix) - i)
        mix[i:i + n] += y[:n] * 10 ** (gain / 20)

    fi, fo = int(0.005 * SR), int(0.30 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)
    mix[-fo:] *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, fo)))

    mix *= 10 ** (-1 / 20) / np.abs(mix).max()
    os.makedirs("audio_out/climax_kit", exist_ok=True)
    sf.write("audio_out/climax_kit/00_climax_stack_preview.wav", mix.astype(np.float32), SR, subtype="PCM_24")

    print("\nmix: %.2f s, peak %.2f dBFS"
          % (len(mix) / SR, 20 * np.log10(np.abs(mix).max())))
    for k in range(int(TOTAL / 0.25)):
        s = mix[int(k * 0.25 * SR):int((k + 1) * 0.25 * SR)]
        db = 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-12)
        mark = " <== climax" if abs(k * 0.25 - CLIMAX) < 1e-6 else ""
        print("  %4.2fs %6.0f dB %s%s"
              % (k * 0.25, db, "#" * max(0, int((db + 60) / 1.1)), mark))


if __name__ == "__main__":
    main()
