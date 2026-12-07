"""Generate the animated GIFs used in README.md.

    python docs/make_gifs.py

Needs Pillow (pip install pillow). Writes docs/before-after.gif and
docs/how-it-works.gif. The animations are illustrations of WheelGuard's
filtering rule, not screen recordings.
"""
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 20
DT = 1.0 / FPS

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "C:/Windows/Fonts", "/Library/Fonts"]


def font(size, bold=False):
    names = ["DejaVuSans-Bold.ttf", "arialbd.ttf"] if bold else ["DejaVuSans.ttf", "arial.ttf"]
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


BG = (246, 247, 250)
INK = (33, 37, 41)
MUTED = (120, 126, 135)
BLUE = (52, 120, 246)
GREEN = (40, 167, 69)
RED = (220, 53, 69)
AMBER = (240, 160, 20)
LINE = (214, 218, 224)


def arrow(d, cx, cy, size, up, color, width=None):
    """Draw a solid up/down arrow centred on (cx, cy)."""
    w = width or max(2, size // 4)
    h = size // 2
    head = size // 2
    s = -1 if up else 1
    tip = cy + s * h
    base = tip - s * head
    d.rectangle([cx - w // 2, min(cy - s * h, base), cx + w // 2, max(cy - s * h, base)], fill=color)
    d.polygon([(cx, tip), (cx - head * 0.75, base), (cx + head * 0.75, base)], fill=color)


def cross(d, cx, cy, r, color, w=3):
    d.line([cx - r, cy - r, cx + r, cy + r], fill=color, width=w)
    d.line([cx - r, cy + r, cx + r, cy - r], fill=color, width=w)


def save(frames, name, holds=None):
    durations = [int(DT * 1000)] * len(frames)
    for i, ms in (holds or {}).items():
        durations[i] = ms
    pal = [f.convert("P", palette=Image.ADAPTIVE, colors=64) for f in frames]
    path = os.path.join(HERE, name)
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=True)
    print("wrote", path, len(frames), "frames,", os.path.getsize(path) // 1024, "KB")


# --------------------------------------------------------------------------
# 1. before-after.gif: the same wheel input, with and without WheelGuard
# --------------------------------------------------------------------------

STEP = 44           # pixels the page moves per wheel click
VIEW_W, VIEW_H = 330, 300


def build_document(height):
    rnd = random.Random(7)
    doc = Image.new("RGB", (VIEW_W, height), (255, 255, 255))
    d = ImageDraw.Draw(doc)
    f = font(15, bold=True)
    y, n = 18, 1
    while y < height - 40:
        d.text((18, y), f"Section {n}", font=f, fill=INK)
        y += 30
        if n % 3 == 0:
            d.rounded_rectangle([18, y, VIEW_W - 40, y + 60], 6, fill=(225, 233, 250))
            y += 74
        for _ in range(rnd.randint(3, 5)):
            d.rounded_rectangle([18, y, 18 + rnd.randint(170, VIEW_W - 60), y + 8], 4, fill=LINE)
            y += 18
        y += 16
        n += 1
    return doc


def before_after():
    # The user scrolls DOWN in three bursts. 'D' = real click down,
    # 'g' = ghost click up sent by the worn wheel.
    bursts = [(0.6, "DDDgDDDD"), (3.0, "DDgDDDgD"), (5.4, "DDDDgDDD")]
    events = []
    for start, seq in bursts:
        for i, c in enumerate(seq):
            events.append((start + i * 0.17, c))
    total = 8.6

    def target(i_upto, guarded):
        pos = 0
        for t, c in events[:i_upto]:
            if c == "D":
                pos += STEP
            elif not guarded:
                pos -= STEP
        return max(pos, 0)

    doc_h = sum(STEP for _, c in events if c == "D") + VIEW_H + 200
    doc = build_document(doc_h)

    W, H = 760, 470
    pad = 30
    panels = [(pad, False), (W - pad - VIEW_W - 10, True)]
    shown = [0.0, 0.0]
    flash = [0, 0]
    f_title = font(17, bold=True)
    f_small = font(13)
    f_count = font(14, bold=True)
    frames = []
    nframes = int(total * FPS)
    for fi in range(nframes):
        t = fi * DT
        n_done = sum(1 for et, _ in events if et <= t)
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        for pi, (x0, guarded) in enumerate(panels):
            tgt = target(n_done, guarded)
            prev = shown[pi]
            shown[pi] += (tgt - shown[pi]) * 0.45
            if not guarded and shown[pi] < prev - 3:
                flash[pi] = 6
            # Title badge
            label = "With WheelGuard" if guarded else "Without WheelGuard"
            col = GREEN if guarded else RED
            d.rounded_rectangle([x0, 14, x0 + VIEW_W + 10, 44], 8, fill=col)
            tw = d.textlength(label, font=f_title)
            d.text((x0 + (VIEW_W + 10 - tw) / 2, 19), label, font=f_title, fill="white")
            # Window
            wy = 56
            border = RED if flash[pi] > 0 else (190, 195, 202)
            d.rounded_rectangle([x0 - 2, wy - 2, x0 + VIEW_W + 12, wy + VIEW_H + 26], 8,
                                fill=border)
            d.rounded_rectangle([x0, wy, x0 + VIEW_W + 10, wy + VIEW_H + 24], 7, fill=(236, 238, 242))
            for k, c in enumerate([(255, 95, 87), (255, 189, 46), (40, 200, 64)]):
                d.ellipse([x0 + 10 + k * 16, wy + 7, x0 + 20 + k * 16, wy + 17], fill=c)
            off = int(round(shown[pi]))
            img.paste(doc.crop((0, off, VIEW_W, off + VIEW_H)), (x0, wy + 24))
            # Scrollbar
            sb_x = x0 + VIEW_W - 8
            track = VIEW_H - 8
            thumb = max(30, int(track * VIEW_H / doc_h))
            ty = wy + 28 + int((track - thumb) * off / (doc_h - VIEW_H))
            d.rounded_rectangle([sb_x, ty, sb_x + 6, ty + thumb], 3, fill=(170, 175, 182))
            if flash[pi] > 0:
                d.rounded_rectangle([x0 + 90, wy + 130, x0 + 240, wy + 170], 8, fill=RED)
                d.text((x0 + 104, wy + 139), "jumped back!", font=f_count, fill="white")
                flash[pi] -= 1
            # Wheel input ticker
            ty0 = wy + VIEW_H + 40
            d.text((x0, ty0), "Wheel clicks reaching the app:", font=f_small, fill=MUTED)
            recent = [(et, c) for et, c in events if et <= t][-14:]
            for k, (et, c) in enumerate(recent):
                cx = x0 + 14 + k * 23
                cy = ty0 + 36
                if c == "D":
                    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(225, 233, 250))
                    arrow(d, cx, cy, 14, False, BLUE)
                elif not guarded:
                    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(250, 220, 224))
                    arrow(d, cx, cy, 14, True, RED)
                else:
                    later = [e for e in events if e[0] > et]
                    held = not later or later[0][0] > t
                    if held:
                        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(253, 236, 200))
                        arrow(d, cx, cy, 14, True, AMBER)
                    else:
                        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(235, 236, 239))
                        arrow(d, cx, cy, 14, True, (190, 194, 200))
                        cross(d, cx, cy, 8, RED)
            ghosts = sum(1 for et, c in events if et <= t and c == "g")
            msg = (f"Ghost clicks blocked: {ghosts}" if guarded
                   else f"Wrong-way jumps: {ghosts}")
            d.text((x0, ty0 + 56), msg, font=f_count, fill=GREEN if guarded else RED)
        frames.append(img)
    save(frames, "before-after.gif", {len(frames) - 1: 2500})


# --------------------------------------------------------------------------
# 2. how-it-works.gif: the reverse-window rule on a timeline
# --------------------------------------------------------------------------

def how_it_works():
    WINDOW = 1.0
    SPAN = 2.6
    scenarios = [
        ("1. A ghost click",
         [(0.3, "D"), (0.6, "D"), (0.9, "D"), (1.15, "U"), (1.4, "D"), (1.7, "D")],
         "The next click went the original way, so the up click was a ghost: dropped."),
        ("2. A real change of direction",
         [(0.3, "D"), (0.6, "D"), (1.0, "U"), (1.3, "U"), (1.6, "U"), (1.9, "U")],
         "The next click went the new way too: a real reversal. Both go through."),
        ("3. After a pause",
         [(0.3, "D"), (0.6, "D"), (2.0, "U"), (2.3, "U")],
         "The pause outlasted the reverse window, so the up click goes through at once."),
    ]
    W, H = 780, 330
    x0, x1 = 70, 740
    ax_y = 165
    f_head = font(20, bold=True)
    f_txt = font(14)
    f_small = font(12)

    def X(t):
        return x0 + (x1 - x0) * t / SPAN

    def classify(evts, t):
        """Return per-event state at time t and the list delivered so far."""
        state, out = [], []
        last_dir, last_t, pending = None, None, None
        for i, (et, c) in enumerate(evts):
            if et > t:
                break
            if pending is not None:
                pj = pending
                pending = None
                if c == evts[pj][1]:
                    state[pj] = "pass"
                    out.append((evts[pj][0], evts[pj][1]))
                    state.append("pass")
                    out.append((et, c))
                    last_dir, last_t = c, et
                else:
                    state[pj] = "drop"
                    state.append("pass")
                    out.append((et, c))
                    last_t = et
                continue
            if last_dir is None or c == last_dir or et - last_t > WINDOW:
                state.append("pass")
                out.append((et, c))
                last_dir, last_t = c, et
            else:
                state.append("held")
                pending = i
        return state, out, last_t

    frames, holds = [], {}
    for title, evts, caption in scenarios:
        n_play = int((SPAN + 0.2) * FPS)
        for fi in range(n_play + 1):
            t = min(fi * DT, SPAN)
            img = Image.new("RGB", (W, H), BG)
            d = ImageDraw.Draw(img)
            d.text((x0, 18), title, font=f_head, fill=INK)
            d.text((x0, 50), "Mouse wheel", font=f_small, fill=MUTED)
            d.text((x0, 222), "Sent to the app", font=f_small, fill=MUTED)
            state, out, last_t = classify(evts, t)
            if last_t is not None and last_t + WINDOW > t:
                a, b = X(last_t), X(min(last_t + WINDOW, SPAN))
                d.rectangle([a, ax_y - 62, b, ax_y + 22], fill=(232, 238, 252))
                d.text((a + 6, ax_y - 60), "reverse window", font=f_small, fill=BLUE)
            d.line([x0, ax_y, x1, ax_y], fill=LINE, width=2)
            d.line([x0, 268, x1, 268], fill=LINE, width=2)
            for k, ((et, c), s) in enumerate(zip(evts, state)):
                cx, cy = X(et), ax_y - 30
                up = c == "U"
                if s == "pass":
                    fill, col = (225, 233, 250), BLUE
                elif s == "held":
                    fill, col = (253, 236, 200), AMBER
                else:
                    fill, col = (250, 220, 224), RED
                d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=fill)
                arrow(d, cx, cy, 20, up, col)
                if s == "held":
                    d.text((cx - 16, cy + 20), "held", font=f_small, fill=AMBER)
                if s == "drop":
                    cross(d, cx, cy, 13, RED, 4)
                    d.text((cx - 18, cy + 20), "ghost", font=f_small, fill=RED)
            for et, c in out:
                cx, cy = X(et), 248
                d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(220, 243, 226))
                arrow(d, cx, cy, 16, c == "U", GREEN)
            d.line([X(t), 72, X(t), 282], fill=(90, 96, 105), width=2)
            if fi == n_play:
                d.text((x0, 296), caption, font=f_txt, fill=INK)
            frames.append(img)
        holds[len(frames) - 1] = 3200
    save(frames, "how-it-works.gif", holds)


# --------------------------------------------------------------------------
# 3. social-card.png: 1200x630 preview image for link shares and search
# --------------------------------------------------------------------------

def social_card():
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 14], fill=GREEN)
    d.text((80, 90), "WheelGuard", font=font(84, bold=True), fill=INK)
    d.text((80, 200), "Stop your mouse scroll wheel", font=font(44), fill=INK)
    d.text((80, 256), "from jumping the wrong way.", font=font(44), fill=INK)
    d.text((80, 350), "Free Windows 10/11 tray app that blocks ghost", font=font(28), fill=MUTED)
    d.text((80, 390), "scroll clicks from worn or flaky mice.", font=font(28), fill=MUTED)
    seq = "DDDgDDgDD"
    for k, c in enumerate(seq):
        cx, cy = 110 + k * 58, 500
        if c == "D":
            d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=(225, 233, 250))
            arrow(d, cx, cy, 30, False, BLUE)
        else:
            d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=(235, 236, 239))
            arrow(d, cx, cy, 30, True, (190, 194, 200))
            cross(d, cx, cy, 18, RED, 5)
    # Mouse outline
    mx, my = 930, 150
    d.rounded_rectangle([mx, my, mx + 190, my + 330], 95, outline=INK, width=8, fill="white")
    d.line([mx + 95, my, mx + 95, my + 130], fill=INK, width=6)
    d.rounded_rectangle([mx + 80, my + 45, mx + 110, my + 105], 15, fill=GREEN)
    path = os.path.join(HERE, "social-card.png")
    img.save(path, optimize=True)
    print("wrote", path)


if __name__ == "__main__":
    before_after()
    how_it_works()
    social_card()
