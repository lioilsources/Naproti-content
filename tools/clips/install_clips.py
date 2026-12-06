"""Install picked clip frames into a delivery (specs/art-delivery.md: figures/<id>/<clip>/0001.png …).
usage: install_clips.py <raw_dir> <delivery_world_dir> <id> <clip>=<seed> [<clip>=<seed> …]
<raw_dir>/<clip>_s<seed>/0001.png … come from clip_run.py (640 x 640 RGBA). Frames are scaled to the 1024 x 1024
canvas of still.png so the figure stays above the 512 px height minimum, small alpha islands are cleared, and
SOURCES.yaml gets one entry per clip directory with fps 16."""
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image
from scipy import ndimage

FPS, SIZE = 16, 1024


def keep_largest(rgba, cutoff=16):
    """Clear alpha islands outside the largest area (art qa counts 4-connected, alpha >= 16)."""
    a = np.array(rgba.getchannel("A"))
    lab, n = ndimage.label(a >= cutoff)
    if n > 1:
        keep = 1 + int(np.argmax(ndimage.sum(np.ones_like(a), lab, range(1, n + 1))))
        a = np.where((lab == keep) | (a < cutoff) & ndimage.binary_dilation(lab == keep, iterations=2), a, 0)
        rgba = rgba.copy()
        rgba.putalpha(Image.fromarray(a.astype(np.uint8)))
    return rgba


def main(raw, dst, cid, picks):
    src = yaml.safe_load((dst / "SOURCES.yaml").read_text())
    for pick in picks:
        clip, seed = pick.split("=")
        frames = sorted((raw / f"{clip}_s{seed}").glob("*.png"))
        out = dst / "figures" / cid / clip
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.png"):
            old.unlink()
        for i, f in enumerate(frames, 1):
            im = Image.open(f).convert("RGBA").resize((SIZE, SIZE), Image.LANCZOS)
            keep_largest(im).save(out / f"{i:04d}.png")
        src["files"][f"figures/{cid}/{clip}/"] = {"model": "wan2.2-i2v-14b", "workflow": "tools/clips/clip_run.py "
                                                  "(lightx2v 4-step, cutout birefnet)", "seed": int(seed),
                                                  "license": "wan2.2", "fps": FPS}
        print(clip, seed, len(frames), "frames")
    src["licenses"].setdefault("wan2.2", {"commercial": True, "url": "https://huggingface.co/Wan-AI/Wan2.2-I2V-A14B",
                                          "note": "Apache-2.0"})
    (dst / "SOURCES.yaml").write_text(yaml.safe_dump(src, allow_unicode=True, sort_keys=False, width=200))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4:])
