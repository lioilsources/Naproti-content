"""Generate s1.jsonl: S1 style exploration (textile variants k*, wild styles x*). Same rows as S0."""
import json

NEG = "text, letters, watermark, signature, frame, border, scary, weapon, cast shadow, multiple characters"
SHEEP = ("A cute little sheep character, a game piece figure for a children's board game. Full body, front view seen "
         "from slightly above (about 30 degrees), looking straight at the camera, feet at the bottom center. Big friendly "
         "eyes, round fluffy curly wool in warm cream white (#F2EDE4), small dark grey face, ears and legs, cheerful smile, "
         "rounded chunky proportions, clear readable silhouette even when tiny. Style: {s} Soft light from front and above, "
         "no cast shadow. Plain solid flat teal background (#2A9D8F).")
FLAT = ("The same cute little sheep character as a flat picture for a playing card: bust portrait from the chest up, "
        "looking out of the picture at the viewer, big friendly eyes, fluffy curly cream white wool, small dark grey face "
        "and ears, cheerful smile, empty space around the head. Style: {s} Simple plain background in warm beige "
        "(#C9BFAE), no frame, no text.")
BOARD = ("Flat lay photo straight from above, camera pointing directly down, orthographic, no perspective: the corner of a "
         "board game lying on a rustic farm table, a grid of alternating light and dark squares, one straight groove line, "
         "one small round pit, the board edge visible, wisps of golden straw hay scattered on the table. Farm theme, cozy "
         "and friendly, no game pieces. Style: {s} Soft even light.")

STYLES = {
    "k1": ("a real macro photo of a crocheted amigurumi toy made of cotton yarn, tight visible crochet stitches, "
           "black safety-bead eyes, tiny embroidered smile.",
           "cross-stitch embroidery on natural linen fabric, every pixel a visible thread X stitch.",
           "the board is a crocheted and knitted blanket with a stitched grid of yarn squares."),
    "k2": ("a real photo of a chunky hand-knitted wool toy, big soft knit loops, cable-knit pattern on the body, "
           "button eyes.",
           "Nordic sweater jacquard knit motif, picture built from visible knitted V stitches, two or three yarn colors.",
           "the board is a thick hand-knitted blanket, squares knitted in two wool colors, cable border."),
    "k3": ("a needle-felted wool figurine, stop-motion animation puppet, tactile fuzzy wool fibers, slightly "
           "imperfect handmade shapes, miniature diorama photo.",
           "wool felt appliqué picture, cut felt pieces sewn on with contrasting blanket-stitch edges.",
           "a needle-felted miniature diorama, the board made of felt with a stitched grid, tiny felt hay."),
    "k4": ("a patchwork plush toy sewn from mismatched cotton fabric scraps with small floral and gingham prints, "
           "visible seams and buttons.",
           "embroidered patch, thick glossy satin stitch threads, merrowed rolled border around the sheep shape.",
           "the board is a patchwork quilt, squares of gingham and floral cotton, visible quilting stitches."),
    "x1": ("a hand-painted turned wooden toy, smooth beech wood with visible grain, simple painted features, "
           "Montessori toy look, real photo.",
           "linocut print, bold carved lines, two ink colors, rough hand-printed texture.",
           "a smooth beech wood board with painted squares and visible wood grain."),
    "x2": ("a 3D sculpture folded and glued from colored paper, origami and papercraft, crisp paper edges, "
           "layered paper wool curls, real photo.",
           "layered paper-cut shadowbox illustration, several stacked paper layers with soft shadows between them.",
           "the board made of layered colored cardstock, paper grid, paper-cut hay."),
    "x3": ("a glossy hand-painted ceramic figurine, glazed porcelain, soft reflections, brush-painted details.",
           "risograph print, grainy two-tone ink, slight color misregistration, halftone texture.",
           "the board made of glazed ceramic tiles in two colors, grout lines between tiles."),
    "x4": ("a hand-painted watercolor character with loose ink outlines, as drawn in a classic picture book, "
           "paper texture visible.",
           "loose watercolor and ink picture book illustration, soft washes, paper texture.",
           "loose watercolor and ink picture book painting."),
    "x5": ("voxel art, the sheep built from small cubes, clean isometric 3D render, bright simple colors.",
           "clean pixel art, limited palette, crisp square pixels.",
           "voxel art, everything built from small cubes, clean 3D render."),
    "x6": ("mid-century modern graphic style like a 1960s children's book, flat geometric shapes, limited palette "
           "of mustard, teal and cream, subtle print texture, flat 2D standee.",
           "mid-century modern 1960s children's book illustration, flat geometric shapes, limited palette, print texture.",
           "mid-century modern 1960s flat graphic illustration, geometric shapes, limited palette, print texture."),
}

with open("s1.jsonl", "w") as f:
    for v, (sf, sl, sb) in STYLES.items():
        for g, grp, w, h, t, s in [("figure", "figure", 1024, 1024, SHEEP, sf), ("flat", "backdrop", 896, 1232, FLAT, sl),
                                   ("board", "backdrop", 1024, 1024, BOARD, sb)]:
            f.write(json.dumps({"id": f"{v}_{g}", "group": grp, "width": w, "height": h, "seeds": [1, 2],
                                "negative": NEG, "prompt": t.format(s=s)}) + "\n")
