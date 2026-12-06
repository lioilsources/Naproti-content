"""Add the shared Blender renders (pool balls, d6) to an existing delivery, e.g. farma, merging SOURCES.yaml.
usage: add_shared.py <world> <pool_dir> <dice_dir> <content_root>"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_world import LIC, shared  # noqa: E402

if __name__ == "__main__":
    w, pool, dice, root = sys.argv[1], *(Path(a) for a in sys.argv[2:5])
    d = root / "delivery" / w
    src = yaml.safe_load((d / "SOURCES.yaml").read_text())
    shared(d, pool, dice, src["files"])
    src["licenses"].setdefault("blender", LIC["blender"])
    (d / "SOURCES.yaml").write_text(yaml.safe_dump(src, allow_unicode=True, sort_keys=False))
    print(d, len(src["files"]), "files")
