"""Overlap test for NAMAA locked: verdict per word (tanween / any ending) in every cut; last word of a cut is excluded (stop)."""
import json,re,collections
R={}
for s in(0,1):R.update(json.load(open(f'nm_overlap{s}.json')))
def end(w,b):
    """'tan','short','bare' from the marks after the last letter; None for final long vowels / ta-marbuta kept as letters"""
    m=re.search('[\u064b-\u0652]*$',w).group(0)
    if re.search('[\u064b\u064c\u064d]',w[-3:]): return 'tan'
    return 'short' if re.search('[\u064e\u064f\u0650]',m) else 'bare'
for src in('habibi','asc'):
    N=0;ch=collections.Counter();per=collections.defaultdict(lambda:[0,0,0]);acc=collections.Counter();tt=[0,0,0]
    for k,r in R.items():
        if r['src']!=src: continue
        G=collections.defaultdict(dict);bad=0
        for n,s,e,y in r['cuts']:
            q=y.split()
            if len(q)!=e-s: bad+=1;continue
            for i in range(s,e-1): G[i][n]=end(q[i-s],r['w'][i])
        for i,g in G.items():
            if str(i) not in r['lab'] or 'whole' not in g: continue
            l=r['lab'][str(i)]
            if l: acc[(l,g['whole'])]+=1
            if len(g)<2: continue
            N+=1;a=len({v=='tan' for v in g.values()})>1;b=len({v!='bare' for v in g.values()})>1;ch['tan']+=a;ch['any']+=b
            if i in r['target']: tt[0]+=1;tt[1]+=a;tt[2]+=b
            for n,v in g.items():
                if n!='whole': per[n][0]+=1;per[n][1]+=(v=='tan')!=(g['whole']=='tan');per[n][2]+=(v!='bare')!=(g['whole']!='bare')
        if bad: ch['skipped cuts']+=bad
    print(src,'clips',sum(r['src']==src for r in R.values()),'words',N,dict(ch),'targets n/tan/any',tt,{n:v for n,v in per.items()});print('  label -> verdict',dict(acc))
