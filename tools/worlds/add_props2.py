"""Add the game props (pin, dart, coin, button, food, match, domino, pool_cue) to an existing delivery, e.g. farma.
usage: add_props2.py <world> <raw_dir> <content_root>   (seeds and rotations from world_picks.PICKS[world])"""
import sys
from pathlib import Path

import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_world import QWEN, fit, largest  # noqa: E402
from world_picks import PICKS  # noqa: E402

NAMES = ["pin", "dart", "coin", "button", "food", "match", "domino", "pool_cue"]

if __name__ == "__main__":
    w, raw, root = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    pk, d = PICKS[w], root / "delivery" / w
    src = yaml.safe_load((d / "SOURCES.yaml").read_text())
    for name in NAMES:
        seed = pk.get("props", {}).get(name, 1)
        im = largest(Image.open(raw / f"prop_{name}_s{seed}.rgba.png").convert("RGBA"))
        if name in pk.get("rot", {}):
            im = largest(im.rotate(pk["rot"][name], resample=Image.BICUBIC, expand=True))
        fit(im, 460, 512).save(d / f"props/{name}.png")
        src["files"][f"props/{name}.png"] = {"model": QWEN, "workflow": "world-prop-v2 (cutout birefnet)",
                                             "seed": seed, "license": "qwen-image"}
    (d / "SOURCES.yaml").write_text(yaml.safe_dump(src, allow_unicode=True, sort_keys=False))
    print(d, len(src["files"]), "files")
