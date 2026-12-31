"""The certificate: run each task's unit tests on both versions, one process each, and time it."""
import json,time,sys
from build_pairs import run
D={d['task_id']:d for d in map(json.loads,open('HumanEval.jsonl'))}; P=json.load(open('pairs.json')); ok=0; t0=time.time(); T=[]
for p in P:
    r=[]
    for k in('good','bad'):
        t=time.time(); x=run(p['spec']+'\n'+p[k],D[p['id']]['test'],p['entry']); T.append(time.time()-t); r.append(x is not None and x[0]==x[1])
    ok+=r==[True,False]
json.dump(dict(decided=ok,pairs=len(P),runs=len(T),median_ms=round(sorted(T)[len(T)//2]*1000)),open('certify.json','w')); print(ok,'of',len(P),'pairs decided correctly;',round(time.time()-t0,1),'s for',len(T),'runs; median',round(sorted(T)[len(T)//2]*1000),'ms')
