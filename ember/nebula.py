"""Nebula face: a portrait drawn deterministically from an individual's DNA.

The same DNA always gives the same face; different DNA gives different colours,
cloud shapes, eye spacing, glow and expression. Only numpy and Pillow are needed,
so it works headless (in Docker, in CI) as well as in the GUI.

Young individuals see (and are seen) blurrier and paler, like an infant's
vision; the face sharpens and saturates as they age.
"""
from __future__ import annotations

import colorsys
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from .dna import DNA


def _value_noise(rng: np.random.Generator, size: int, cells: int) -> np.ndarray:
    grid = (rng.random((cells, cells)) * 255).astype(np.uint8)
    img = Image.fromarray(grid, "L").resize((size, size), Image.BICUBIC)
    return np.asarray(img, dtype=np.float32) / 255.0


def _fbm(rng: np.random.Generator, size: int, octaves: int = 5, base: int = 3) -> np.ndarray:
    out = np.zeros((size, size), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        out += amp * _value_noise(rng, size, base * 2**o)
        total += amp
        amp *= 0.5
    return out / total


def _hsv(h: float, s: float, v: float) -> np.ndarray:
    return np.array(colorsys.hsv_to_rgb(h % 1.0, s, v), np.float32)


def _glow(xx, yy, cx, cy, r):
    return np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r))


def render_face(dna: DNA, size: int = 512, age_years: float = 10.0) -> Image.Image:
    g = dna.genome
    t = dna.temperament
    # Seed only from the DNA so the same individual always gets the same face.
    salt_seed = int(sum(x * 1e6 for x in g[:8]))
    rng = np.random.default_rng(salt_seed + int(dna.fingerprint, 16) % (2**32))

    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size  # 0..1

    # --- palette: three related hues ---------------------------------------
    h0 = g[0]
    h1 = h0 + 0.12 + 0.4 * g[1]
    h2 = h0 - 0.08 - 0.3 * g[2]
    c_deep = _hsv(h0, 0.85, 0.35)
    c_mid = _hsv(h1, 0.75, 0.85)
    c_hot = _hsv(h2, 0.35 + 0.3 * g[3], 1.0)

    # --- cloud shape: rotated ellipse mask warped by fractal noise ----------
    warp_x = _fbm(rng, size) - 0.5
    warp_y = _fbm(rng, size) - 0.5
    strength = 0.15 + 0.25 * g[4]
    wx = np.clip(xx + warp_x * strength, 0, 1)
    wy = np.clip(yy + warp_y * strength, 0, 1)
    detail = _fbm(rng, size, octaves=6, base=2 + int(g[5] * 4))
    ix = (wx * (size - 1)).astype(int)
    iy = (wy * (size - 1)).astype(int)
    detail = detail[iy, ix]

    ang = g[6] * math.pi
    rx, ry = 0.32 + 0.12 * g[7], 0.38 + 0.1 * g[8]
    dx, dy = wx - 0.5, wy - 0.52
    u = dx * math.cos(ang) + dy * math.sin(ang)
    v = -dx * math.sin(ang) + dy * math.cos(ang)
    mask = np.exp(-((u / rx) ** 2 + (v / ry) ** 2) * 1.6)

    density = np.clip(mask * (0.35 + 1.1 * detail) - 0.12, 0, 1) ** (0.9 + 0.6 * g[9])

    # gradient: black -> deep -> mid -> hot
    d = density[..., None]
    img = (np.clip(d * 2, 0, 1) * c_deep
           + np.clip(d * 2 - 0.5, 0, 1) * (c_mid - c_deep)
           + np.clip(d * 2 - 1.2, 0, 1) * (c_hot - c_mid))

    # --- face: two eye-stars, a soft mouth arc -----------------------------
    spacing = 0.09 + 0.07 * g[10]
    eye_y = 0.44 + 0.05 * (g[11] - 0.5)
    eye_r = 0.012 + 0.012 * g[12]
    glow_r = eye_r * (2 + 2 * t["curiosity"])
    eye_col = _hsv(h1 + 0.5 * g[13], 0.25, 1.0)
    for side in (-1, 1):
        ex = 0.5 + side * spacing
        img += _glow(xx, yy, ex, eye_y, glow_r)[..., None] * eye_col * 0.5
        img += _glow(xx, yy, ex, eye_y, eye_r)[..., None] * 0.9

    # mouth: sociable individuals smile, cautious ones keep a straight line
    smile = (t["sociability"] - 0.4) * 0.08
    width = 0.08 + 0.06 * g[14]
    mouth_y = eye_y + 0.16 + 0.03 * g[15]
    for k in np.linspace(-1, 1, 24):
        mx = 0.5 + k * width
        my = mouth_y + smile * (1 - k * k)
        img += _glow(xx, yy, mx, my, 0.006)[..., None] * c_hot * 0.35

    # --- background stars ---------------------------------------------------
    n_stars = 120 + int(200 * g[16])
    sx = rng.integers(0, size, n_stars)
    sy = rng.integers(0, size, n_stars)
    sb = rng.random(n_stars) ** 3
    img[sy, sx] += sb[:, None] * 1.5

    img = np.clip(1.0 - np.exp(-1.8 * img), 0, 1)  # soft tone-map, no blown-out cores

    # --- infant senses: blur and desaturate when young ----------------------
    maturity = min(1.0, age_years / 5.0)
    if maturity < 1.0:
        grey = img.mean(axis=2, keepdims=True)
        sat = 0.25 + 0.75 * maturity
        img = grey + (img - grey) * sat
    out = Image.fromarray((img * 255).astype(np.uint8), "RGB")
    if maturity < 1.0:
        out = out.filter(ImageFilter.GaussianBlur(radius=(1 - maturity) * size / 64))
    return out


def save_face(dna: DNA, path: Path, size: int = 512, age_years: float = 10.0) -> Path:
    path = Path(path)
    render_face(dna, size, age_years).save(path)
    return path
