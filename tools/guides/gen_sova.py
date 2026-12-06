"""sova.jsonl: the guide owl Sova in the k4 patchwork style (figure x2 poses x4 seeds, flat portrait x4 seeds)."""
import json
import sys

sys.path.insert(0, "../farma")
from gen_cast import FIG, FLAT, NEG, POSES, STYLE_FIG, STYLE_FLAT  # noqa: E402

WHO = ("wise friendly owl, the guide who teaches children the game, round body, big round amber eyes, small ear tufts, "
       "soft brown and cream fabric feathers, round dark glasses, one wing raised as if explaining, bare head")
TEAM = "accent fabric patches in soft natural colors"

with open("sova.jsonl", "w") as f:
    for i, pose in enumerate(POSES):
        f.write(json.dumps({"id": f"sova_v{i+1}", "group": "figure", "width": 1024, "height": 1024, "seeds": [1, 2, 3, 4],
                            "negative": NEG, "prompt": FIG.format(who=WHO, pose=pose, style=STYLE_FIG.format(team=TEAM))}) + "\n")
    f.write(json.dumps({"id": "sova_flat", "group": "backdrop", "width": 896, "height": 1232, "seeds": [5, 6, 7, 8],
                        "negative": NEG + ", hat, cap, headwear", "prompt": FLAT.format(who=WHO, style=STYLE_FLAT.format(team=TEAM))}) + "\n")
