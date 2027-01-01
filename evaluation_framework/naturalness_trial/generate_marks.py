"""generate.py {silma|habibi} items.json ref.wav out_dir threads. Resumable, seed 0, package defaults."""
import json, sys, os, time, torch, soundfile as sf
kind, items, ref, out, th = sys.argv[1:6]; torch.set_num_threads(int(th)); os.makedirs(out, exist_ok=True)
items = json.load(open(items, encoding="utf-8"))
if kind == "silma":
    from silma_tts.api import SilmaTTS
    m = SilmaTTS(device="cpu")
    R = "وَاعْتَبَرُوهَا فَلْسَفَةً رُوحِيَّةً مُتَكَامِلَةً لِتَحْرِيرِ الْجِسْمِ وَالْفِكْر."
    def go(t):
        w, sr, _ = m.infer(ref, R, t, seed=0, show_info=lambda *a: None); return w, sr
else:
    from importlib.resources import files
    from hydra.utils import get_class
    from omegaconf import OmegaConf
    from huggingface_hub import hf_hub_download as d
    from f5_tts.infer.utils_infer import load_model, load_vocoder, preprocess_ref_audio_text
    from habibi_tts.infer.utils_infer import infer_process
    c = OmegaConf.load(str(files("f5_tts").joinpath("configs/F5TTS_v1_Base.yaml")))
    m = load_model(get_class(f"f5_tts.model.{c.model.backbone}"), c.model.arch, d("SWivid/Habibi-TTS", "Specialized/MSA/model_200000.safetensors"),
                   mel_spec_type="vocos", vocab_file=d("SWivid/Habibi-TTS", "Specialized/MSA/vocab.txt"), device="cpu")
    v = load_vocoder("vocos", device="cpu")
    r, rt = preprocess_ref_audio_text(ref, "واعتبروها فلسفة روحية متكاملة لتحرير الجسم والفكر.")
    def go(t):
        torch.manual_seed(SEED)
        w, sr, _ = infer_process(r, rt, t, m, v, mel_spec_type="vocos", device="cpu", dialect_id=None, speed=SPEED); return w, sr
for i, x in enumerate(items):
    p = f"{out}/{x['lecture']}_{x['id']}.wav"
    if os.path.exists(p): continue
    t = time.time(); SEED = x.get("seed", 0); SPEED = x.get("speed", 1.0); w, sr = go(x["text"]); sf.write(p + ".tmp", w, sr, format="WAV", subtype="FLOAT"); os.replace(p + ".tmp", p)
    print("DONE", i, x["group"], x["letters"], round(len(w) / sr, 2), round(time.time() - t, 1), flush=True)
print("ALLDONE", flush=True)
