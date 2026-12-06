"""Review sheets for one world: cast (4 figure seeds + 3 flat seeds per character), props, pool balls, textures, puzzle.
usage: sheet.py <world> <raw_dir> <out_dir>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from worlds import WORLDS  # noqa: E402

BG = (200, 200, 200)


def cell(p, w, h):
    if not p.exists():
        return Image.new("RGB", (w, h), (255, 0, 255))
    im = Image.open(p).convert("RGBA")
    im.thumbnail((w, h))
    out = Image.new("RGBA", (w, h), BG + (255,))
    out.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2))
    return out.convert("RGB")


def grid(rows, w, h, label=110):
    sheet = Image.new("RGB", (label + w * max(len(r[1]) for r in rows), h * len(rows)), BG)
    d = ImageDraw.Draw(sheet)
    for y, (name, paths) in enumerate(rows):
        d.text((4, y * h + h // 2 - 6), name, fill=(0, 0, 0))
        for x, p in enumerate(paths):
            sheet.paste(cell(p, w, h), (label + x * w, y * h))
            d.text((label + x * w + 3, y * h + 2), p.stem.rsplit("_", 1)[-1].replace(".rgba", ""), fill=(0, 0, 0))
    return sheet


def main(w, raw, out):
    cast = WORLDS[w]["cast"]
    rows = [(f"{c[0]}\n{c[2]}", [raw / f"{c[0]}_v1_s{s}.rgba.png" for s in (1, 2, 3, 4)] +
             [raw / f"{c[0]}_flat_s{s}.png" for s in (1, 2, 3)]) for c in cast]
    grid(rows[:7], 200, 220).save(out / f"{w}_cast_a.jpg", quality=85)
    grid(rows[7:], 200, 220).save(out / f"{w}_cast_b.jpg", quality=85)
    props = ["mic", "puk", "palka", "kulicka", "kamen", "plechovka", "ryba_s", "ryba_m", "ryba_l",
             "pin", "dart", "coin", "button", "match", "domino", "pool_cue", "food"]
    rows = [(f"s{s}", [raw / f"prop_{k}_s{s}.rgba.png" for k in props]) for s in (1, 2)]
    rows += [(f"pool s{s}", [raw / f"prop_pool_{n}_s{s}.rgba.png" for n in range(16)]) for s in (1, 2)]
    rows += [("tex/puzzle", [raw / f"tex_{k}_s{s}.png" for k in ("light", "dark", "table") for s in (1, 2)] +
              [raw / f"puzzle_s{s}.png" for s in (1, 2)])]
    grid(rows, 130, 130, 70).save(out / f"{w}_props.jpg", quality=85)


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
