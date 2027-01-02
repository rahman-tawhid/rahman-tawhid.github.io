"""How often does a judge still spend reasoning tokens with the budget set to zero? One extra call per reference solution."""
import json,subprocess,os,collections
from judge import *
from concurrent.futures import ThreadPoolExecutor
P=json.load(open('pairs.json'))
def f(a):
    j,p=a
    r=subprocess.run(['claude','-p','--model',j,'--system-prompt',SINGLE,'--tools','','--strict-mcp-config','--setting-sources','','--no-session-persistence','--output-format','json'],input=prompt(p,'single','good'),capture_output=True,text=True,env={**os.environ,'MAX_THINKING_TOKENS':'0'},cwd='/tmp/jt')
    d=json.loads(r.stdout); return j,d['usage']['output_tokens'],len(d['result'])
if __name__=='__main__':
    c=collections.Counter(); n=collections.Counter()
    with ThreadPoolExecutor(12) as e:
        for j,k,l in e.map(f,[(j,p) for j in JUDGES for p in P[::2]]): n[j]+=1; c[j]+=k>20 and l<20
    out={j:[c[j],n[j]] for j in n}; json.dump(out,open('thinking.json','w')); print(out)
