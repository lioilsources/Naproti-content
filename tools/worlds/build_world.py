"""Build delivery/<world> for worlds 2-10 (specs/art-delivery.md v3), same slots as farma plus the game props.
usage: build_world.py <world> <raw_dir> <pool_dir> <dice_dir> <content_root>
raw_dir: batch_run + music_run outputs of gen_world.py jobs; pool_dir: tools/dice/pool.py renders and dice_dir:
tools/dice/d6.py renders (<dice_dir>/d6/...), both shared by all worlds and copied into each one."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "farma"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_delivery import LIC, QWEN, largest  # noqa: E402
from world_picks import PICKS  # noqa: E402
from worlds import WORLDS  # noqa: E402

LIC = {**LIC, "blender": {"commercial": True, "url": "https://www.blender.org/about/license/",
                          "note": "GPL tool; rendered output belongs to the user, drawn by tools/dice in this repo"}}
PROPS = {"ball": "mic", "puck": "puk", "bat": "palka", "marble": "kulicka", "stone": "kamen", "can": "plechovka",
         "fish_s": "ryba_s", "fish_m": "ryba_m", "fish_l": "ryba_l", "pin": "pin", "dart": "dart", "coin": "coin",
         "button": "button", "food": "food", "match": "match", "domino": "domino", "pool_cue": "pool_cue"}
SFX = ["capture", "flip", "goal", "place", "roll", "seesaw", "win"]


def fit(im, box, size, anchor="center"):
    s = min(box / im.width, box / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    y = (size - im.height) // 2 if anchor == "center" else size - 20 - im.height
    out.paste(im, ((size - im.width) // 2, y), im)
    return out


def keep_largest(rgba, cutoff=16):
    """Clear alpha islands outside the largest area without cropping (art qa counts 4-connected, alpha >= 16)."""
    a = np.array(rgba.getchannel("A"))
    lab, n = ndimage.label(a >= cutoff)
    if n > 1:
        keep = 1 + int(np.argmax(ndimage.sum(np.ones_like(a), lab, range(1, n + 1))))
        a = np.where((lab == keep) | (a < cutoff) & (ndimage.binary_dilation(lab == keep, iterations=2)), a, 0)
        rgba = rgba.copy()
        rgba.putalpha(Image.fromarray(a.astype(np.uint8)))
    return rgba


def figure(raw, cid, seed):
    im = largest(Image.open(raw / f"{cid}_v1_s{seed}.rgba.png").convert("RGBA"))
    s = min(900 / im.height, 900 / im.width)  # same height for all, feet at bottom centre (as farma)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    out = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    out.paste(im, ((1024 - im.width) // 2, 1004 - im.height), im)
    # downscaling can cut thin links (whiskers, tails) into islands that fail art qa (island_max_px): drop them
    return keep_largest(out)


def portrait(raw, cid, seed, color):
    im = largest(Image.open(raw / f"{cid}_flat_s{seed}.rgba.png").convert("RGBA"))
    s = min(700 / im.width, 960 / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    out = Image.new("RGB", (800, 1100), color)
    out.paste(im, ((800 - im.width) // 2, (1100 - im.height) // 2 + 20), im)
    return out


def tex(raw, name, seed, size=512):
    return Image.open(raw / f"tex_{name}_s{seed}.png").convert("RGB").resize((size, size), Image.LANCZOS)


def board(raw, cfg, seeds):
    light, dark, table = (tex(raw, k, seeds.get(k, 1)) for k in ("light", "dark", "table"))
    line = light.copy()
    d = ImageDraw.Draw(line)
    lc = cfg["line"]
    d.rectangle((0, 236, 511, 276), fill=lc)
    for x in range(0, 512, 32):
        d.line((x, 240, x + 16, 272), fill=tuple(int(c * 0.7) for c in lc), width=4)
    pit = light.copy()  # hole ~48 % of the tile width, centred
    d = ImageDraw.Draw(pit)
    d.ellipse((133, 133, 379, 379), fill=(35, 22, 14))
    d.ellipse((149, 157, 375, 375), fill=(70, 45, 30))
    pit = pit.filter(ImageFilter.SMOOTH)
    edge = Image.blend(dark, Image.new("RGB", (512, 512), cfg["edge_tint"]), 0.45)
    return {"light": light, "dark": dark, "line": line, "pit": pit, "table": table, "edge": edge}


def music(src, dst, length=60.0, fade=2.0):
    """Trim to length + fade, crossfade the tail into the head so it loops, mono Opus, loudness-normalised."""
    with tempfile.TemporaryDirectory() as t:
        a, b = f"{t}/a.wav", f"{t}/b.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-t", str(length + fade), "-ac", "1",
                        "-ar", "48000", a], check=True)
        # loop: the faded-out tail is mixed over the faded-in head, then the rest of the body follows
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-filter_complex",
                        f"[0]atrim=0:{fade},asetpts=N/SR/TB,afade=t=in:d={fade}[h];"
                        f"[0]atrim={length}:{length + fade},asetpts=N/SR/TB,afade=t=out:d={fade}[t];"
                        f"[h][t]amix=inputs=2:normalize=0[x];[0]atrim={fade}:{length},asetpts=N/SR/TB[r];"
                        f"[x][r]concat=n=2:v=0:a=1,loudnorm=I=-20:TP=-2[o]", "-map", "[o]", b], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", b, "-c:a", "libopus", "-b:a", "64k", str(dst)],
                       check=True)


def shared(d, pool, dice, files):
    """Blender renders every world carries: pool balls in props/, dice/d6/ (also used for farma)."""
    (d / "props").mkdir(parents=True, exist_ok=True)
    for n in range(16):
        name = "pool_cue_ball" if n == 0 else f"pool_{n}"
        shutil.copy(pool / f"{name}.png", d / f"props/{name}.png")
        files[f"props/{name}.png"] = {"model": "none", "workflow": "tools/dice/pool.py (Blender)", "seed": 0,
                                      "license": "blender"}
    if (d / "dice/d6").exists():
        shutil.rmtree(d / "dice/d6")
    shutil.copytree(dice / "d6", d / "dice/d6")
    files["dice/d6/"] = {"model": "none", "workflow": "tools/dice/d6.py (Blender)", "seed": 0, "license": "blender",
                         "fps": 16}


def main(w, raw, pool, dice, root):
    cfg, pk = WORLDS[w], PICKS[w]
    cast = yaml.safe_load((root / f"content/worlds/{w}/cast.yaml").read_text())
    colors = {t: v["color"] for t, v in cast["teams"].items()}
    neutral = cast.get("neutral_color", "#C9BFAE")
    d = root / "delivery" / w
    files = {}
    for c in cast["cast"]:
        cid = c["id"]
        for kind, im, wf, seed in (
                ("figures", figure(raw, cid, pk["fig"][cid]), "world-figure-v1 (cutout birefnet)", pk["fig"][cid]),
                ("portraits", portrait(raw, cid, pk["flat"][cid], colors.get(c.get("team") or "", neutral)),
                 "world-flat-v1 (cutout birefnet)", pk["flat"][cid])):
            p = d / f"{kind}/{cid}/still.png"
            p.parent.mkdir(parents=True, exist_ok=True)
            im.save(p)
            files[f"{kind}/{cid}/still.png"] = {"model": QWEN, "workflow": wf, "seed": seed, "license": "qwen-image"}
    (d / "props").mkdir(parents=True, exist_ok=True)
    for name, src in PROPS.items():
        seed = pk.get("props", {}).get(name, 1)
        im = largest(Image.open(raw / f"prop_{src}_s{seed}.rgba.png").convert("RGBA"))
        if name in pk.get("rot", {}):
            im = largest(im.rotate(pk["rot"][name], resample=Image.BICUBIC, expand=True))
        fit(im, 460, 512).save(
            d / f"props/{name}.png")
        files[f"props/{name}.png"] = {"model": QWEN, "workflow": "world-prop-v2 (cutout birefnet)", "seed": seed,
                                      "license": "qwen-image"}
    shared(d, pool, dice, files)
    (d / "puzzle").mkdir(parents=True, exist_ok=True)
    ps = pk.get("puzzle", 1)
    Image.open(raw / f"puzzle_s{ps}.png").convert("RGB").resize((1024, 1024), Image.LANCZOS).save(
        d / "puzzle/picture.png")
    files["puzzle/picture.png"] = {"model": QWEN, "workflow": "world-puzzle-v1", "seed": ps, "license": "qwen-image"}
    (d / "board").mkdir(parents=True, exist_ok=True)
    for name, im in board(raw, cfg, pk.get("tex", {})).items():
        im.save(d / f"board/{name}.png")
        files[f"board/{name}.png"] = {"model": QWEN, "workflow": "world-texture-v1 + tools/worlds/build_world.py",
                                      "seed": pk.get("tex", {}).get(name, 1), "license": "qwen-image"}
    (d / "audio").mkdir(parents=True, exist_ok=True)
    ms = pk.get("music", 1)
    music(raw / f"music/music_{w}_s{ms}.flac", d / "audio/music.ogg")
    files["audio/music.ogg"] = {"model": "ace-step-v1-3.5b", "workflow": "tools/audio/music_run.py + loop crossfade",
                                "seed": ms, "license": "ace-step"}
    for s in SFX:  # code-drawn effects are shared by all worlds (tools/audio/sfx.py)
        shutil.copy(root / f"delivery/farma/audio/{s}.ogg", d / f"audio/{s}.ogg")
        files[f"audio/{s}.ogg"] = {"model": "none", "workflow": "tools/audio/sfx.py", "seed": 7, "license": "code"}
    (d / "SOURCES.yaml").write_text(yaml.safe_dump({"licenses": LIC, "files": files}, allow_unicode=True,
                                                   sort_keys=False))
    print(d, len(files), "files")


if __name__ == "__main__":
    main(sys.argv[1], *(Path(a) for a in sys.argv[2:6]))
