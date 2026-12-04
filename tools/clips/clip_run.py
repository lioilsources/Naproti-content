#!/usr/bin/env python3
"""Figure clips (class A/B) via ComfyUI :8188: Wan2.2 i2v 14B + lightx2v 4-step LoRA, first = last frame = the approved
still (every clip starts and ends in the default pose; loops close), then BiRefNet cutout per frame.
usage: clip_run.py <jobs.jsonl> <outdir>
Row: {"id", "clip", "still": "/abs/path.png", "prompt", "negative", "frames", "fps", "size", "seeds": [..]}
writes <outdir>/<id>/<clip>_s<seed>/0001.png … (RGBA) and <id>/<clip>_s<seed>.mp4 (RGB preview). Resumable."""
import json, os, shutil, sys, time, urllib.parse, urllib.request

BASE = "http://127.0.0.1:8188"
INP = "/srv/comfy/ComfyUI/input/naproti_clip"


def post(p, d):
    return json.load(urllib.request.urlopen(urllib.request.Request(BASE + p, json.dumps(d).encode(),
                                                                   {"Content-Type": "application/json"})))


def get(p):
    return urllib.request.urlopen(BASE + p).read()


def wf(r, img, seed, prefix):
    s = r["size"]
    return {
        "uh": {"class_type": "UNETLoader", "inputs": {"unet_name": "wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors", "weight_dtype": "default"}},
        "ul": {"class_type": "UNETLoader", "inputs": {"unet_name": "wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors", "weight_dtype": "default"}},
        "lh": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["uh", 0], "lora_name": "wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors", "strength_model": 1.0}},
        "ll": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["ul", 0], "lora_name": "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors", "strength_model": 1.0}},
        "mh": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["lh", 0], "shift": 5.0}},
        "ml": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["ll", 0], "shift": 5.0}},
        "c": {"class_type": "CLIPLoader", "inputs": {"clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "type": "wan"}},
        "v": {"class_type": "VAELoader", "inputs": {"vae_name": "wan_2.1_vae.safetensors"}},
        "p": {"class_type": "CLIPTextEncode", "inputs": {"text": r["prompt"], "clip": ["c", 0]}},
        "n": {"class_type": "CLIPTextEncode", "inputs": {"text": r.get("negative", ""), "clip": ["c", 0]}},
        "i": {"class_type": "LoadImage", "inputs": {"image": "naproti_clip/" + img}},
        "sc": {"class_type": "ImageScale", "inputs": {"image": ["i", 0], "upscale_method": "lanczos", "width": s, "height": s, "crop": "center"}},
        "f": {"class_type": "WanFirstLastFrameToVideo", "inputs": {"positive": ["p", 0], "negative": ["n", 0], "vae": ["v", 0],
              "width": s, "height": s, "length": r["frames"], "batch_size": 1, "start_image": ["sc", 0], "end_image": ["sc", 0]}},
        "k1": {"class_type": "KSamplerAdvanced", "inputs": {"model": ["mh", 0], "add_noise": "enable", "noise_seed": seed, "steps": 4, "cfg": 1.0,
               "sampler_name": "euler", "scheduler": "simple", "positive": ["f", 0], "negative": ["f", 1], "latent_image": ["f", 2],
               "start_at_step": 0, "end_at_step": 2, "return_with_leftover_noise": "enable"}},
        "k2": {"class_type": "KSamplerAdvanced", "inputs": {"model": ["ml", 0], "add_noise": "disable", "noise_seed": seed, "steps": 4, "cfg": 1.0,
               "sampler_name": "euler", "scheduler": "simple", "positive": ["f", 0], "negative": ["f", 1], "latent_image": ["k1", 0],
               "start_at_step": 2, "end_at_step": 10000, "return_with_leftover_noise": "disable"}},
        "d": {"class_type": "VAEDecode", "inputs": {"samples": ["k2", 0], "vae": ["v", 0]}},
        "o": {"class_type": "VHS_VideoCombine", "inputs": {"images": ["d", 0], "frame_rate": r["fps"], "loop_count": 0, "filename_prefix": prefix,
              "format": "video/h264-mp4", "pix_fmt": "yuv420p", "crf": 17, "save_metadata": False, "trim_to_audio": False,
              "pingpong": False, "save_output": True}},
        "r": {"class_type": "BiRefNetRMBG", "inputs": {"image": ["d", 0], "model": "BiRefNet-general", "sensitivity": 1.0,
              "mask_blur": 0, "mask_offset": 0, "invert_output": False, "refine_foreground": True, "unload_model": False,
              "background": "Alpha", "background_color": "#222222"}},
        "s": {"class_type": "SaveImage", "inputs": {"images": ["r", 0], "filename_prefix": prefix + "_rgba"}},
    }


def fetch(item, dst):
    q = urllib.parse.urlencode({"filename": item["filename"], "subfolder": item["subfolder"], "type": item["type"]})
    open(dst + ".part", "wb").write(get("/view?" + q))
    os.replace(dst + ".part", dst)


def main(jobs, out):
    os.makedirs(INP, exist_ok=True)
    for _ in range(120):
        try:
            get("/system_stats")
            break
        except Exception:
            time.sleep(5)
    for r in (json.loads(l) for l in open(jobs) if l.strip()):
        img = f"{r['id']}.png"
        shutil.copy(r["still"], f"{INP}/{img}")
        for seed in r["seeds"]:
            name = f"{r['clip']}_s{seed}"
            fdir = os.path.join(out, r["id"], name)
            if os.path.exists(os.path.join(fdir, "DONE")):
                continue
            os.makedirs(fdir, exist_ok=True)
            t0 = time.time()
            pid = post("/prompt", {"prompt": wf(r, img, seed, f"naproti_clip/{r['id']}_{name}")})["prompt_id"]
            while True:
                h = json.loads(get("/history/" + pid))
                if pid in h and (h[pid].get("outputs") or h[pid].get("status", {}).get("status_str") == "error"):
                    break
                time.sleep(2)
            outs = h[pid].get("outputs", {})
            frames = [im for o in outs.values() for im in o.get("images", []) if "_rgba" in im["filename"]]
            mp4 = [g for o in outs.values() for g in o.get("gifs", []) if g["filename"].endswith(".mp4")]
            if not frames:
                print("ERR", r["id"], name, json.dumps(h[pid].get("status"))[:600], flush=True)
                continue
            for n, im in enumerate(sorted(frames, key=lambda x: x["filename"]), 1):
                fetch(im, os.path.join(fdir, f"{n:04d}.png"))
            if mp4:
                fetch(mp4[0], os.path.join(out, r["id"], name + ".mp4"))
            open(os.path.join(fdir, "DONE"), "w").write(str(len(frames)))
            print(f"{r['id']}/{name} {len(frames)} frames {time.time() - t0:.1f}s", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
