"""Render the animated demo GIF used in the README.

Requires Pillow (pip install pillow).

Usage: python scripts/make_demo_gif.py [values...]
Writes assets/saiyan-sort-demo.gif.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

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


def frame(values, original, colors, caption, scale, aura=None, banner=None):
    img = Image.new("RGB", (W, H), BG)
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
            # Zenkai aura: translucent gold layers around the bar
            for k in range(4, 0, -1):
                pad = k * 4 + aura[1] * 3
                d.rectangle([x0 - pad, BASE_Y - h - pad, x1 + pad, BASE_Y], fill=GOLD + (28,))
        d.rectangle([x0, BASE_Y - h, x1, BASE_Y], fill=c)
        if v != original[i]:
            # the original power level, now gone: a dashed ghost outline
            oh = max(2, original[i] * scale)
            y = BASE_Y - oh
            for xs in range(int(x0), int(x1), 8):
                d.line([xs, y, min(xs + 4, x1), y], fill=FG, width=2)
        label = str(round(v))
        tw = d.textlength(label, font=F_SMALL)
        d.text((x0 + (bar_w - tw) / 2, BASE_Y - h - 18), label, font=F_SMALL, fill=FG)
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
    return img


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
        steps = 12
        for s in range(1, steps + 1):
            cur[i] = power + (after - power) * s / steps
            add(colors, f"[{i}] ZENKAI! max({rival} + 1, floor({rival} x 1.5))", 1, aura=(i, s % 3))
        cur[i] = after
        add(colors, f"[{i}] {power} -> {after}: came back stronger", 12, aura=(i, 0))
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
