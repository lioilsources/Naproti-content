"""Compose S0 style-check sheets (1080x1920): board+table background, card with flat portrait, figure on the board.
usage: sheet.py <src_dir> <out_dir> v1:fs:ls:bs [v2:...]   (fs/ls/bs = seed for figure, flat, board)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
LABEL = {"v1": "v1 · plastelína", "v2": "v2 · lesklá hračka", "v3": "v3 · plyš a plsť", "v4": "v4 · malovaný film"}


def font(sz):
    for p in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"]:
        try:
            return ImageFont.truetype(p, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(src, v, fs, ls, bs):
    board = Image.open(src / f"{v}_board_s{bs}.png").convert("RGB")
    bg = board.resize((H, H), Image.LANCZOS).crop(((H - W) // 2, 0, (H - W) // 2 + W, H))
    im = bg.copy()
    # card: rounded white frame drawn by "code", flat portrait inside (8:11)
    cw, ch = 500, 688
    card = Image.new("RGBA", (cw + 28, ch + 28), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((0, 0, cw + 27, ch + 27), 28, fill=(255, 252, 245, 255))
    flat = Image.open(src / f"{v}_flat_s{ls}.png").convert("RGB").resize((cw, ch), Image.LANCZOS)
    m = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), 18, fill=255)
    card.paste(flat, (14, 14), m)
    card = card.rotate(-4, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sh.putalpha(card.getchannel("A").point(lambda a: a * 0.35))
    sh = Image.composite(Image.new("RGBA", card.size, (0, 0, 0, 90)), sh, sh.getchannel("A")).filter(ImageFilter.GaussianBlur(14))
    x, y = 60, 150
    im.paste(sh, (x + 10, y + 16), sh)
    im.paste(card, (x, y), card)
    # figure: cutout cropped to alpha bbox, feet at bottom centre-right
    fig = Image.open(src / f"{v}_figure_s{fs}.rgba.png").convert("RGBA")
    fig = fig.crop(fig.getchannel("A").getbbox())
    fh = 700
    fig = fig.resize((int(fig.width * fh / fig.height), fh), Image.LANCZOS)
    fx, fy = W - fig.width - 70, H - fh - 120
    shadow = Image.new("RGBA", (fig.width, 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((fig.width * 0.12, 10, fig.width * 0.88, 70), fill=(0, 0, 0, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    im.paste(shadow, (fx, fy + fh - 45), shadow)
    im.paste(fig, (fx, fy), fig)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 40, 40 + 620, 120), 22, fill=(255, 252, 245))
    d.text((70, 56), LABEL.get(v, v), font=font(44), fill=(60, 50, 40))
    return im


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for spec in sys.argv[3:]:
        v, fs, ls, bs = spec.split(":")
        sheet(src, v, fs, ls, bs).save(out / f"{v}.png")
        print(out / f"{v}.png")
