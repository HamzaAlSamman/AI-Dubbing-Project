"""describe.py : reported-only measures of amendment 15, set A. Written before any total was computed. Needs cmp/ana/m_<V>.json and clips in cmp/lis/clips/<V>/s{0,1}/uid.wav"""
import json,os,numpy as np,librosa,torch
from speechbrain.inference.speaker import EncoderClassifier
torch.set_num_threads(4);D='/home/user/trial/cmp/';V=['KH','KX','RM','VE','F','DL'];S=[x for x in json.load(open(D+'lis/sentences.json')) if x['set']=='A']
E=EncoderClassifier.from_hparams(source=D+'ecapa_dl',savedir=D+'ecapa',run_opts={'device':'cpu'});O=D+'ana/describe.json';R=json.load(open(O)) if os.path.exists(O) else {}
for v in V:
    if v in R: continue
    M=json.load(open(D+f'ana/m_{v}.json'));f0=[];em=[];sd=(0,) if v=='KX' else (0,1);r=[]
    for x in S:
        for s in sd:
            k=f"{x['uid']}/s{s}"
            if k not in M: continue
            q=M[k];r.append(q);a,_=librosa.load(D+f'lis/clips/{v}/{"s%d"%s}/{x["uid"]}.wav',sr=16000);a=np.nan_to_num(a)
            f=librosa.pyin(a,fmin=60,fmax=400,sr=16000)[0];f=f[~np.isnan(f)]
            if len(f)>10: f0.append(12*np.log2(np.median(f)))
            if q['speech']>2:
                with torch.inference_mode(): e=E.encode_batch(torch.tensor(a)[None])[0,0].numpy()
                em.append(e/np.linalg.norm(e))
    em=np.array(em);t=em.sum(0);sim=[float(e@(t-e)/np.linalg.norm(t-e)) for e in em]
    d=[abs(M[f"{x['uid']}/s0"]['cer']-M[f"{x['uid']}/s1"]['cer']) for x in S if v!='KX' and f"{x['uid']}/s0" in M and f"{x['uid']}/s1" in M]
    B=[q for k,q in M.items() if q['set']=='B' and int(k[-1]) in sd]
    R[v]=dict(clips=len(r),rate=sum(q['letters'] for q in r)/sum(q['speech'] for q in r),pause_over_half=100*np.mean([q['pause']>.5 for q in r]),ends_before_80=100*np.mean([q['speech']<.8*q['slot'] for q in r]),cer2=100*np.mean([q['cer2'] for q in r]),
        f0_sd_semitones=float(np.std(f0,ddof=1)),f0_median_hz=float(2**(np.median(f0)/12)),speaker_sim=float(np.mean(sim)),n_sim=len(sim),seed_cer_gap=100*np.mean(d) if d else None,setB_cer=100*np.mean([q['cer'] for q in B]),setB_lost_rep=sum(len(q['lost'])+len(q['rep']) for q in B))
    json.dump(R,open(O,'w'),indent=1);print(v,R[v],flush=True)
