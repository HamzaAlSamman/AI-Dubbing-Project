"""Unlabelled listening set (PROTOCOL.md section 7): 6 main cues, seed-0 clips, voices recoded per sentence, plus 1 repeated sentence."""
import json,random,hashlib,os,subprocess,numpy as np,librosa,soundfile as sf
import pyloudnorm as pyln
D='/root/voice/vs/';O=D+'listen/';os.makedirs(O,exist_ok=True);V=['KH','KX','RM','VE','F'];R=random.Random(20261228)
S=[x for x in json.load(open(D+'sentences.json')) if x['kind']=='main'];pick=[]
for l in sorted({x['lecture'] for x in S}): pick.append(R.choice([x for x in S if x['lecture']==l]))
pick.append(R.choice([x for x in S if x not in pick]));R.shuffle(pick);seq=pick+[pick[R.randrange(0,3)]];key=[]
sec=random.SystemRandom()   # codes must not be reproducible from the public seed
for n,x in enumerate(seq,1):
    v=V[:];sec.shuffle(v);row={}
    for i,q in enumerate(v,1):
        a,_=librosa.load(f"{D}clips/{q}/s0/{x['uid']}.wav",sr=24000);a=np.nan_to_num(a);db=librosa.amplitude_to_db(librosa.feature.rms(y=a,frame_length=480,hop_length=240)[0],ref=np.max)
        k=np.where(db>-40)[0];a=a[max(0,k[0]*240-1440):k[-1]*240+240+1440];b=np.pad(a,(0,max(0,int(24000*.5)-len(a))))
        a=a*10**((-23-pyln.Meter(24000).integrated_loudness(b))/20);p=abs(a).max();row[i]=q
        if p>.98: print('peak',n,i,round(p,2))
        sf.write(f'{O}{n}_{i}.wav',np.clip(a,-1,1),24000)
    key.append(dict(n=n,uid=x['uid'],text=x['text'],repeat=n==7,codes=row))
s=json.dumps(dict(salt=os.urandom(16).hex(),key=key),ensure_ascii=False,indent=1);open(D+'listen_key.json','w').write(s);print('SHA-256 of key',hashlib.sha256(s.encode()).hexdigest())
