"""Same cuts as overlap_test.py, endings read from NAMAA Tashkeel-3-Nano locked to our letters."""
import json,sys,os,re,unicodedata
sys.path.insert(0,'/root/voice');sys.path.insert(0,'/root/voice/nm');os.chdir('/root/voice')
import torch;src=open('overlap_test.py').read()
exec(src[:src.index('R=[]')]);from tashkeel3_infer import Tashkeel3,strip
sh,sn=int(sys.argv[1]),int(sys.argv[2]);t=Tashkeel3('nm/model',base='none');torch.set_num_threads(2);f=f'nm_overlap{sh}.json';R=json.load(open(f)) if os.path.exists(f) else {}
full={x['path']:x for x in json.load(open('asc_items.json'))}
for n_,(s_,p,w,lab,tg,k) in enumerate(items):
    if n_%sn!=sh or k in R: continue
    try: a=audio(p);L=lp(a);b=bounds(L,w,len(a))
    except Exception as e: print('skip',k,e);continue
    n=len(w);cuts=[('whole',0,n,a)];mid=lambda i:int((b[i-1][1]+b[i][0])/2)
    for d in(1,2):
        if n-d>=3: cuts+=[(f'start-{d}',d,n,a[mid(d):]),(f'end-{d}',0,n-d,a[:mid(n-d)])]
    cuts.append(('sil',0,n,torch.cat([torch.zeros(4800),a])));o=[]
    for name,s,e,x in cuts:
        with torch.inference_mode(): inp,_=t._inputs(x.numpy(),True);y=t._locked(inp,' '.join(w[s:e]),False)
        o.append([name,s,e,y])
    R[k]=dict(src=s_,w=w,lab=lab,target=tg,cuts=o);json.dump(R,open(f,'w'),ensure_ascii=False)
print('done')
