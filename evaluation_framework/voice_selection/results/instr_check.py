"""Amendment 13: same 10 clips per voice measured on the old and on this machine."""
import json,sys
bad=[];o={}
for v in ['KH','RM','VE','F']:
    a=json.load(open(f'cmp/old/m_{v}.json'));b=json.load(open(f'cmp/m_chk{v}.json'));K=sorted(b);assert len(K)==10,(v,len(K))
    m=lambda x,f:100*sum(x[k][f] for k in K)/10
    c=lambda x,f:sum(len(x[k][f]) for k in K)
    r=dict(cer_old=round(m(a,'cer'),4),cer_new=round(m(b,'cer'),4),cer2_old=round(m(a,'cer2'),4),cer2_new=round(m(b,'cer2'),4),lost=[c(a,'lost'),c(b,'lost')],rep=[c(a,'rep'),c(b,'rep')],
           hyp_same=sum(a[k]['hyp']==b[k]['hyp'] for k in K),hyp2_same=sum(a[k]['hyp2']==b[k]['hyp2'] for k in K),diff=[k for k in K if a[k]['hyp']!=b[k]['hyp'] or a[k]['hyp2']!=b[k]['hyp2']])
    r['ok']=abs(r['cer_old']-r['cer_new'])<=.1 and r['lost'][0]==r['lost'][1] and r['rep'][0]==r['rep'][1];o[v]=r
    if not r['ok']: bad.append(v)
json.dump(o,open('cmp/instr_check.json','w'),ensure_ascii=False,indent=1);print(json.dumps(o,ensure_ascii=False,indent=1));print('CHECK','PASS' if not bad else 'FAIL '+' '.join(bad));sys.exit(bool(bad))
