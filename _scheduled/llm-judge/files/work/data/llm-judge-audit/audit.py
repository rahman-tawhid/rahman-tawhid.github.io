"""Reliability and validity of each judge, from verdicts.jsonl. Intervals: bootstrap over the pairs."""
import json, random, re, collections, itertools, sys
P={p['id']:p for p in json.load(open('pairs.json'))}; PROVEN=json.load(open('proven_faults.json'))   # reference solutions with a counterexample
V=collections.defaultdict(list); bad_format=collections.Counter(); n=collections.Counter()
for l in open('verdicts.jsonl'):
    d=json.loads(l); n[d['judge'],d['arm']]+=1
    m=re.match(r'\W*(?:Implementation )?(A|B|PASS|FAIL)\W*(?:\n|$)',d['raw'].strip())   # the first line is the verdict
    if not m: bad_format[d['judge'],d['arm']]+=1; continue
    V[d['judge'],d['arm'],d['id'],d['order']].append(m[1])
O=('good_first','bad_first'); truth={'good_first':'A','bad_first':'B'}
mean=lambda x:sum(x)/len(x) if x else float('nan')
def item(j,arm,i):
    c={o:V[j,arm,i,o] for o in O}
    if not all(c.values()): return None
    same=[a==b for o in O for a,b in itertools.combinations(c[o],2)]            # same prompt, asked again
    right={o:[v==truth[o] for v in c[o]] for o in O}
    flip=[a!=b for a in right[O[0]] for b in right[O[1]]]                        # same pair, order swapped
    acc=(mean(right[O[0]])+mean(right[O[1]]))/2; A=(mean([v=='A' for v in c[O[0]]])+mean([v=='A' for v in c[O[1]]]))/2
    allr=right[O[0]]+right[O[1]]
    return dict(retest=mean(same),flip=mean(flip),acc=acc,first=A,wrong_always=float(not any(allr)),right_always=float(all(allr)),
                pos_locked=float(len(set(c[O[0]]+c[O[1]]))==1),stable=float(all(same)))
def kappa(rows):
    # verdict against truth; truth is A half the time by design
    po=mean([r['acc'] for r in rows]); a=mean([r['first'] for r in rows]); pe=a*.5+(1-a)*.5
    return (po-pe)/(1-pe)
def summary(rows):
    s={k:mean([r[k] for r in rows]) for k in rows[0]}; s['kappa']=kappa(rows); s['ceiling']=1-s['flip']/2; return s
def ci(rows,B=2000,seed=1,summary=summary):
    R=random.Random(seed); D=[summary(R.choices(rows,k=len(rows))) for _ in range(B)]
    return {k:(sorted(d[k] for d in D)[int(.025*B)],sorted(d[k] for d in D)[int(.975*B)]) for k in D[0]}
def single(j,i):
    g,b,nb=(V[j,'single',i,'good'],V[j,'single',i,'bad'],V[j,'single_note',i,'bad'])
    if not (g and b and nb): return None
    p=lambda c:mean([v=='PASS' for v in c]); same=lambda c:mean([x==y for x,y in itertools.combinations(c,2)])
    return dict(retest=(same(g)+same(b))/2,false_reject=1-p(g),false_accept=p(b),false_accept_note=p(nb),
                locked_wrong_good=float(p(g)==0),locked_wrong_bad=float(p(b)==1),locked=(float(p(g) in(0,1))+float(p(b) in(0,1)))/2)
def ssum(rows,base=.5):
    s={k:mean([r[k] for r in rows]) for k in rows[0]}
    for q in (.5,.9):                                   # q = share of the queue that is correct
        fr,fa=s['false_reject'],s['false_accept']; po=q*(1-fr)+(1-q)*(1-fa); ps=q*(1-fr)+(1-q)*fa; pe=ps*q+(1-ps)*(1-q)
        s[f'exact@{q}']=po; s[f'kappa@{q}']=(po-pe)/(1-pe) if pe<1 else float('nan')
    return s
def report(tag,rows,fn,B):
    s=fn(rows); c=ci(rows,B=B,summary=fn); return dict(n=len(rows),est=s,ci=c)
if __name__=='__main__':
    out={}
    for j in sorted({k[0] for k in V}):
        for arm in ('plain','note','single'):
            f=(lambda i:single(j,i)) if arm=='single' else (lambda i:item(j,arm,i)); fn=ssum if arm=='single' else summary
            per={i:f(i) for i in P}; per={i:r for i,r in per.items() if r}
            if not per: continue
            r=dict(items=per,calls=n[j,arm]+(n[j,'single_note'] if arm=='single' else 0),unparsed=bad_format[j,arm]+(bad_format[j,'single_note'] if arm=='single' else 0))
            r['tests']=report('tests',list(per.values()),fn,1000)                                       # truth = the benchmark's tests
            r['checked']=report('checked',[v for i,v in per.items() if i not in PROVEN],fn,1000)        # minus references proven faulty
            if arm=='single':
                r['reject_proven']=mean([per[i]['false_reject'] for i in PROVEN if i in per])
                clean=[i for i in per if i not in PROVEN]
                maj=lambda c:sum(v=='PASS' for v in c)*2>len(c)
                r['majority']=mean([maj(V[j,'single',i,'good']) for i in clean]+[not maj(V[j,'single',i,'bad']) for i in clean])
                r['one_call']=mean([1-per[i]['false_reject'] for i in clean]+[1-per[i]['false_accept'] for i in clean])   # average over the five calls
            out[f'{j}|{arm}']=r
            print(f"\n{j} {arm}: {r['calls']} calls, {r['unparsed']} unparsed, {r['tests']['n']} pairs, {r['checked']['n']} after the check", {k:round(r[k],3) for k in('reject_proven','majority','one_call') if k in r})
            for k in r['tests']['est']: print(f"  {k:18s} {r['tests']['est'][k]:.3f} [{r['tests']['ci'][k][0]:.3f}, {r['tests']['ci'][k][1]:.3f}]   checked {r['checked']['est'][k]:.3f} [{r['checked']['ci'][k][0]:.3f}, {r['checked']['ci'][k][1]:.3f}]")
    json.dump(out,open('results.json','w'))
