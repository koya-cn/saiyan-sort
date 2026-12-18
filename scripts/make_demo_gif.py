"""Render the animated demo GIF used in the README.

Requires Pillow (pip install pillow).

Usage: python scripts/make_demo_gif.py [values...]
Writes assets/saiyan-sort-demo.gif.
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from saiyan_sort import saiyan_sort  # noqa: E402

W, H = 720, 405
BG = (18, 19, 26)
FG = (230, 232, 240)
MUTED = (120, 126, 145)
IDLE = (91, 107, 140)
RIVAL = (74, 144, 226)
DEAD = (226, 74, 74)
GOLD = (245, 194, 66)
OK = (63, 182, 168)
BOOSTED = (230, 126, 34)


def font(size):
    # DejaVu ships with most Linux distributions; Pillow's bundled font is the fallback.
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


F_TITLE = font(26)
F_TEXT = font(18)
F_SMALL = font(13)
F_BIG = font(40)

BASE_Y = 330
MAX_BAR = 220
FRAME_MS = 70


def frame(values, original, colors, caption, scale, aura=None, banner=None, flash=0, shake=None):
    # the room darkens while someone powers up
    img = Image.new("RGB", (W, H), (8, 8, 12) if aura else BG)
    d = ImageDraw.Draw(img, "RGBA")
    d.text((24, 16), "Saiyan Sort", font=F_TITLE, fill=FG)
    d.text((24, 52), caption, font=F_TEXT, fill=FG)

    n = len(values)
    slot = (W - 48) / n
    bar_w = slot * 0.62
    for i, (v, c) in enumerate(zip(values, colors)):
        x0 = 24 + i * slot + (slot - bar_w) / 2
        x1 = x0 + bar_w
        h = max(2, v * scale)
        if aura is not None and aura[0] == i:
            draw_aura(d, x0, x1, BASE_Y - h, BASE_Y, aura[1], aura[2])
        d.rectangle([x0, BASE_Y - h, x1, BASE_Y], fill=c)
        if aura is not None and aura[0] == i:
            # a hot core so the bar itself looks like it is glowing
            d.rectangle([x0 + bar_w * 0.3, BASE_Y - h + 4, x1 - bar_w * 0.3, BASE_Y], fill=(255, 250, 210, 150))
        if v != original[i]:
            # the original power level, now gone: a dashed ghost outline
            oh = max(2, original[i] * scale)
            y = BASE_Y - oh
            for xs in range(int(x0), int(x1), 8):
                d.line([xs, y, min(xs + 4, x1), y], fill=FG, width=2)
        label = str(round(v))
        tw = d.textlength(label, font=F_SMALL)
        d.text((x0 + (bar_w - tw) / 2, BASE_Y - h - 18), label, font=F_SMALL, fill=FG, stroke_width=2, stroke_fill=BG)
        idx = str(i)
        tw = d.textlength(idx, font=F_SMALL)
        d.text((x0 + (bar_w - tw) / 2, BASE_Y + 6), idx, font=F_SMALL, fill=MUTED)

    legend = [(RIVAL, "rival"), (DEAD, "nearly dead"), (GOLD, "Zenkai boost"), (OK, "survived"), (BOOSTED, "boosted")]
    x = 24
    for color, name in legend:
        d.rectangle([x, 372, x + 12, 384], fill=color)
        d.text((x + 18, 370), name, font=F_SMALL, fill=MUTED)
        x += 30 + d.textlength(name, font=F_SMALL)
    d.line([x + 4, 378, x + 20, 378], fill=FG, width=2)
    d.text((x + 26, 370), "original value", font=F_SMALL, fill=MUTED)

    if banner:
        tw = d.textlength(banner, font=F_BIG)
        d.rectangle([(W - tw) / 2 - 16, 120, (W + tw) / 2 + 16, 176], fill=(0, 0, 0, 170))
        d.text(((W - tw) / 2, 124), banner, font=F_BIG, fill=GOLD)
    if flash:
        d.rectangle([0, 0, W, H], fill=(255, 255, 255, flash))
    if shake:
        img = ImageChops.offset(img, *shake)
    return img


def flame(x0, x1, top, base, pad, spike, rng):
    """A flickering flame outline around a bar: ragged sides, tall spikes on top."""
    pts = []
    y = base
    while y > top:
        pts.append((x0 - pad - rng.random() * spike * 0.6, y))
        y -= 10
    width = x1 - x0 + 2 * pad
    n = max(4, int(width / 9))
    for k in range(n + 1):
        x = x0 - pad + width * k / n
        if k % 2 == 0:
            pts.append((x + rng.uniform(-3, 3), top - pad - spike * rng.uniform(1.2, 2.6)))
        else:
            pts.append((x, top - pad * 0.5))
    y = top
    while y < base:
        pts.append((x1 + pad + rng.random() * spike * 0.6, y))
        y += 10
    pts += [(x1 + pad, base), (x0 - pad, base)]
    return pts


def lightning(d, x, y0, y1, rng):
    pts = [(x, y0)]
    y = y0
    while y < y1:
        y += rng.uniform(8, 16)
        x += rng.uniform(-9, 9)
        pts.append((x, min(y, y1)))
    d.line(pts, fill=(150, 210, 255, 200), width=4)
    d.line(pts, fill=(245, 250, 255, 255), width=1)


def draw_aura(d, x0, x1, top, base, t, power):
    """Super Saiyan style aura. ``t`` seeds the flicker; ``power`` (0-1) scales it."""
    rng = random.Random(t)
    # opaque, cel-shaded layers: translucent yellow turns muddy on a dark background
    layers = [((235, 150, 20), 22, 30), ((255, 210, 50), 12, 19), ((255, 248, 200), 5, 9)]
    for color, pad, spike in layers:
        d.polygon(flame(x0, x1, top, base, pad * power, spike * power, rng), fill=color)
    for _ in range(int(14 * power)):
        px = rng.uniform(x0 - 24, x1 + 24)
        py = rng.uniform(top - 40, base)
        r = rng.uniform(1.2, 3)
        d.ellipse([px - r, py - r, px + r, py + r], fill=(255, 245, 170, 220))
    if power > 0.5:
        for _ in range(rng.choice([1, 2, 2, 3])):
            side = rng.choice([x0 - 10, x1 + 10])
            y0 = rng.uniform(top - 30, (top + base) / 2)
            lightning(d, side, y0, y0 + rng.uniform(30, 70), rng)


def build(values):
    out, logs = saiyan_sort(values)
    boosts = {log.index: log for log in logs}
    scale = MAX_BAR / max(max(out), max(values))
    cur = list(values)
    done = [OK] + [IDLE] * (len(values) - 1)
    frames, durations = [], []

    def add(colors, caption, hold, **kw):
        frames.append(frame(cur, values, colors, caption, scale, **kw))
        durations.append(FRAME_MS * hold)

    add(done, f"Input: {values}", 18)
    for i in range(1, len(values)):
        rival, power = cur[i - 1], cur[i]
        colors = list(done)
        colors[i - 1] = RIVAL
        colors[i] = IDLE
        add(colors, f"[{i}] power {power} vs rival {rival}", 10)
        if i not in boosts:
            colors[i] = OK
            add(colors, f"[{i}] {power} >= {rival}: survived", 10)
            done[i] = OK
            continue
        after = boosts[i].after
        colors[i] = DEAD
        add(colors, f"[{i}] {power} < {rival}: nearly dead...", 12)
        colors[i] = GOLD
        rng = random.Random(i)
        steps = 16
        for s in range(1, steps + 1):
            # ease-out growth, with the aura flaring up as the power rises
            p = 1 - (1 - s / steps) ** 2
            cur[i] = power + (after - power) * p
            add(colors, f"[{i}] ZENKAI! max({rival} + 1, floor({rival} x 1.5))", 1,
                aura=(i, i * 1000 + s, 0.4 + 0.6 * p),
                flash=170 if s == 1 else 0,
                shake=(rng.randint(-4, 4), rng.randint(-3, 3)) if s < steps - 3 else None)
        cur[i] = after
        for s in range(6):
            add(colors, f"[{i}] {power} -> {after}: came back stronger", 2,
                aura=(i, i * 1000 + 100 + s, 1.0 - s * 0.12))
        done[i] = BOOSTED
    add(done, f"Output: {out}", 10)
    add(done, "Sorted. Your data is gone.", 45, banner="SORTED!")
    return frames, durations


def main():
    dest = ROOT / "assets" / "saiyan-sort-demo.gif"
    values = [int(v) for v in sys.argv[1:]] or [20, 5, 40, 80, 10, 200, 150, 400]
    frames, durations = build(values)
    dest.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(dest, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True)
    print(f"{dest}: {len(frames)} frames, {sum(durations) / 1000:.1f}s, {dest.stat().st_size // 1024} KiB")


if __name__ == "__main__":
    main()
