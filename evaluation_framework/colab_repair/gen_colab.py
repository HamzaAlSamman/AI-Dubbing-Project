"""gen_colab.py jobs.json ref.wav ref_text.txt out_dir
Habibi generation on a free Colab T4 with the khaled v2 settings: fp32, nfe 32, cfg 2.0, speed 1.0.
jobs.json: [{"out": "KEY_s1_e030", "text": "...", "seed": 1, "fix_duration": 9.53 or null}, ...]
text must already be prepared by the PC driver (Arabic comma to Latin, tanween and shadda removed); it is used as is.
Output is 32-bit float, like khaled v2, because samples can exceed 1.0.
fix_duration = seconds of reference + generated audio, as computed on the PC; null = package default.
Resumable: existing files are skipped; each file is written atomically. Never edits its inputs."""
import json, os, sys, time, hashlib, torch, soundfile as sf
from importlib.metadata import version
from importlib.resources import files
from hydra.utils import get_class
from omegaconf import OmegaConf
from huggingface_hub import hf_hub_download as get
import f5_tts.infer.utils_infer as U
from f5_tts.infer.utils_infer import load_model, load_vocoder, preprocess_ref_audio_text
from habibi_tts.infer.utils_infer import infer_process
WANT = {"habibi-tts": "0.1.1", "f5-tts": "1.2.0", "torch": "2.8.0", "torchaudio": "2.8.0", "vocos": "0.1.0",
        "x-transformers": "2.31.20", "torchdiffeq": "0.2.5", "pydub": "0.25.1", "transformers": "5.24.1", "numpy": "2.5.5"}
have = {k: version(k).split("+")[0] for k in WANT}
assert have == WANT, ("version mismatch", have)
jobs, ref, reft, out = sys.argv[1:5]; os.makedirs(out, exist_ok=True)
jobs = json.load(open(jobs, encoding="utf-8")); assert len({j["out"] for j in jobs}) == len(jobs)
ck = get("SWivid/Habibi-TTS", "Specialized/MSA/model_200000.safetensors")
h = hashlib.sha256()
with open(ck, "rb") as f:
    for b in iter(lambda: f.read(1 << 22), b""): h.update(b)
assert h.hexdigest().startswith("708a107b") and h.hexdigest().endswith("34cd1"), h.hexdigest()
# load_model picks fp16 on a T4 and would round the weights; force fp32 at load time, as on the PC
_load = U.load_checkpoint
U.load_checkpoint = lambda model, path, device, dtype=None, use_ema=True: _load(model, path, device, dtype=torch.float32, use_ema=use_ema)
c = OmegaConf.load(str(files("f5_tts").joinpath("configs/F5TTS_v1_Base.yaml")))
m = load_model(get_class(f"f5_tts.model.{c.model.backbone}"), c.model.arch, ck, mel_spec_type="vocos",
               vocab_file=get("SWivid/Habibi-TTS", "Specialized/MSA/vocab.txt"), device="cuda")
assert {p.dtype for p in m.parameters()} == {torch.float32}
v = load_vocoder("vocos", device="cuda")
r, rt = preprocess_ref_audio_text(ref, open(reft, encoding="utf-8").read().strip())
a = sf.info(r); frames = int(a.frames * 24000 / a.samplerate) // 256
assert frames == 1039, ("reference preprocessing differs from the PC", frames)
json.dump({"gpu": torch.cuda.get_device_name(0), "python": sys.version, "versions": have, "ckpt_sha256": h.hexdigest(),
           "dtype": str(next(m.parameters()).dtype)}, open(f"{out}/_env.json", "w"))
for i, j in enumerate(jobs):
    p = f"{out}/{j['out']}.wav"
    if os.path.exists(p): continue
    t = time.time(); torch.manual_seed(j["seed"]); torch.cuda.manual_seed_all(j["seed"])
    w, sr, _ = infer_process(r, rt, j["text"], m, v, mel_spec_type="vocos", show_info=lambda *a: None, progress=None,
                             nfe_step=32, cfg_strength=2.0, speed=1.0, fix_duration=j["fix_duration"], device="cuda", dialect_id=None)
    sf.write(p + ".tmp", w, sr, format="WAV", subtype="FLOAT"); os.replace(p + ".tmp", p)
    print("DONE", i + 1, len(jobs), j["out"], round(len(w) / sr, 2), round(time.time() - t, 1), flush=True)
print("ALLDONE", len(jobs), flush=True)
