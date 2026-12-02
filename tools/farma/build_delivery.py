"""Build delivery/farma (L1) from raw outputs: figures, portraits, board, props, SOURCES.yaml.
usage: build_delivery.py <raw_dir> <tex_dir> <content_root>
raw_dir holds batch_run outputs (<id>_s<seed>.png / .rgba.png); tex_dir the k4 textures."""
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

from picks import FIG, FLAT

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "s1"))

QWEN = "qwen-image"
LIC = {"qwen-image": {"commercial": True, "url": "https://huggingface.co/Qwen/Qwen-Image",
                      "note": "Apache-2.0, outputs may ship in a paid app"},
       "birefnet": {"commercial": True, "url": "https://github.com/ZhengPeng7/BiRefNet", "note": "MIT"},
       "ace-step": {"commercial": True, "url": "https://huggingface.co/ACE-Step/ACE-Step-v1-3.5B",
                    "note": "Apache-2.0"},
       "code": {"commercial": True, "url": "https://github.com/lioilsources/Naproti-content",
                "note": "drawn by tools/ in this repo"}}
PROPS = {"ball": "mic", "puck": "puk", "bat": "palka", "marble": "kulicka", "stone": "kamen", "can": "plechovka",
         "fish_s": "ryba_s", "fish_m": "ryba_m", "fish_l": "ryba_l"}
MUSIC_SEED = 3
PROP_SEED = {**{k: 1 for k in PROPS}, "puck": 4, "stone": 3, "marble": 3, "bat": 3, "can": 3}


def largest(rgba, cutoff=16):
    """Keep only the largest alpha component; crop to it."""
    a = np.array(rgba.getchannel("A"))
    lab, n = ndimage.label(a >= cutoff)
    if n > 1:
        keep = 1 + int(np.argmax(ndimage.sum(np.ones_like(a), lab, range(1, n + 1))))
        a = np.where(lab == keep, a, 0).astype(np.uint8)
    a = np.where(a >= cutoff, a, 0).astype(np.uint8)
    im = rgba.copy()
    im.putalpha(Image.fromarray(a))
    return im.crop(im.getchannel("A").getbbox())


def figure(raw, cid, seed):
    im = largest(Image.open(raw / f"{cid}_{seed}.rgba.png").convert("RGBA"))
    s = min(900 / im.height, 900 / im.width)  # same height for all, never wider than 900
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    out = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    out.paste(im, ((1024 - im.width) // 2, 1004 - im.height), im)  # feet at bottom centre, 20 px margin
    return out


def portrait(raw, cid, seed, color):
    im = largest(Image.open(raw / f"{cid}_flat_s{seed}.rgba.png").convert("RGBA"))
    s = min(700 / im.width, 960 / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    out = Image.new("RGB", (800, 1100), color)
    out.paste(im, ((800 - im.width) // 2, (1100 - im.height) // 2 + 20), im)
    return out


def prop(raw, name, seed):
    im = largest(Image.open(raw / f"prop_{name}_s{seed}.rgba.png").convert("RGBA"))
    s = 460 / max(im.size)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    out = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    out.paste(im, ((512 - im.width) // 2, (512 - im.height) // 2), im)
    return out


def tex(tdir, name, size=512):
    p = next(tdir.glob(f"{name}.*"))
    return Image.open(p).convert("RGB").resize((size, size), Image.LANCZOS)


def board(tdir):
    light, dark, table = tex(tdir, "tex_k4_light_s1"), tex(tdir, "tex_k4_dark_s1"), tex(tdir, "tex_table_s2")
    line = light.copy()
    d = ImageDraw.Draw(line)
    d.rectangle((0, 236, 511, 276), fill=(214, 170, 70))
    for x in range(0, 512, 32):
        d.line((x, 240, x + 16, 272), fill=(150, 110, 40), width=4)
    pit = light.copy()
    d = ImageDraw.Draw(pit)
    d.ellipse((136, 136, 376, 376), fill=(35, 22, 14))
    d.ellipse((152, 160, 372, 372), fill=(70, 45, 30))
    pit = pit.filter(ImageFilter.SMOOTH)
    edge = Image.blend(dark, Image.new("RGB", (512, 512), (60, 35, 20)), 0.45)
    return {"light": light, "dark": dark, "line": line, "pit": pit, "table": table, "edge": edge}


def main(raw, tdir, root):
    cast = yaml.safe_load((root / "content/worlds/farma/cast.yaml").read_text())
    colors = {t: v["color"] for t, v in cast["teams"].items()}
    neutral = cast.get("neutral_color", "#C9BFAE")
    d = root / "delivery/farma"
    files = {}
    for c in cast["cast"]:
        cid = c["id"]
        p = d / f"figures/{cid}/still.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        figure(raw, cid, FIG[cid]).save(p)
        files[f"figures/{cid}/still.png"] = {"model": QWEN, "workflow": "farma-figure-v1 (cutout birefnet)",
                                              "seed": int(FIG[cid].split("_s")[1]), "license": "qwen-image"}
        p = d / f"portraits/{cid}/still.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        portrait(raw, cid, FLAT[cid], colors.get(c.get("team") or "", neutral)).save(p)
        files[f"portraits/{cid}/still.png"] = {"model": QWEN, "workflow": "farma-flat-v1 (cutout birefnet)",
                                                "seed": FLAT[cid], "license": "qwen-image"}
    (d / "props").mkdir(parents=True, exist_ok=True)
    for name, src in PROPS.items():
        prop(raw, src, PROP_SEED[name]).save(d / f"props/{name}.png")
        files[f"props/{name}.png"] = {"model": QWEN, "workflow": "farma-prop-v1 (cutout birefnet)",
                                      "seed": PROP_SEED[name], "license": "qwen-image"}
    (d / "board").mkdir(parents=True, exist_ok=True)
    for name, im in board(tdir).items():
        im.save(d / f"board/{name}.png")
        files[f"board/{name}.png"] = {"model": QWEN, "workflow": "farma-texture-v1 + tools/farma/build_delivery.py",
                                      "seed": 1, "license": "qwen-image"}
    for a in sorted((d / "audio").glob("*.ogg")) if (d / "audio").exists() else []:
        files[f"audio/{a.name}"] = ({"model": "ace-step-v1-3.5b", "workflow": "tools/audio/music_run.py + loop crossfade",
                                     "seed": MUSIC_SEED, "license": "ace-step"} if a.stem == "music" else
                                    {"model": "none", "workflow": "tools/audio/sfx.py", "seed": 7, "license": "code"})
    (d / "SOURCES.yaml").write_text(yaml.safe_dump({"licenses": LIC, "files": files}, allow_unicode=True,
                                                   sort_keys=False))
    print(d, len(files), "files")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
