"""guides.jsonl: the guides Lišák, Zajíc, Bobr and Veverka in the k4 patchwork style, same recipe as Sova
(figure x2 poses x4 seeds, flat portrait x4 seeds). Each guide must read differently from the world casts
(the farma fox `lis` is a gang boss; the guide fox is a friendly card dealer).
usage: gen_guides.py <out.jsonl>"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "farma"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "worlds"))
from gen_cast import FIG, NEG, POSES, STYLE_FIG  # noqa: E402
from gen_world import FLAT, FLAT_NEG, STYLE_FLAT  # noqa: E402

GUIDES = {  # id: (who, accent fabric)
    "lisak": ("clever cheerful fox, the guide who teaches children card games, slim body, big bushy tail with a cream "
              "tip, bright green eyes, a small neat bow tie, one paw raised as if explaining, bare head",
              "accent fabric patches in orange and deep green"),
    "zajic": ("lively happy hare, the guide who teaches children dice games, long upright ears, big front teeth smile, "
              "small round cotton tail, one paw raised as if explaining, bare head",
              "accent fabric patches in light grey and sunny yellow"),
    "bobr": ("strong friendly beaver, the guide who teaches children sport and flicking games, chunky round body, two big "
             "front teeth, flat wide stitched tail, sporty striped scarf, one paw raised as if explaining, bare head",
             "accent fabric patches in brown and sky blue"),
    "veverka": ("quick playful squirrel, the guide who teaches children fast reaction and puzzle games, big curly bushy "
                "tail, tufted ears, bright eyes, one paw raised as if explaining, bare head",
                "accent fabric patches in red-orange and leaf green"),
}


def main(out):
    rows = []
    for gid, (who, team) in GUIDES.items():
        for i, pose in enumerate(POSES):
            rows.append({"id": f"{gid}_v{i+1}", "group": "figure", "width": 1024, "height": 1024, "seeds": [1, 2, 3, 4],
                         "negative": NEG, "prompt": FIG.format(who=who, pose=pose, style=STYLE_FIG.format(team=team))})
        rows.append({"id": f"{gid}_flat", "group": "figure", "width": 896, "height": 1232, "seeds": [1, 2, 3, 4],
                     "negative": FLAT_NEG + ", hat, cap, headwear",
                     "prompt": FLAT.format(who=who, style=STYLE_FLAT.format(team=team))})
    Path(out).write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(out, len(rows), "rows", sum(len(r["seeds"]) for r in rows), "images")


if __name__ == "__main__":
    main(sys.argv[1])
