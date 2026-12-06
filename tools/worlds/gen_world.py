"""Generate the L40S jobs and cast.yaml for one world (worlds.py), in the Farma k4 patchwork style.
usage: gen_world.py <world> <content_root> <out_dir>
writes <out_dir>/<world>.jsonl (batch_run: figures 4 seeds, flats 3 seeds, props 2 seeds, textures 2 seeds),
<out_dir>/<world>_music.jsonl (music_run) and <content_root>/content/worlds/<world>/cast.yaml."""
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "farma"))
from gen_cast import FIG, NEG, POSES  # noqa: E402
from worlds import WORLDS  # noqa: E402

STYLE_FIG = ("Style: real photo of a handmade patchwork plush toy sewn from mismatched cotton fabric scraps with small "
             "floral and gingham prints, visible seams, stitched details and a button, {team}.")
STYLE_FLAT = ("Style: embroidered patch, thick glossy satin stitch threads, merrowed rolled border following the outline "
              "of the character's silhouette, {team}.")
# farma's flat prompt said "for a playing card": about a third of the seeds came out as a playing card with corner suits
FLAT = ("The same cute {who} as a flat picture: bust portrait from the chest up, looking out at the viewer, big friendly "
        "eyes, cheerful, empty space around the head. {style} Simple plain background in warm beige (#C9BFAE), no frame, "
        "no text.")
FLAT_NEG = NEG + ", playing card, card suit symbols, letters in corners"
PROP_NEG = ("text, letters, numbers, watermark, frame, border, cast shadow, hands, people, characters, animals, plush toy, "
            "doll, teddy, stuffed animal, figure, creature, face, second object, several objects")
# v2: the v1 wording ("patchwork toy object") made the model add a small plush figure next to most props
PROP = ("Product photo of one single {what}, covered in quilted cotton fabric with {accent}, visible seams and stitches. "
        "Only this one object in the image, nothing else, centered, whole object visible, seen from slightly above. "
        "Soft light from front and above, no cast shadow. Plain solid flat teal background (#2A9D8F).")
PROPS = {"mic": "round ball", "puk": "flat round hockey puck", "palka": "small wooden-handled bat",
         "kulicka": "small round marble", "kamen": "smooth round pebble stone", "plechovka": "small tin can",
         "ryba_s": "small fish", "ryba_m": "medium fish", "ryba_l": "big fish"}
# slots added for the 50 games (art-requests kap. 1): top view unless said otherwise; numbers on pool balls drawn by code
PROPS2 = {"pin": "bowling skittle pin standing upright, seen from the side",
          "dart": "toy dart arrow pointing straight up, seen from the side",
          "coin": "round flat coin token with an embossed star",
          "button": "big round flat sewing button, its four holes and a stitched curve form a simple smiling face",
          "match": "single big matchstick standing upright, round red head at the top, seen from the side",
          # "plain face without dots" still gave pips in jungle and space: keep the face cream, fabric only on the sides
          "domino": "blank domino tile standing upright, portrait orientation, completely plain smooth cream-coloured "
                    "front face, only one thin stitched line across the middle, no dots anywhere, sides and edges",
          "pool_cue": "long billiard cue stick lying horizontally, thin tip pointing to the right, seen from above"}
PUZZLE = ("A square picture of {scene}, made as a handmade patchwork quilt appliqué from cotton fabric scraps with "
          "visible seams and stitches, cheerful, bright, full of detail, no characters, no text. Real photo, even light.")
TEX_NEG = "text, letters, watermark, perspective, shadow, objects, vignette, frame, border"
TEX = ("Seamless flat texture swatch, photographed straight from above, perfectly flat surface filling the whole image, "
       "even diffuse light, no perspective, no objects. Material: {m}")


def fabric(w, t):
    f = WORLDS[w]["team_fabric"]
    return f"accent fabric patches in {f[t]}" if t else "accent fabric patches in soft natural colors"


def main(w, root, out):
    cfg = WORLDS[w]
    rows = []
    for cid, t, role, voice, who, cs in cfg["cast"]:
        rows.append({"id": f"{cid}_v1", "group": "figure", "width": 1024, "height": 1024, "seeds": [1, 2, 3, 4],
                     "negative": NEG, "prompt": FIG.format(who=who, pose=POSES[0],
                                                           style=STYLE_FIG.format(team=fabric(w, t)))})
        rows.append({"id": f"{cid}_flat", "group": "figure", "width": 896, "height": 1232, "seeds": [1, 2, 3],
                     "negative": FLAT_NEG, "prompt": FLAT.format(who=who, style=STYLE_FLAT.format(team=fabric(w, t)))})
    for k, what in PROPS.items():
        rows.append({"id": f"prop_{k}", "group": "figure", "width": 1024, "height": 1024, "seeds": [1, 2],
                     "negative": PROP_NEG, "prompt": PROP.format(what=what, accent=cfg["accent"])})
    for k, what in PROPS2.items():  # domino: blank body, the app draws the pips
        rows.append({"id": f"prop_{k}", "group": "figure", "width": 1024, "height": 1024, "seeds": [1, 2],
                     "negative": PROP_NEG + (", dots, pips, spots" if k == "domino" else ""),
                     "prompt": PROP.format(what=what, accent=cfg["accent"])})
    rows.append({"id": "prop_food", "group": "figure", "width": 1024, "height": 1024, "seeds": [1, 2],
                 "negative": PROP_NEG, "prompt": PROP.format(what=cfg["food"], accent=cfg["accent"])})
    # pool balls: drawn by tools/dice/pool.py in Blender (numbers must be exact), shared by all worlds
    rows.append({"id": "puzzle", "group": "backdrop", "width": 1024, "height": 1024, "seeds": [1, 2],
                 "negative": "text, letters, numbers, watermark, frame, border, people, characters, animals",
                 "prompt": PUZZLE.format(scene=cfg["scene"])})
    for k, m in cfg["tex"].items():
        rows.append({"id": f"tex_{k}", "group": "backdrop", "width": 1024, "height": 1024, "seeds": [1, 2],
                     "negative": TEX_NEG, "prompt": TEX.format(m=m)})
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{w}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (out / f"{w}_music.jsonl").write_text(json.dumps({"id": f"music_{w}", "seconds": 64, "seeds": [1, 2, 3, 4],
                                                      "tags": cfg["music"]}) + "\n")
    cast = {"world": w, "teams": {t: {"color": c} for t, c in cfg["teams"].items()},
            "materials": cfg["materials"], "neutral_color": "#C9BFAE",
            "cast": [{"id": cid, "team": t, "role": role, "voice": voice, "desc": cs}
                     for cid, t, role, voice, who, cs in cfg["cast"]]}
    d = root / "content/worlds" / w
    d.mkdir(parents=True, exist_ok=True)
    (d / "cast.yaml").write_text(f"# {w} cast (specs/art-delivery.md v3). Style: k4 patchwork, same as farma. "
                                 "Source: tools/worlds/worlds.py\n" + yaml.safe_dump(cast, allow_unicode=True,
                                                                                    sort_keys=False, width=200))
    print(w, len(rows), "rows", sum(len(r["seeds"]) for r in rows), "images")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
