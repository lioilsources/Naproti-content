#!/usr/bin/env python3
"""ACE-Step 3.5B music via ComfyUI :8188 (Apache-2.0). usage: music_run.py <jobs.jsonl> <outdir>
Row: {"id", "tags", "seconds", "seeds": [..]}; writes <id>_s<seed>.flac. Resumable."""
import json, os, sys, time, urllib.parse, urllib.request
BASE = "http://127.0.0.1:8188"
def post(p, d): return json.load(urllib.request.urlopen(urllib.request.Request(BASE + p, json.dumps(d).encode(), {"Content-Type": "application/json"})))
def get(p): return urllib.request.urlopen(BASE + p).read()
def wf(j, seed):
    return {
        "ck": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "ace_step_v1_3.5b.safetensors"}},
        "ms": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["ck", 0], "shift": 5.0}},
        "te": {"class_type": "TextEncodeAceStepAudio", "inputs": {"clip": ["ck", 1], "tags": j["tags"], "lyrics": "[inst]", "lyrics_strength": 0.99}},
        "neg": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["te", 0]}},
        "lat": {"class_type": "EmptyAceStepLatentAudio", "inputs": {"seconds": j["seconds"], "batch_size": 1}},
        "k": {"class_type": "KSampler", "inputs": {"model": ["ms", 0], "positive": ["te", 0], "negative": ["neg", 0], "latent_image": ["lat", 0],
              "seed": seed, "steps": 50, "cfg": 5.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "d": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["k", 0], "vae": ["ck", 2]}},
        "s": {"class_type": "SaveAudio", "inputs": {"audio": ["d", 0], "filename_prefix": "naproti_audio/" + j["id"]}},
    }
def run(w, dst):
    pid = post("/prompt", {"prompt": w})["prompt_id"]
    while True:
        h = json.loads(get("/history/" + pid))
        if pid in h and (h[pid].get("outputs") or h[pid].get("status", {}).get("status_str") == "error"): break
        time.sleep(2)
    for o in h[pid].get("outputs", {}).values():
        for a in o.get("audio", []):
            q = urllib.parse.urlencode({"filename": a["filename"], "subfolder": a["subfolder"], "type": a["type"]})
            open(dst + ".part", "wb").write(get("/view?" + q)); os.replace(dst + ".part", dst); return True
    print("ERR", dst, json.dumps(h[pid].get("status"))[:500], flush=True); return False
jobs = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]; out = sys.argv[2]; os.makedirs(out, exist_ok=True)
for _ in range(120):
    try: get("/system_stats"); break
    except Exception: time.sleep(5)
for j in jobs:
    for s in j["seeds"]:
        dst = f"{out}/{j['id']}_s{s}.flac"; t = time.time()
        if os.path.exists(dst): continue
        if run(wf(j, s), dst): print(dst, f"{time.time()-t:.0f}s", flush=True)
print("DONE", flush=True)
