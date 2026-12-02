"""Farma sound effects drawn by code (no model, no licence issue): place, capture, roll, win, seesaw, flip, goal.
usage: sfx.py <out_dir>   -> <name>.ogg (Opus mono 48 kHz, loudness-normalised)"""
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(SR * d)) / SR


def env(n, a=0.002, d=0.15):
    x = np.arange(n) / SR
    return np.minimum(x / a, 1) * np.exp(-x / d)


def knock(f=180, d=0.12, bright=1.0):
    """Soft wooden knock: damped partials + short noise click."""
    x = t(d)
    s = sum(np.sin(2 * np.pi * f * m * x) / m for m in (1, 2.76, 5.4)) * env(len(x), 0.001, d / 4)
    s += bright * 0.3 * rng.standard_normal(len(x)) * env(len(x), 0.0005, 0.004)
    return s


def chime(f, d=0.6):
    x = t(d)
    return (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * 2 * f * x)) * env(len(x), 0.003, d / 3)


def mix(*parts):
    """parts: (offset_s, signal)"""
    n = max(int(o * SR) + len(s) for o, s in parts)
    out = np.zeros(n)
    for o, s in parts:
        i = int(o * SR)
        out[i:i + len(s)] += s
    return out


def place():
    return knock(200, 0.14)


def capture():
    # pop + quick upward sweep
    x = t(0.25)
    sweep = np.sin(2 * np.pi * np.cumsum(np.linspace(300, 1200, len(x))) / SR) * env(len(x), 0.005, 0.06)
    return mix((0, knock(260, 0.1, 1.5)), (0.04, 0.6 * sweep))


def roll():
    # dice rattle: random wooden ticks thinning out
    parts, o = [], 0.0
    for i in range(14):
        o += 0.02 + 0.012 * i * rng.random()
        parts.append((o, 0.5 * knock(380 + 200 * rng.random(), 0.05, 1.2)))
    return mix(*parts)


def win():
    notes = [523.25, 659.25, 783.99, 1046.5]
    return mix(*[(0.11 * i, chime(f, 0.9 if i == 3 else 0.5)) for i, f in enumerate(notes)])


def seesaw():
    # soft wooden creak (filtered noise with slow pitch wobble) + thump
    x = t(0.5)
    car = np.sin(2 * np.pi * (140 * x + 8 * np.sin(2 * np.pi * 3 * x)))
    creak = car * (0.4 + 0.6 * rng.random(len(x))) * env(len(x), 0.05, 0.25)
    return mix((0, 0.5 * creak), (0.38, knock(120, 0.18)))


def flip():
    x = t(0.12)
    return 0.6 * rng.standard_normal(len(x)) * env(len(x), 0.01, 0.03) * np.sin(2 * np.pi * 9 * x) ** 2


def goal():
    return mix((0, chime(783.99, 0.5)), (0.12, chime(1046.5, 0.9)), (0, 0.4 * knock(150, 0.2)))


def write(sig, out):
    sig = sig / (np.max(np.abs(sig)) + 1e-9) * 0.8
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        with wave.open(tmp.name, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((sig * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp.name, "-af", "loudnorm=I=-16:TP=-1.5",
                        "-ar", "48000", "-ac", "1", "-c:a", "libopus", "-b:a", "64k", str(out)], check=True)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name in ("place", "capture", "roll", "win", "seesaw", "flip", "goal"):
        write(globals()[name](), out / f"{name}.ogg")
        print(out / f"{name}.ogg")


def loop_music(src, out, xfade=4.0):
    """Seamless loop: blend the last `xfade` seconds over the start, drop the tail (wrap point stays continuous)."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(src), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    x = int(xfade * SR)
    body = a[:-x].copy()
    w = np.linspace(0, 1, x)[:, None]
    body[:x] = a[-x:] * np.cos(w * np.pi / 2) + a[:x] * np.sin(w * np.pi / 2)  # equal-power crossfade
    mono = body.mean(axis=1)
    write(mono / (np.max(np.abs(mono)) + 1e-9) * 0.8, out)
