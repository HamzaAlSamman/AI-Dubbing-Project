"""ends.py VOICE ... : is the LAST word of each target clip read without a vowel or nunation? NAMAA Tashkeel-3-Nano locked to our letters.
Stability: same verdict when the first 1 or 2 words are cut, or 0.3 s of silence is added in front. ASC = natural recordings, final words labelled bare."""
import json,sys,os,re
sys.path[:0]=['/root/voice','/root/voice/nm'];os.chdir('/root/voice')
import torch;src=open('overlap_test.py').read();exec(src[:src.index('items=[]')])
from tashkeel3_infer import Tashkeel3
t=Tashkeel3('nm/model',base='none');torch.set_num_threads(4)
cl=lambda s:[q for q in (re.sub('[^\u0621-\u064a]','',re.sub('[\u064b-\u0652]','',q)) for q in s.split()) if q]
S={x['uid']:x for x in json.load(open('vs/sentences.json'))};TG=json.load(open('vs/ending_targets.json'))
def end(w):
    if re.search('[\u064b\u064c\u064d]',w[-3:]): return 'tan'
    return 'short' if re.search('[\u064e\u064f\u0650]',re.search('[\u064b-\u0652]*$',w).group(0)) else 'bare'
for v in sys.argv[1:]:
    if v=='ASC':
        J=[]
        for x in json.load(open('asc_items.json')):
            q=[z for z in x['bw'].replace('sil','-').split() if z!='-'];w=[]
            for z in q:
                a=''.join(B.get(c,'') for c in z);w.append(re.sub('[\u064b-\u0652]','',('ا'+a) if z[0]=='l' and z[1:2] not in 'aiuo~' else a))
            if not re.search(r'(an|un|in|a|u|i|A|iy|uw|Y)$',q[-1]): J.append((x['path'],x['path'],w))
    else: J=[(f'{u}/s{s}',f'vs/clips/{v}/s{s}/{u}.wav',cl(S[u]['text'])) for s in(0,1) for u in TG]
    f=f'vs/e_{v}.json';R=json.load(open(f)) if os.path.exists(f) else {}
    for k,p,w in J:
        if k in R or not os.path.exists(p): continue
        a=audio(p);n=len(w);cuts=[('whole',0,a),('sil',0,torch.cat([torch.zeros(4800),a]))]
        try:
            b=bounds(lp(a),w,len(a))
            for d in(1,2):
                if n-d>=2: cuts.append((f'start-{d}',d,a[int((b[d-1][1]+b[d][0])/2):]))
        except Exception as e: print('no cuts',k,e)
        o=[]
        for name,s,x in cuts:
            with torch.inference_mode(): i,_=t._inputs(x.numpy(),True);y=t._locked(i,' '.join(w[s:]),False)
            o.append([name,end(y.split()[-1]),y])
        R[k]=o;json.dump(R,open(f,'w'),ensure_ascii=False)
    q=R.values();print(v,'clips',len(R),'ended bare',sum(o[0][1]=='bare' for o in q),'verdict changed',sum(len({(c[1]!='bare') for c in o})>1 for o in q),flush=True)
