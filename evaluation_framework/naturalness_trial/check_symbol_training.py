import json,struct,urllib.request,numpy as np,glob
from huggingface_hub import hf_hub_download as d
def emb(repo,f):
    u=f"https://huggingface.co/{repo}/resolve/main/{f}";g=lambda a,b:urllib.request.urlopen(urllib.request.Request(u,headers={"Range":f"bytes={a}-{b}"})).read()
    n=struct.unpack('<Q',g(0,7))[0];h=json.loads(g(8,7+n));k=[q for q in h if 'text_embed.text_embed.weight' in q][0];a,b=h[k]['data_offsets'];x=np.frombuffer(g(8+n+a,7+n+b),dtype=np.float32 if h[k]['dtype']=='F32' else np.float16).reshape(h[k]['shape']);return x.astype(np.float64)
b=emb("SWivid/F5-TTS","F5TTS_v1_Base/model_1250000.safetensors");bv=open(glob.glob('habibi/lib/python3.11/site-packages/f5_tts/infer/examples/vocab.txt')[0],encoding='utf-8').read().split('\n')
for m in("Specialized/MSA","Unified"):
    x=emb("SWivid/Habibi-TTS",f"{m}/model_200000.safetensors");v=open(d("SWivid/Habibi-TTS",f"{m}/vocab.txt"),encoding='utf-8').read().split('\n')
    n=min(len(b),len(x),len(bv)-1);print(m,x.shape,b.shape,'vocab prefix same',v[:n]==bv[:n])
    B=b[1:n];X=x[1:n];s=(B*X).sum(1)/(B*B).sum(1);sc=np.median(s);e=np.sqrt(((X-sc*B)**2).mean(1))
    print(' scale',round(sc,3),'median',e.__class__ and round(np.median(e),5),{c:round(float(e[v.index(c)]),5) for c in ['\u064e','\u064f','\u0650','\u0652','.',',','?'] if c in v[:n-1]},'in vocab',{hex(ord(c)):(c in v) for c in '\u0651\u064b\u064c\u064d،؟'})
