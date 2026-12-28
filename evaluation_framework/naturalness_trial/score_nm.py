"""Endings of every word, read from NAMAA Tashkeel-3-Nano locked to our letters. score_nm.py out.json items.json=dir ..."""
import sys,os,json,re
sys.path.insert(0,'/root/voice/nm');os.chdir('/root/voice')
import torch,tashkeel3_infer as T
t=T.Tashkeel3('nm/model',base='none');torch.set_num_threads(2);o=sys.argv[1];sh,sn=map(int,sys.argv[2].split('/'));R=json.load(open(o)) if os.path.exists(o) else {}
J=[(x,d) for a in sys.argv[3:] for f,d in [a.split('=')] for x in json.load(open(f))]
for n,(x,d) in enumerate(J):
    k=f"{x['lecture']}_{x['id']}"
    if n%sn!=sh or k in R or not os.path.exists(f'{d}/{k}.wav'): continue
    w=[re.sub('[^\u0621-\u064a]','',re.sub('[\u064b-\u0652]','',q)) for q in x['text'].split()];w=[q for q in w if q]
    with torch.inference_mode(): inp,_=t._inputs(T.load(f'{d}/{k}.wav'),True);y=t._locked(inp,' '.join(w),False)
    R[k]=dict(w=w,y=y,target=x['target_idx']);json.dump(R,open(o,'w'),ensure_ascii=False)
print('done',len(R))
