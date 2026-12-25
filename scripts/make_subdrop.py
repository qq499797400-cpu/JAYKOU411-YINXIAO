"""Extend an earshot sub-drop render so its low end sustains for the whole target length.

earshot's `sfx render pro_sub_drop/* --dur N` pads the tail with digital silence.
This script keeps the rendered hit and replaces the silent pad with a decaying
sine at the drop's landing pitch, crossfaded into the original tail.

Usage:
    python make_subdrop.py <src.wav> <dst.wav> [target_seconds]
"""
import sys

import numpy as np
import soundfile as sf


def landing_pitch(seg, sr):
    w = np.hanning(len(seg))
    zp = 8
    sp = np.abs(np.fft.rfft(seg * w, zp * len(seg)))
    f = np.fft.rfftfreq(zp * len(seg), 1 / sr)
    sub = np.where((f > 25) & (f < 150))[0]
    i = sub[np.argmax(sp[sub])]
    al, be, ga = (np.log(sp[j] + 1e-12) for j in (i - 1, i, i + 1))
    d = 0.5 * (al - ga) / (al - 2 * be + ga)
    return f[i] + d * (f[1] - f[0])


def extend(src, dst, target=3.0):
    y, sr = sf.read(src)
    if y.ndim > 1:
        y = y.mean(1)
    y = y.astype(np.float64)

    # pitch the drop has landed on by the end of its natural tail
    f0 = landing_pitch(y[int(0.90 * sr):int(1.45 * sr)], sr)

    ts = 1.45                      # splice point (s)
    xf0, xf1 = ts - 0.30, ts + 0.10
    r0 = 20 * np.log10(
        np.sqrt((y[int((ts - 0.32) * sr):int((ts - 0.08) * sr)] ** 2).mean()) + 1e-12
    )

    # sustain: same pitch (tiny downward glide), decays 16 dB to the end, 2nd harmonic
    n = int(round((target - xf0) * sr))
    t = np.arange(n) / sr
    T = target - xf0
    amp = 10 ** ((r0 - 16.0 * (t / T)) / 20) * np.sqrt(2)
    freq = f0 * (1 - 0.015 * (t / T))
    phase = 2 * np.pi * np.cumsum(freq) / sr
    tail = amp * np.sin(phase) + 0.07 * amp * np.sin(2 * phase)

    fl = int(0.25 * sr)
    tail[-fl:] *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, fl)))

    i0 = int(round(xf0 * sr))
    total = int(round(target * sr))
    out = np.concatenate([y[:i0], tail])[:total]
    if len(out) < total:
        out = np.pad(out, (0, total - len(out)))

    cb = int(round((xf1 - xf0) * sr))
    wnd = 0.5 - 0.5 * np.cos(np.pi * np.linspace(0, 1, cb))
    out[i0:i0 + cb] = y[i0:i0 + cb] * (1 - wnd) + tail[0:cb] * wnd

    peak = np.abs(out).max()
    if peak > 10 ** (-1 / 20):
        out *= 10 ** (-1 / 20) / peak
    sf.write(dst, out.astype(np.float32), sr, subtype="PCM_24")

    print("%s: f0 %.1f Hz, %.3f s, peak %.2f dBFS"
          % (dst, f0, len(out) / sr, 20 * np.log10(np.abs(out).max())))
    env = [20 * np.log10(np.sqrt((out[int(k * .2 * sr):int((k + 1) * .2 * sr)] ** 2).mean()) + 1e-12)
           for k in range(int(target / 0.2))]
    print("   " + " ".join("%.0f" % e for e in env))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("usage: make_subdrop.py <src.wav> <dst.wav> [target_seconds]")
    target = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
    extend(sys.argv[1], sys.argv[2], target)
