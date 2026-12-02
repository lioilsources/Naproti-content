"""Generate tex.jsonl: flat top-down material textures for code-composed boards (S1 board fix)."""
import json

NEG = "text, letters, watermark, perspective, shadow, objects, vignette, frame, border"
BASE = ("Seamless flat texture swatch, photographed straight from above, perfectly flat surface filling the whole image, "
        "even diffuse light, no perspective, no objects. Material: {m}")
MATS = {
    "k1_light": "tight crochet stitches in cream white cotton yarn (#F2EDE4).",
    "k1_dark": "tight crochet stitches in warm brown cotton yarn (#8A5A3B).",
    "k2_light": "chunky hand-knitted stockinette wool, cream white (#F2EDE4).",
    "k2_dark": "chunky hand-knitted stockinette wool, warm brown (#8A5A3B).",
    "k3_light": "needle felted wool felt sheet, soft fuzzy fibers, cream white (#F2EDE4).",
    "k3_dark": "needle felted wool felt sheet, soft fuzzy fibers, chocolate brown (#5C3A26).",
    "k4_light": "cotton fabric with a small cream and white gingham check.",
    "k4_dark": "cotton fabric with a small brown floral calico print.",
    "table": "rustic old wooden farm table planks, warm brown, a few scattered golden straw wisps.",
}
with open("tex.jsonl", "w") as f:
    for k, m in MATS.items():
        f.write(json.dumps({"id": f"tex_{k}", "group": "backdrop", "width": 1024, "height": 1024, "seeds": [1, 2],
                            "negative": NEG, "prompt": BASE.format(m=m)}) + "\n")
