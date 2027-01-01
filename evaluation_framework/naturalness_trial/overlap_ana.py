import json,collections,statistics as S
R=json.load(open('overlap.json'))
def auc(p,n): return round(sum((a>b)+.5*(a==b) for a in p for b in n)/max(1,len(p)*len(n)),3)
for src in('habibi','asc'):
    G=collections.defaultdict(list)
    for r in R:
        if r['src']==src: G[(r['k'],r['i'])].append(r)
    for tg in((False,True) if src=='habibi' else (False,)):
        for m in('tan','any'):
            f=lambda r:r['tan'] if m=='tan' else max(r['tan'],r['short'])
            H=[g for g in G.values() if len(g)>1 and (not tg or g[0]['target'])]
            print(src,'targets' if tg else 'all',m,'words',len(H),'changed verdict in any cut',sum(len({f(r)>0 for r in g})>1 for g in H),end=' | ')
            for c in('start-1','start-2','end-1','end-2','sil'):
                q=[(f(g[0]),f(r)) for g in H for r in g[1:] if r['cut']==c];print(c,f"{sum((a>0)!=(b>0) for a,b in q)}/{len(q)}",end=' ')
            print()
    if src=='asc':
        for c in('whole','start-1','start-2','end-1','end-2','sil'):
            q=[r for r in R if r['src']=='asc' and r['cut']==c];g=lambda l,k:[r[k] for r in q if r['lab']==l]
            print(c,'AUC tan/bare',auc(g('tan','tan'),g('bare','tan')),'short/bare',auc(g('short','short'),g('bare','short')),'hits tan',sum(x>0 for x in g('tan','tan')),len(g('tan','tan')),'short',sum(x>0 for x in g('short','short')),len(g('short','short')),'false on bare',sum(max(r['tan'],r['short'])>0 for r in q if r['lab']=='bare'),len(g('bare','tan')))
    # vowelled writing against endings
    q=[r for r in R if r['src']==src];V=sorted({(r['k'],r['cut']):r['vow'] for r in q}.values());print(src,'vowel marks per letter in transcript: quartiles',[round(x,2) for x in S.quantiles(V,n=4)])
    for lo,hi in((0,.15),(.15,.4),(.4,2)):
        z=[max(r['tan'],r['short'])>0 for r in q if lo<=r['vow']<hi];print('   vow',lo,hi,'words',len(z),'ending',sum(z))
