"""Compose a strictly top-down board from material textures (light/dark squares + table), textile stitch look.
usage: board.py <tex_dir> <out.png> <variant> [light_seed dark_seed table_seed]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1920
N = 6          # visible squares per side (board corner)
SQ = 250
BORDER = 70


def tex(src, name, size):
    p = next(src.glob(f"{name}.*"))  # .png or .webp
    im = Image.open(p).convert("RGB")
    return im.resize((size, size), Image.LANCZOS)


def board(src, v, ls="1", ds="1", ts="2"):
    table = tex(src, f"tex_table_s{ts}", W)
    light = tex(src, f"tex_{v}_light_s{ls}", 1024)
    dark = tex(src, f"tex_{v}_dark_s{ds}", 1024)
    bw = N * SQ + 2 * BORDER
    b = Image.new("RGB", (bw, bw))
    # border from the dark material
    b.paste(dark.resize((bw, bw)), (0, 0))
    for r in range(N):
        for c in range(N):
            t = light if (r + c) % 2 == 0 else dark
            ox, oy = (c * 137) % (1024 - SQ), (r * 211) % (1024 - SQ)  # vary crops so squares differ
            b.paste(t.crop((ox, oy, ox + SQ, oy + SQ)), (BORDER + c * SQ, BORDER + r * SQ))
    d = ImageDraw.Draw(b, "RGBA")
    # seams: soft dark line + dashed cream stitches along every square edge
    for i in range(N + 1):
        p = BORDER + i * SQ
        d.line((p, BORDER, p, bw - BORDER), fill=(40, 25, 15, 90), width=6)
        d.line((BORDER, p, bw - BORDER, p), fill=(40, 25, 15, 90), width=6)
        for s in range(BORDER, bw - BORDER, 28):
            d.line((p + 9, s, p + 9, s + 14), fill=(242, 237, 228, 200), width=4)
            d.line((s, p + 9, s + 14, p + 9), fill=(242, 237, 228, 200), width=4)
    # groove line (golden yarn) across row 3 and a round pit
    gy = BORDER + 3 * SQ
    d.line((BORDER, gy, bw - BORDER, gy), fill=(214, 170, 70, 255), width=14)
    for s in range(BORDER, bw - BORDER, 40):
        d.line((s, gy - 7, s + 20, gy + 7), fill=(150, 110, 40, 200), width=4)
    cx, cy, rr = BORDER + 4 * SQ, BORDER + 1 * SQ + SQ // 2, 70
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(35, 22, 14, 255))
    d.ellipse((cx - rr + 10, cy - rr + 14, cx + rr - 6, cy + rr - 2), fill=(70, 45, 30, 255))
    # place on table: board corner, off-canvas at bottom-left so it reads as part of a larger board
    out = table.copy()
    x, y = 260, 260
    sh = Image.new("RGBA", (bw + 120, bw + 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((60, 60, bw + 60, bw + 60), 40, fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    out.paste(sh, (x - 40, y - 30), sh)
    m = Image.new("L", (bw, bw), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, bw - 1, bw - 1), 40, fill=255)
    out.paste(b, (x, y), m)
    return out


if __name__ == "__main__":
    src, out, v = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    board(src, v, *sys.argv[4:7]).save(out)
    print(out)
