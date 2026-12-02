"""props.jsonl: Farma props in the k4 patchwork style (RGBA via cutout), plus cutout-only rows for picked flats."""
import json
from picks import FLAT

NEG = "text, letters, numbers, watermark, frame, border, cast shadow, hands, people, characters, animals"
P = ("A single {what}, a small handmade patchwork toy object sewn from cotton fabric scraps with small floral and "
     "gingham prints, visible seams and stitches, centered, whole object visible, seen from slightly above. Real photo, "
     "soft light from front and above, no cast shadow. Plain solid flat teal background (#2A9D8F).")
PROPS = {"mic": "round ball", "puk": "flat round hockey puck", "palka": "small wooden-handled bat",
         "kulicka": "small round marble", "kamen": "smooth round pebble stone", "plechovka": "small tin can",
         "ryba_s": "small fish", "ryba_m": "medium fish", "ryba_l": "big fish"}
with open("props.jsonl", "w") as f:
    for k, what in PROPS.items():
        f.write(json.dumps({"id": f"prop_{k}", "group": "figure", "width": 1024, "height": 1024, "seeds": [1, 2],
                            "negative": NEG, "prompt": P.format(what=what)}) + "\n")
    # existing flats: batch_run skips generation (file exists) and only makes the .rgba.png cutout
    for cid, s in FLAT.items():
        f.write(json.dumps({"id": f"{cid}_flat", "group": "figure", "width": 896, "height": 1232, "seeds": [s],
                            "negative": "", "prompt": ""}) + "\n")
