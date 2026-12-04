"""Build delivery/guides stills for the Sova guide: figure still + flat portrait, merged into SOURCES.yaml.
usage: build_delivery.py <raw_dir> <content_root>
raw_dir holds batch_run outputs (sova_<pick>.rgba.png)."""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "farma"))
from build_delivery import LIC, QWEN, figure, portrait  # noqa: E402

FIG = "v1_s3"  # front view, round dark glasses
FLAT = 7  # waving, no headwear
COLOR = "#C9BFAE"  # neutral backdrop, same as farma neutral


def main(raw, root):
    d = root / "delivery/guides"
    src = d / "SOURCES.yaml"
    data = yaml.safe_load(src.read_text()) if src.exists() else {"licenses": {}, "files": {}}
    p = d / "figures/sova/still.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    figure(raw, "sova", FIG).save(p)
    data["files"]["figures/sova/still.png"] = {"model": QWEN, "workflow": "guide-figure-v1 (cutout birefnet)",
                                               "seed": int(FIG.split("_s")[1]), "license": "qwen-image"}
    p = d / "portraits/sova/still.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    portrait(raw, "sova", FLAT, COLOR).save(p)
    data["files"]["portraits/sova/still.png"] = {"model": QWEN, "workflow": "guide-flat-v1 (cutout birefnet)",
                                                 "seed": FLAT, "license": "qwen-image"}
    for k in ("qwen-image", "birefnet"):
        data["licenses"].setdefault(k, LIC[k])
    src.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False))
    print(d, len(data["files"]), "files")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
