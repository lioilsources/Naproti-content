#!/usr/bin/env python3
"""Qwen-Image + BiRefNet batch via ComfyUI :8188.
Usage: batch_run.py jobs.jsonl outdir [--groups figure,...] [--exclude-groups figure]
Per row: seeds from row["seeds"]; writes <id>_s<seed>.png and, unless group==backdrop, <id>_s<seed>.rgba.png. Resumable."""
import argparse, json, os, shutil, time, urllib.request, urllib.parse
BASE = "http://127.0.0.1:8188"; INP = "/srv/comfy/ComfyUI/input/mutant"
def post(p, d): return json.load(urllib.request.urlopen(urllib.request.Request(BASE + p, json.dumps(d).encode(), {"Content-Type": "application/json"})))
def get(p): return urllib.request.urlopen(BASE + p).read()
def run(wf, dst):
    pid = post("/prompt", {"prompt": wf})["prompt_id"]
    while True:
        h = json.loads(get("/history/" + pid))
        if pid in h and (h[pid].get("outputs") or h[pid].get("status", {}).get("status_str") == "error"): break
        time.sleep(1)
    for o in h[pid].get("outputs", {}).values():
        for im in o.get("images", []):
            q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
            tmp = dst + ".part"; open(tmp, "wb").write(get("/view?" + q)); os.replace(tmp, dst); return True
    print("ERR", dst, json.dumps(h[pid].get("status"))[:500], flush=True); return False
def gen_wf(j, seed):
    return {
        "u": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_fp8_e4m3fn.safetensors", "weight_dtype": "default"}},
        "c": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors", "type": "qwen_image"}},
        "v": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "ms": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["u", 0], "shift": 3.1}},
        "p": {"class_type": "CLIPTextEncode", "inputs": {"text": j["prompt"], "clip": ["c", 0]}},
        "n": {"class_type": "CLIPTextEncode", "inputs": {"text": j.get("negative", ""), "clip": ["c", 0]}},
        "l": {"class_type": "EmptySD3LatentImage", "inputs": {"width": j["width"], "height": j["height"], "batch_size": 1}},
        "k": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 50, "cfg": 4.0, "sampler_name": "euler",
              "scheduler": "simple", "denoise": 1.0, "model": ["ms", 0], "positive": ["p", 0], "negative": ["n", 0], "latent_image": ["l", 0]}},
        "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k", 0], "vae": ["v", 0]}},
        "s": {"class_type": "SaveImage", "inputs": {"images": ["d", 0], "filename_prefix": "mutant/" + j["id"]}},
    }
def rmbg_wf(name):
    return {"li": {"class_type": "LoadImage", "inputs": {"image": "mutant/" + name}},
            "r": {"class_type": "BiRefNetRMBG", "inputs": {"image": ["li", 0], "model": "BiRefNet-general", "sensitivity": 1.0,
                  "mask_blur": 0, "mask_offset": 0, "invert_output": False, "refine_foreground": True, "unload_model": False,
                  "background": "Alpha", "background_color": "#222222"}},
            "s": {"class_type": "SaveImage", "inputs": {"images": ["r", 0], "filename_prefix": "mutant_rgba/" + name[:-4]}}}
ap = argparse.ArgumentParser(); ap.add_argument("jobs"); ap.add_argument("out")
ap.add_argument("--groups"); ap.add_argument("--exclude-groups"); a = ap.parse_args()
inc = set(a.groups.split(",")) if a.groups else None; exc = set(a.exclude_groups.split(",")) if a.exclude_groups else set()
jobs = [json.loads(l) for l in open(a.jobs) if l.strip()]
jobs = [j for j in jobs if (inc is None or j["group"] in inc) and j["group"] not in exc]
os.makedirs(a.out, exist_ok=True); os.makedirs(INP, exist_ok=True)
for _ in range(120):
    try: get("/system_stats"); break
    except Exception: time.sleep(5)
for j in jobs:
    for s in j["seeds"]:
        name = f"{j['id']}_s{s}.png"; dst = f"{a.out}/{name}"; t0 = time.time()
        if not os.path.exists(dst):
            if not run(gen_wf(j, s), dst): continue
            print(f"{dst} {time.time()-t0:.1f}s", flush=True)
        if j["group"] == "backdrop": continue
        rd = dst[:-4] + ".rgba.png"
        if not os.path.exists(rd):
            shutil.copy(dst, f"{INP}/{name}"); t1 = time.time()
            if run(rmbg_wf(name), rd): print(f"{rd} {time.time()-t1:.1f}s", flush=True)
print("DONE", flush=True)
