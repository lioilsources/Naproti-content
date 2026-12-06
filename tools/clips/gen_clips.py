"""Clip jobs (NAPROTI_PLAN 11.3) for clip_run.py. usage: gen_clips.py <id> <still on L40S> <class A|B> [seeds] > jobs.jsonl"""
import json
import sys

FPS = 16
BASE = ("the same cute 3D animated character, full body, front view, static camera, plain unchanging background, "
        "lively expressive cartoon animation with big clearly visible movement, ends in exactly the same pose as it starts, ")
NEG = ("camera movement, zoom, pan, background change, extra characters, text, watermark, blur, deformed, "
       "extra limbs, flicker, scene cut")
CLIPS = {  # clip: (seconds, motion)
    "idle": (2.0, "standing still, breathing gently, blinks once, feet do not move"),
    "hop": (1.0, "jumps up high in place with both feet leaving the ground, squashes on landing, and lands back in the starting pose"),
    "cheer": (1.5, "raises both arms or wings happily, cheers, then returns to the starting pose"),
    "sad": (1.5, "looks very sad: head hangs low, shoulders and arms or wings droop down, body slumps, a big sigh, then slowly returns to the starting pose"),
    "wave": (1.5, "lifts one arm or wing high above the head and waves it widely side to side at the camera several times, then lowers it back to the starting pose"),
    "talk": (2.0, "talking, mouth and head move as if speaking, body stays in place"),
    "hit": (1.0, "leans the whole body forward in a quick strong lunge toward the camera, like a playful tackle, then springs back to the starting pose"),
    "sleep": (2.0, "fast asleep standing up: eyes stay closed the whole time, head slowly nods down onto the chest and back up, body rises and falls with slow deep breaths"),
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
