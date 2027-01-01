"""gen_kx.py : arm K-X of VoiceSelect_v1 (amendment 12). Notebook call: do_sample=False, speed 1.0, one sentence per call, Khaled's whole recording as reference. Deterministic, so one clip per sentence."""
import json,os,time,torch,soundfile as sf
from TTS.api import TTS
torch.set_num_threads(4);V="/mnt/project-files/evaluation_framework/";S=json.load(open(V+"voice_selection/data/sentences.json"));M=os.path.abspath("m_xtts");O="cmp/out/KX/s0";os.makedirs(O,exist_ok=True)
R=V+"xtts_lecturer_trial/andrew_002/xtts_khaled/khaled_reference_24k.wav";t=TTS(model_path=M,config_path=M+"/config.json").to("cpu")
for x in S:
    p=f"{O}/{x['uid']}.wav"
    if os.path.exists(p): continue
    a=time.time();torch.manual_seed(0)
    try: t.tts_to_file(text=x["text"],speaker_wav=R,language="ar",file_path=p,speed=1.0,do_sample=False);r=dict(uid=x["uid"],dur=round(sf.info(p).duration,3),sec=round(time.time()-a,1))
    except Exception as e: r=dict(uid=x["uid"],failed=repr(e))
    open("cmp/out/kx_log.jsonl","a").write(json.dumps(r)+"\n");print("DONE",r,flush=True)
print("ALLDONE",flush=True)
