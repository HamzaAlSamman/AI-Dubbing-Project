"""gen_dl.py minutes : arm DL of VoiceSelect_v1 (amendment 11). Designed timbre + lecturer's style, IndexTTS-2.5, text verbatim and unmarked, seeds 0 and 1, no retake, no selection. Resumable."""
import json,os,sys,torch,time,random,numpy as np,soundfile as sf
sys.path.insert(0,"idx_src")
from indextts.infer_v2_5 import IndexTTS2
torch.set_num_threads(4);T0=time.time();L=float(sys.argv[1])*60
S=json.load(open("/mnt/project-files/evaluation_framework/voice_selection/data/sentences.json"));O="cmp/out/DL"
m=IndexTTS2(cfg_path="m_idx/config.yaml",model_dir="m_idx",device="cpu",use_bf16=False)
for sd in(0,1):
    os.makedirs(f"{O}/s{sd}",exist_ok=True)
    for x in S:
        f=f"{O}/s{sd}/{x['uid']}.wav"
        if os.path.exists(f): continue
        if time.time()-T0>L: print("PAUSED",flush=True);sys.exit()
        t=time.time();torch.manual_seed(sd);random.seed(sd);np.random.seed(sd)
        try:
            m.infer(spk_audio_prompt="refs/designed.wav",text=x["text"],output_path=f+".tmp.wav",lang="AR",duration_factor=1.0,emo_audio_prompt="refs/andrew_style.wav",emo_alpha=1.0);os.rename(f+".tmp.wav",f)
            r=dict(uid=x["uid"],seed=sd,dur=round(sf.info(f).duration,3),sec=round(time.time()-t,1))
        except Exception as e: r=dict(uid=x["uid"],seed=sd,failed=repr(e))
        open("cmp/out/dl_log.jsonl","a").write(json.dumps(r)+"\n");print("DONE",r,flush=True)
print("ALLDONE",flush=True)
