"""Clip jobs (NAPROTI_PLAN 11.3) for clip_run.py. usage: gen_clips.py <id> <still on L40S> <class A|B> [seeds] > jobs.jsonl"""
import json
import sys

FPS = 16
BASE = ("the same cute 3D animated character, full body, front view, static camera, plain unchanging background, "
        "smooth gentle animation, ends in exactly the same pose as it starts, ")
NEG = ("camera movement, zoom, pan, background change, extra characters, text, watermark, blur, deformed, "
       "extra limbs, flicker, scene cut")
CLIPS = {  # clip: (seconds, motion)
    "idle": (2.0, "standing still, breathing gently, blinks once, feet do not move"),
    "hop": (1.0, "a small hop in place and lands back in the starting pose"),
    "cheer": (1.5, "raises both arms or wings happily, cheers, then returns to the starting pose"),
    "sad": (1.5, "droops head and shoulders sadly, then returns to the starting pose"),
    "wave": (1.5, "waves one arm or wing at the camera, then returns to the starting pose"),
    "talk": (2.0, "talking, mouth and head move as if speaking, body stays in place"),
    "hit": (1.0, "a short quick lunge forward and back to the starting pose"),
    "sleep": (2.0, "eyes closed, sleeping standing up, slow calm breathing"),
}
CLASS = {"A": list(CLIPS), "B": ["idle", "hop", "cheer", "sad"]}


def frames(sec):
    n = round(sec * FPS)
    return n - n % 4 + 1  # Wan needs 4k+1


if __name__ == "__main__":
    cid, still, cls = sys.argv[1], sys.argv[2], sys.argv[3]
    seeds = [int(s) for s in (sys.argv[4] if len(sys.argv) > 4 else "1,2").split(",")]
    for clip in CLASS[cls]:
        sec, motion = CLIPS[clip]
        print(json.dumps({"id": cid, "clip": clip, "still": still, "prompt": BASE + motion, "negative": NEG,
                          "frames": frames(sec), "fps": FPS, "size": 640, "seeds": seeds}))
