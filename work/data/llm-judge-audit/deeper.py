"""Extra analysis: fixed against random error, polling, unanimity, panels, order bias against noise, fault type, cost break-even."""
import json,itertools,collections,random
from math import comb
from audit import V,P,PROVEN,mean,O,truth
J=[('claude-haiku-4-5','Haiku 4.5'),('claude-haiku-5-5','Haiku 5.5'),('claude-sonnet-5-6','Sonnet 5.6')]
clean=[i for i in P if i not in PROVEN]; out={}
def wrong(j,i,s): return [v==('FAIL' if s=='good' else 'PASS') for v in V[j,'single',i,s]]
items=[(i,s) for s in('good','bad') for i in clean]
def binmaj(p,k): return sum(comb(k,m)*p**m*(1-p)**(k-m) for m in range(k//2+1,k+1))
for j,n in J:
    W={x:wrong(j,*x) for x in items}; p={x:mean(w) for x,w in W.items()}; e=mean(list(p.values()))
    # exact majority over every k-subset of the five observed verdicts
    sub=lambda k: mean([mean([sum(c)*2>k for c in itertools.combinations(w,k)]) for w in W.values()])
    d={'err':e,'obs':{k:1-sub(k) for k in(1,3,5)},'indep':{k:1-binmaj(e,k) for k in(1,3,5,7,9)}}
    # same-item verdict pairs: chance that both are wrong, less e^2, over e(1-e) = share of error variance that belongs to the item
    both=mean([mean([a and b for a,b in itertools.combinations(w,2)]) for w in W.values()]); d['icc']=(both-e*e)/(e*(1-e)); d['again']=both/e
    un=[x for x in items if p[x] in(0,1)]; sp=[x for x in items if x not in un]
    d['unan_n']=len(un); d['unan_right']=mean([p[x]==0 for x in un]); d['split_n']=len(sp); d['split_right']=mean([1-p[x] for x in sp])
    F=[x for x in items if not any(v is False for v in [True]) or True]
    uf=[x for x in un if (x[1]=='good')==(p[x]==1)]; d['unan_fail_n']=len(uf); d['unan_fail_right']=mean([p[x]==0 for x in uf])
    up=[x for x in un if x not in uf]; d['unan_pass_n']=len(up); d['unan_pass_right']=mean([p[x]==0 for x in up])
    # order
    R=[]
    for i in clean:
        a,b=[mean([v==truth[o] for v in V[j,'plain',i,o]]) for o in O]; R.append((a,b))
    d['order']=dict(flip=mean([a*(1-b)+b*(1-a) for a,b in R]),both_wrong=mean([(1-a)*(1-b) for a,b in R]),acc=mean([(a+b)/2 for a,b in R]),
      right_when_first=mean([a for a,b in R]),right_when_second=mean([b for a,b in R]),
      noise=mean([mean([mean([x!=y for x,y in itertools.combinations([v==truth[o] for v in V[j,'plain',i,o]],2)]) for o in O]) for i in clean]),  # over distinct pairs of calls
     locked_first=sum(a==1 and b==0 for a,b in R),locked_second=sum(a==0 and b==1 for a,b in R))
    # fault kind, subtlety, length
    k=collections.defaultdict(list); 
    for i in clean: k[P[i]['kind']].append(mean(wrong(j,i,'bad')))
    d['kind']={a:(len(b),round(mean(b),3)) for a,b in k.items()}
    L=sorted(clean,key=lambda i:len(P[i]['good'].strip().splitlines())); t=len(L)//3
    d['len']=[(len(P[g[0]]['good'].strip().splitlines()),len(P[g[-1]]['good'].strip().splitlines()),round(mean([mean(wrong(j,i,'good')) for i in g]),3)) for g in (L[:t],L[t:2*t],L[2*t:])]
    fr=mean([p[i,'good'] for i in clean]); fa=mean([p[i,'bad'] for i in clean]); d['fr'],d['fa']=fr,fa
    d['break_even']={q:q*fr/((1-q)*(1-fa)) for q in(.5,.8,.9,.95,.99)}
    d['prec_fail']={q:(1-q)*(1-fa)/((1-q)*(1-fa)+q*fr) for q in(.5,.9,.99)}
    out[n]=d
# panel of three vendor-mates, first verdict each, and overlap of fixed errors
W={n:{x:wrong(j,*x) for x in items} for j,n in J}
out['panel']=mean([mean([a+b+c<2 for a in W['Haiku 4.5'][x] for b in W['Haiku 5.5'][x] for c in W['Sonnet 5.6'][x]]) for x in items])
g=lambda n:{x for x in items if all(W[n][x])}
out['fixed']={n:len(g(n)) for _,n in J}; out['fixed_overlap_h']=len(g('Haiku 4.5')&g('Haiku 5.5'))
if __name__=='__main__':
    json.dump(out,open('deeper.json','w'),indent=1,default=str); print(json.dumps(out,indent=1))
