"""Draw the preview images shipped in audio_out/.

- audio_out/sub_drop_preview.png   waveform + spectrogram of both sub drops
- audio_out/climax_kit/alignment.png  five-lane stem alignment chart

Run from the project root:  python scripts/make_previews.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import soundfile as sf
from scipy.signal import spectrogram

BG, PANEL, LINE, GRID, TEXT, DIM = "#0f1115", "#161a21", "#4ea8ff", "#2a3140", "#dfe6f0", "#8b97a8"


def style(ax):
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=DIM, labelsize=8)
    for s in ax.spines.values():
        s.set_color(GRID)


def read(path):
    y, sr = sf.read(path)
    if y.ndim > 1:
        y = y.mean(1)
    return y, sr


def sub_drop_preview():
    jobs = [("audio_out/sub_drop_3s.wav", "sub_drop_3s  (F1 44 Hz)"),
            ("audio_out/sub_drop_3s_deep.wav", "sub_drop_3s_deep  (D1 37 Hz)")]
    fig, axes = plt.subplots(2, 2, figsize=(11, 5.6),
                             gridspec_kw={"width_ratios": [3, 2]}, facecolor=BG)
    for r, (f, title) in enumerate(jobs):
        y, sr = read(f)
        t = np.arange(len(y)) / sr
        ax = axes[r, 0]
        style(ax)
        ax.plot(t, y, lw=0.6, color=LINE)
        ax.axhline(0, color=GRID, lw=0.6)
        ax.set_xlim(0, len(y) / sr)
        ax.set_ylim(-1.05, 1.05)
        ax.set_title(title, color=TEXT, fontsize=10, loc="left")
        ax.set_ylabel("amplitude", color=DIM, fontsize=8)
        for i in range(1, int(len(y) / sr) + 1):
            ax.axvline(i, color=GRID, lw=0.5, ls=":")

        ax = axes[r, 1]
        style(ax)
        fr, tt, S = spectrogram(y, sr, nperseg=4096, noverlap=3072, mode="magnitude")
        keep = fr <= 220
        Sd = 20 * np.log10(S[keep] + 1e-12)
        Sd = np.clip(Sd, Sd.max() - 70, Sd.max())
        ax.pcolormesh(tt, fr[keep], Sd, shading="auto", cmap="magma")
        ax.set_ylim(0, 220)
        ax.set_xlim(0, len(y) / sr)
        ax.set_title("spectrogram (0-220 Hz)", color=TEXT, fontsize=9, loc="left")
        ax.set_xlabel("seconds", color=DIM, fontsize=8)
    plt.tight_layout()
    plt.savefig("audio_out/sub_drop_preview.png", dpi=140, facecolor=fig.get_facecolor())
    plt.close(fig)


def alignment():
    climax = 3.5
    # file, label, gain shown, start time in the preview timeline
    lanes = [
        ("audio_out/climax_kit/01_build_riser_3s.wav", "build riser 3.0s - tail at climax", 0.45, 0.5),
        ("audio_out/climax_kit/02_wing_whoosh_1.4s.wav", "wing whoosh 1.4s - tail at climax", 0.46, 2.1),
        ("audio_out/climax_kit/03_impact_body_1.3s.wav", "impact body 1.3s - head at climax", 0.70, 3.5),
        ("audio_out/climax_kit/04_impact_air_0.85s.wav", "impact air 0.85s - head at climax", 0.18, 3.5),
        ("audio_out/climax_kit/05_sub_drop_3s.wav", "sub drop 3.0s - head at climax", 0.79, 3.5),
    ]
    fig, axes = plt.subplots(len(lanes), 1, figsize=(11, 7), sharex=True, facecolor=BG)
    fig.suptitle("climax kit alignment - climax at 3.5 s (levels as in preview mix)",
                 color=TEXT, fontsize=11, y=0.97)
    for ax, (f, label, g, start) in zip(axes, lanes):
        y, sr = read(f)
        y = y * g
        t = np.arange(len(y)) / sr
        style(ax)
        ax.plot(t + start, y, lw=0.6, color=LINE)
        ax.axhline(0, color=GRID, lw=0.6)
        ax.set_xlim(0, 6.5)
        ax.set_ylim(-1.1, 1.1)
        ax.text(0.02, 0.72, label, transform=ax.transAxes, color=TEXT, fontsize=9)
        ax.tick_params(left=False, labelleft=False)
        ax.axvline(climax, color="#ff5d5d", lw=1.0, ls="--")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig("audio_out/climax_kit/alignment.png", dpi=140, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs("audio_out/climax_kit", exist_ok=True)
    sub_drop_preview()
    alignment()
    print("wrote audio_out/sub_drop_preview.png and audio_out/climax_kit/alignment.png")
