"""props_fix1.jsonl: redo props that came out as dolls; concrete materials, no 'toy' wording."""
import json

NEG = ("text, letters, numbers, watermark, frame, border, cast shadow, hands, people, doll, plush figure, character, "
       "face, eyes, animal")
P = ("A single {what}, centered, whole object visible, seen from slightly above, product photo. Soft light from front "
     "and above, no cast shadow. Plain solid flat teal background (#2A9D8F).")
PROPS = {
    "puk": "flat round hockey puck sewn from dark brown patchwork fabric, stitched edge, like a small round cushion",
    "kamen": "smooth rounded grey river pebble, real stone, no face",
    "kulicka": "single small glass marble with a colorful swirl inside, real glass",
    "palka": "short wooden paddle bat with a handle wrapped in gingham fabric strip",
    "plechovka": "empty small round metal tin can, real metal, with a floral patchwork fabric label, nothing inside",
}
with open("props_fix1.jsonl", "w") as f:
    for k, what in PROPS.items():
        f.write(json.dumps({"id": f"prop_{k}", "group": "figure", "width": 1024, "height": 1024, "seeds": [3, 4],
                            "negative": NEG, "prompt": P.format(what=what)}) + "\n")
