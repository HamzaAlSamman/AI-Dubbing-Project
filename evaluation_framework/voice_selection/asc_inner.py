import json,torch,librosa,random,re
from transformers import Wav2Vec2ForCTC,Wav2Vec2Processor
from inner import judge
torch.set_num_threads(4)
T=dict(zip("'|>&<}AbptvjHxd*rzs$SDTZEgfqklmnhwYyFNKaui~o{","ءآأؤإئابةتثجحخدذرزسشصضطظعغفقكلمنهوىيًٌٍَُِّْا"))
def ar(b):
    ws=[]
    for w in b.replace(' - ',' ').split():
        a=''.join(T.get(c,'') for c in w)
        if re.match('[ء-ي][ّْ]|[لنم][^\u064b-\u0652]',a) : a='ا'+a
        ws.append(a)
    return ' '.join(ws)
M="jonatasgrosman/wav2vec2-large-xlsr-53-arabic";P=Wav2Vec2Processor.from_pretrained(M);m=Wav2Vec2ForCTC.from_pretrained(M).eval()
r=[]
for x in json.load(open('../asc_items.json')):
    a,_=librosa.load(x['path'],sr=16000)
    with torch.inference_mode(): i=m(P(a,sampling_rate=16000,return_tensors='pt').input_values).logits.argmax(-1)
    h=P.batch_decode(i)[0];o,b=judge(ar(x['bw']),h);r.append((len(o),len(b)));
    if len(r)<4:print(ar(x['bw']),'|',h,'|',b)
O=sum(a for a,_ in r);B=sum(b for _,b in r);bs=[]
for _ in range(5000):
    s=random.choices(r,k=len(r));bs.append(sum(b for _,b in s)/sum(a+b for a,b in s))
bs.sort();print('judged',O+B,'wrong',B,B/(O+B),bs[125],bs[4875],'words',sum(len(x['bw'].split()) for x in json.load(open('../asc_items.json'))))
