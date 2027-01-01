"""VoiceSelect_v1: seeded draw, run once before any generation. Seed 20261228."""
import json,re,collections,random,csv,hashlib
D='/mnt/project-files/S05_spoken_v3/outputs/test_v1/';V='/root/voice/'
bare=lambda s:re.sub(r'\s+',' ',re.sub('[\u064b-\u0652\u0670\u0640]','',s)).strip()
L=lambda s:len(re.findall('[ء-ي]',s))
used=collections.defaultdict(set)
for x in json.load(open(V+'items.json')): used[x['lecture']].add(int(x['id']))
for f in('mk_all.json','wq_all.json','wq2_all.json'):
    for x in json.load(open(V+f)): used[x['lecture']].add(int(x['id'].split('_')[1]))
R=random.Random(20261228);out=[]
for l in('CHE02','CS03','ENG01','MAT06','PHY02'):
    c=[x for x in json.load(open(D+l+'.en.v3.dub_script.json'))['cues'] if int(x['id']) not in used[l]]
    m=[x for x in c if 20<=L(x['final']['spoken_ar'])<=120];s=[x for x in c if 6<=L(x['final']['spoken_ar'])<20]
    for k,p,n in(('main',m,8),('short',s,2)):
        for x in sorted(R.sample(p,n),key=lambda x:int(x['id'])):
            out.append(dict(uid=f"A_{l}_{int(x['id']):03d}",set='A',kind=k,lecture=l,slot_ms=x['slot_ms'],text=bare(x['final']['spoken_ar'])))
seen=set();F=[]
for r in csv.reader(open('f.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE):
    if r[0] in seen or re.search('[A-Za-z0-9٠-٩]',r[2]) or not 40<=L(r[2])<=120 or len(bare(r[2]))>145: continue
    seen.add(r[0]);F.append(r)
for r in sorted(R.sample(F,20),key=lambda r:int(r[0])):
    out.append(dict(uid=f"B_{int(r[0]):04d}",set='B',kind='fleurs',wav=r[1],gender=r[-1],text=bare(r[2])))
json.dump(out,open('sentences.json','w'),ensure_ascii=False,indent=1)
print(len(F),len(out),sum(L(x['text']) for x in out),hashlib.sha256(open('sentences.json','rb').read()).hexdigest())
for x in out: print(x['uid'],x['kind'],x.get('slot_ms',''),x['text'])
