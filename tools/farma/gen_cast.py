"""Generate farma.jsonl: 14 Farma characters in the k4 patchwork style (figure x2 prompts x2 seeds, flat x2 seeds)."""
import json

NEG = ("text, letters, numbers, color codes, watermark, signature, frame, border, scary, weapon, cast shadow, "
       "multiple characters, board game, game pieces, tokens, dice, toys in background")
TEAM = {"a": "accent fabric patches in warm cream white", "b": "accent fabric patches in brick red",
        "-": "accent fabric patches in soft natural colors"}
STYLE_FIG = ("Style: real photo of a handmade patchwork plush toy sewn from mismatched cotton fabric scraps with small "
             "floral and gingham prints, visible seams, stitched details and a button, {team}.")
STYLE_FLAT = ("Style: embroidered patch, thick glossy satin stitch threads, merrowed rolled border following the outline of the character's silhouette, "
              "{team}.")
FIG = ("A cute {who}, a single standalone toy figure. Full body, {pose}, feet at the bottom center. "
       "Big friendly eyes, cheerful, rounded chunky proportions, clear readable silhouette even when tiny. {style} "
       "Soft light from front and above, no cast shadow. Plain solid flat teal background (#2A9D8F).")
POSES = ["front view seen from slightly above (about 30 degrees), looking straight at the camera",
         "three-quarter view seen from slightly above, turned a little to the left, looking at the camera"]
FLAT = ("The same cute {who} as a flat picture for a playing card: bust portrait from the chest up, looking out at the "
        "viewer, big friendly eyes, cheerful, empty space around the head. {style} Simple plain background in warm "
        "beige (#C9BFAE), no frame, no text.")

CAST = [  # id, team, description
    ("ovecka", "a", "little sheep with fluffy curly cream wool, small dark grey face and ears"),
    ("kuzlatko", "a", "little goat kid with tiny horns, springy legs, mid-hop and playful"),
    ("byk", "a", "young bull calf, sturdy broad shoulders, solid warm brown fabric body (not spotted), big curved cream horns, wide nose with a brass nose ring, kind smile"),
    ("pes", "a", "wise sheepdog with a calm knowing look, long fluffy fur, a little scarf"),
    ("kravicka", "a", "sweet cow with a daisy flower tucked behind one ear, spotted fabric"),
    ("kohout", "a", "proud rooster with a big red comb and a fluffy tail, chest puffed out"),
    ("lisak_malo", "b", "small fox cub from a mischievous little gang, oversized ears, cheeky grin"),
    ("lasicka", "b", "slim nimble weasel, quick and wiggly, long body and tail"),
    ("jezevec", "b", "grumpy but lovable badger with a striped black and white face, arms crossed"),
    ("vrana", "b", "clever crow with shiny black fabric feathers and a smart sideways glance"),
    ("liska", "b", "sly playful vixen fox with a bushy tail and a mischievous wink"),
    ("lis", "b", "big chubby boss fox, leader of the gang, round belly, bushy tail, a patchwork flat cap, confident grin, no clothes other than the cap"),
    ("krtecek", "-", "little mole peeking out, velvety dark fabric, pink nose and big digging paws"),
    ("snek", "-", "little snail with a round patchwork spiral shell, friendly eye stalks"),
]

if __name__ == "__main__":
    with open("farma.jsonl", "w") as f:
        for cid, team, who in CAST:
            t = TEAM[team]
            for i, pose in enumerate(POSES):
                f.write(json.dumps({"id": f"{cid}_v{i+1}", "group": "figure", "width": 1024, "height": 1024,
                                    "seeds": [1, 2], "negative": NEG,
                                    "prompt": FIG.format(who=who, pose=pose, style=STYLE_FIG.format(team=t))}) + "\n")
            f.write(json.dumps({"id": f"{cid}_flat", "group": "backdrop", "width": 896, "height": 1232, "seeds": [1, 2],
                                "negative": NEG, "prompt": FLAT.format(who=who, style=STYLE_FLAT.format(team=t))}) + "\n")
