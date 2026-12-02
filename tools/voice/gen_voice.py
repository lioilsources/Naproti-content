"""Guide voice (Sova) and babble syllables via the TTS service (Piper cs, Kokoro en/babble).
usage: gen_voice.py <tts_url> <naproti_repo> <content_root> [voice|babble|all]
Writes delivery/voice/<lang>/<key>.ogg + SOURCES.yaml and delivery/guides/babble/<voice>/NN.ogg + SOURCES.yaml.
Ogg Opus, mono, loudness-normalised (EBU R128, -16 LUFS)."""
import json
import subprocess
import sys
import tempfile
import urllib.request
import uuid
from pathlib import Path

import yaml

KEYS = ["ovecky_t1", "ovecky_t2", "ovecky_t3", "ovecky_t4", "tutorialDone", "hintCapture", "hintBlock", "hintThreat",
        "hintSafe", "hintDevelop", "hintScore", "hintRisk", "hintGeneric", "guide_capture"]
# Sova: calm, warm female voice in both languages.
OWL = {"cs": {"model": "piper-cs-kasandra-medium"}, "en": {"model": "kokoro-82m", "voice": "bf_emma"}}
LIC = {
    "piper-kasandra": {"commercial": True, "url": "https://huggingface.co/ondrazarici/Cassandra-Kasandra-piper-cz",
                       "note": "voice CC BY 4.0 (attribution: ondrazarici), Piper engine MIT"},
    "piper-jirka": {"commercial": True, "url": "https://github.com/OHF-Voice/voice-datasets",
                    "note": "dataset CC0, Piper engine MIT"},
    "kokoro": {"commercial": True, "url": "https://huggingface.co/hexgrad/Kokoro-82M", "note": "Apache-2.0"},
}
# Babble: 12 nonsense syllables per colour; base Kokoro voice + ffmpeg pitch/tempo/effect.
SYL = ["ba", "lu", "mi", "do", "pe", "ka", "ni", "bo", "tu", "la", "pi", "mo"]
COLORS = {  # voice, pitch factor, tempo, extra filter
    "maly": ("af_heart", 1.25, 1.1, ""),
    "velky": ("am_adam", 0.8, 0.9, ""),
    "pisklavy": ("af_bella", 1.6, 1.25, ""),
    "brucoun": ("am_eric", 0.7, 0.85, ",lowpass=f=2500"),
    "robot": ("am_echo", 1.0, 1.0, ",afftfilt=real='hypot(re,im)*sin(0)':imag='hypot(re,im)*cos(0)':win_size=512:overlap=0.75"),
    "bublavy": ("af_nicole", 1.15, 1.0, ",vibrato=f=12:d=0.6"),
}


def synth(url, req):
    b = "----" + uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"request\"\r\n\r\n{json.dumps(req)}\r\n--{b}--\r\n").encode()
    r = urllib.request.Request(url + "/synthesize", data=body,
                               headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    with urllib.request.urlopen(r, timeout=120) as resp:
        return resp.read()


def to_ogg(wav, out, filt=""):
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav") as t:
        t.write(wav)
        t.flush()
        trim = "silenceremove=start_periods=1:start_threshold=-45dB"  # leading silence only
        af = f"{trim},areverse,{trim},areverse{filt},loudnorm=I=-16:TP=-1.5:LRA=11"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", t.name, "-af", af, "-ac", "1", "-ar", "48000",
                        "-c:a", "libopus", "-b:a", "48k", str(out)], check=True)


def voice(url, repo, root):
    for lang, cfg in OWL.items():
        texts = json.loads((repo / f"i18n/{lang}.json").read_text())
        d = root / f"delivery/voice/{lang}"
        files = {}
        for k in KEYS:
            if k not in texts:
                print("missing key", lang, k)
                continue
            to_ogg(synth(url, dict(cfg, text=texts[k])), d / f"{k}.ogg")
        lic = "kokoro" if cfg["model"].startswith("kokoro") else "piper-kasandra"
        files["./"] = {"model": cfg["model"] + (":" + cfg["voice"] if "voice" in cfg else ""),
                       "workflow": "tools/voice/gen_voice.py", "seed": 0, "license": lic}
        (d / "SOURCES.yaml").write_text(yaml.safe_dump({"licenses": {lic: LIC[lic]}, "files": files},
                                                       allow_unicode=True, sort_keys=False))
        print(d, len(list(d.glob("*.ogg"))), "lines")


def babble(url, root):
    d = root / "delivery/guides/babble"
    for color, (v, pitch, tempo, extra) in COLORS.items():
        for i, s in enumerate(SYL, 1):
            wav = synth(url, {"model": "kokoro-82m", "voice": v, "text": s + "!"})
            filt = f",asetrate=24000*{pitch},aresample=24000,atempo={tempo / pitch:.3f}" + extra + \
                ",atrim=0:0.45,afade=t=out:st=0.4:d=0.05"  # syllable_s max 0.5
            to_ogg(wav, d / f"{color}/{i:02d}.ogg", filt)
    src = root / "delivery/guides/SOURCES.yaml"
    data = yaml.safe_load(src.read_text()) if src.exists() else {"licenses": {}, "files": {}}
    data["licenses"]["kokoro"] = LIC["kokoro"]
    data["files"]["babble/"] = {"model": "kokoro-82m", "workflow": "tools/voice/gen_voice.py babble (ffmpeg pitch)",
                                "seed": 0, "license": "kokoro"}
    src.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False))
    print(d, "babble done")


if __name__ == "__main__":
    url, repo, root = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    what = sys.argv[4] if len(sys.argv) > 4 else "all"
    if what in ("voice", "all"):
        voice(url, repo, root)
    if what in ("babble", "all"):
        babble(url, root)
