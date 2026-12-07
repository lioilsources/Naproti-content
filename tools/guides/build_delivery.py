"""Build delivery/guides stills for the guides: figure still + flat portrait each, merged into SOURCES.yaml.
usage: build_delivery.py <raw_dir> <content_root> [<guide> …]
raw_dir holds batch_run outputs (<guide>_<pick>.rgba.png); default: all guides in PICKS."""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "farma"))
from build_delivery import LIC, QWEN, figure, portrait  # noqa: E402

PICKS = {  # guide: (figure pick, flat seed); front view (v1) for all, clips start from the figure still
    "sova": ("v1_s3", 7),  # round dark glasses; flat waving, no headwear
    "lisak": ("v1_s1", 3),
    "zajic": ("v1_s3", 1),  # s1 had a stray object at the feet
    "bobr": ("v1_s1", 2),
    "veverka": ("v1_s2", 1),
}
COLOR = "#C9BFAE"  # neutral backdrop, same as farma neutral


def main(raw, root, guides):
    d = root / "delivery/guides"
    src = d / "SOURCES.yaml"
    data = yaml.safe_load(src.read_text()) if src.exists() else {"licenses": {}, "files": {}}
    for g in guides:
        fig, flat = PICKS[g]
        p = d / f"figures/{g}/still.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        figure(raw, g, fig).save(p)
        data["files"][f"figures/{g}/still.png"] = {"model": QWEN, "workflow": "guide-figure-v1 (cutout birefnet)",
                                                   "seed": int(fig.split("_s")[1]), "license": "qwen-image"}
        p = d / f"portraits/{g}/still.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        portrait(raw, g, flat, COLOR).save(p)
        data["files"][f"portraits/{g}/still.png"] = {"model": QWEN, "workflow": "guide-flat-v1 (cutout birefnet)",
                                                     "seed": flat, "license": "qwen-image"}
    for k in ("qwen-image", "birefnet"):
        data["licenses"].setdefault(k, LIC[k])
    src.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False))
    print(d, len(data["files"]), "files")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:] or list(PICKS))
