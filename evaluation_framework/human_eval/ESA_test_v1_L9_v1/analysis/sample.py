"""Draw the 150-sentence sample for the human ESA evaluation of L9 on test_v1.
Never reads a translation to decide anything: only English text, position and lecture split."""
import json,re,random,hashlib,sys
from pathlib import Path
SRC=Path(sys.argv[1]); MAN=json.load(open(sys.argv[2],encoding='utf-8')); OUT=Path(sys.argv[3])
SEED=20261229; N=150; PER=10; MINW,MAXW=8,45; CTX=20
items={i['id']:i for i in MAN['items'] if i['split']=='test'}
END=re.compile(r'[.?!]["\')\]]*$')
w=lambda s:len(s.split())
pool={}; cues={}; sha={}
for lec in sorted(items):
    f=SRC/f'{lec}.en.v3.dub_script.json'; b=f.read_bytes(); sha[lec]=hashlib.sha256(b).hexdigest()
    cues[lec]=C=json.loads(b)['cues']; units=[]; cur=[]
    for k,c in enumerate(C):
        cur.append(k)
        if END.search(c['en'].strip()): units.append(cur); cur=[]
    pool[lec]=[u for u in units if MINW<=sum(w(C[k]['en']) for k in u)<=MAXW]
alloc={l:min(PER,len(pool[l])) for l in pool}
while sum(alloc.values())<N:                       # short lectures: give the rest to the largest leftovers
    l=max(sorted(pool),key=lambda l:(len(pool[l])-alloc[l])/ (1+(alloc[l]-PER)*1000 if alloc[l]>=PER else 1)); alloc[l]+=1
rng=random.Random(SEED); out=[]
join=lambda C,ks,f:' '.join(C[k][f].strip() for k in ks)
for l in sorted(pool):
    C=cues[l]
    for u in sorted(rng.sample(pool[l],alloc[l])):
        a,b=u[0],u[-1]; pre=[];k=a-1
        while k>=0 and w(join(C,pre,'en'))<CTX: pre.insert(0,k);k-=1
        post=[];k=b+1
        while k<len(C) and w(join(C,post,'en'))<CTX: post.append(k);k+=1
        out.append(dict(id=f'{l}_c{C[a]["id"]:03d}',lec=l,en=join(C,u,'en'),ar=join(C,u,'dub_ar'),
            pre_en=join(C,pre,'en'),pre_ar=join(C,pre,'dub_ar'),post_en=join(C,post,'en'),post_ar=join(C,post,'dub_ar')))
lect={l:dict(domain=i['domain'],course=i['course'],title=i['lecture_title'],speaker=i['speaker'],page=i['source_page'],license=i['license'],pool=len(pool[l]),n=alloc[l],sha256=sha[l]) for l,i in sorted(items.items())}
OUT.write_text(json.dumps(dict(study='ESA_test_v1_L9_v1',seed=SEED,lectures=lect,items=out),ensure_ascii=False,indent=0),encoding='utf-8')
print(len(out),alloc,{l:len(p) for l,p in pool.items()},OUT.stat().st_size,sum(w(x['en']) for x in out))
