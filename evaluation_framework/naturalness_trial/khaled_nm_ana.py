import json,re,random,glob,collections
R={};[R.update(json.load(open(f))) for f in glob.glob('ov[01].json')]
W={f"{x['id']}_s{x['seed']}":x for x in json.load(open('clips/words.json'))['clips']}
def end(w):
    m=re.search('[\u064b-\u0652]*$',w).group(0)
    if re.search('[\u064b\u064c\u064d]',w[-3:]): return 'tan'
    return 'short' if re.search('[\u064e\u064f\u0650]',m) else 'bare'
def verd(r):
    G=collections.defaultdict(dict);bad=0
    for n,s,e,y in r['cuts']:
        q=y.split()
        if len(q)!=e-s: bad+=1;continue
        for i in range(s,e-1): G[i][n]=end(q[i-s])
    return G,bad
for sd in '012':
    N=a=b=tn=ta=tb=bad=0
    for k,r in R.items():
        if k[-1]!=sd: continue
        G,q=verd(r);bad+=q
        for i,g in G.items():
            if len(g)<2 or 'whole' not in g: continue
            x=len({v=='tan' for v in g.values()})>1;y=len({v!='bare' for v in g.values()})>1;N+=1;a+=x;b+=y
            if i in r['target']: tn+=1;ta+=x;tb+=y
    print('seed',sd,'clips',sum(k[-1]==sd for k in R),'words',N,'tan changed',a,'any changed',b,'%.1f%%'%(100*b/max(N,1)),'targets',tn,ta,tb,'bad cuts',bad)
C=sorted({k[:-3] for k in R if all(f'{k[:-3]}_s{s}' in R for s in '012')})
def whole(k,m,idx=None):
    G,_=verd(R[k]);t=R[k]['target'] if idx is None else idx;return sum((G[i].get('whole')=='tan') if m=='tan' else G[i].get('whole','bare')!='bare' for i in t if i in G)
def other(k,m):
    G,_=verd(R[k]);n=0
    for i in R[k]['target']:
        v=[z for c,z in G[i].items() if c!='whole'];n+=sum((z=='tan') if m=='tan' else z!='bare' for z in v)*2>len(v)
    return n
def pick(c):
    K=[f'{c}_s{s}' for s in '012'];g=[k for k in K if not W[k]['missing']] or K;m=max(W[k]['exact_whisper'] for k in g);g=[k for k in g if W[k]['exact_whisper']==m]
    return min(g,key=lambda k:(whole(k,'any',range(len(R[k]['w'])-1)),k))
if len(C)==18:
    A={'s0':{c:f'{c}_s0' for c in C},'s1':{c:f'{c}_s1' for c in C},'s2':{c:f'{c}_s2' for c in C},'pick':{c:pick(c) for c in C}};T=sum(len(R[A['s0'][c]]['target']) for c in C)
    for n,d in A.items(): print(n,'targets',T,'whole tan/any',*[sum(whole(k,m) for k in d.values()) for m in('tan','any')],'other tan/any',*[sum(other(k,m) for k in d.values()) for m in('tan','any')],'missing',sum(len(W[k]['missing']) for k in d.values()),'exact W/w2v',*[sum(W[k][e] for k in d.values()) for e in('exact_whisper','exact_w2v')],'of',sum(W[k]['words'] for k in d.values()))
    print({c:k[-1] for c,k in A['pick'].items()});random.seed(0)
    for nm,f in(('whole',whole),('independent',other)):
        for m in('tan','any'):
            D={c:(f(A['pick'][c],m)-f(A['s0'][c],m),len(R[A['s0'][c]]['target'])) for c in C};g=lambda I:100*sum(D[c][0] for c in I)/sum(D[c][1] for c in I);z=sorted(g(random.choices(C,k=18)) for _ in range(5000));print(nm,m,'pick-s0 %.1f [%.1f, %.1f]'%(g(C),z[125],z[4874]))
    print('always any',sum(all(verd(R[f'{c}_s{s}'])[0][i].get('whole','bare')!='bare' for s in '012') for c in C for i in R[f'{c}_s0']['target']))
    for c in C: print(c,[R[f'{c}_s{s}']['cuts'][0][3] for s in '012'],[W[f'{c}_s{s}']['missing'] for s in '012'])
