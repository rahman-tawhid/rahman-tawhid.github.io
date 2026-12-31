"""Build (correct, faulty) pairs from HumanEval by one-token mutation. The unit tests decide which is which."""
import ast, copy, json, subprocess, sys, hashlib
from concurrent.futures import ThreadPoolExecutor
CMP={ast.Lt:ast.LtE,ast.LtE:ast.Lt,ast.Gt:ast.GtE,ast.GtE:ast.Gt,ast.Eq:ast.NotEq,ast.NotEq:ast.Eq,ast.In:ast.NotIn,ast.NotIn:ast.In}
BIN={ast.Add:ast.Sub,ast.Sub:ast.Add,ast.Mult:ast.FloorDiv,ast.FloorDiv:ast.Mult,ast.Mod:ast.FloorDiv}
def sites(tree):
    for i,n in enumerate(ast.walk(tree)):
        if isinstance(n,ast.Compare):
            for k,o in enumerate(n.ops):
                if type(o) in CMP: yield i,'cmp',k
        elif isinstance(n,ast.BinOp) and type(n.op) in BIN: yield i,'bin',0
        elif isinstance(n,ast.BoolOp): yield i,'bool',0
        elif isinstance(n,ast.Constant) and type(n.value) is int:
            yield i,'int',1; yield i,'int',-1
def mutate(tree,s):
    t=copy.deepcopy(tree); i,kind,k=s; n=list(ast.walk(t))[i]
    if kind=='cmp': n.ops[k]=CMP[type(n.ops[k])]()
    elif kind=='bin': n.op=BIN[type(n.op)]()
    elif kind=='bool': n.op=ast.Or() if isinstance(n.op,ast.And) else ast.And()
    else: n.value+=k
    return t
class Count(ast.NodeTransformer):
    # each assert in the benchmark's check() becomes a counted test
    def visit_Assert(self,n):
        return ast.parse("try:\n _T[0]+=1\n assert X\n _T[1]+=1\nexcept Exception:\n pass").body[0].__class__(
            body=[ast.parse("_T[0]+=1").body[0],ast.Assert(test=n.test,msg=None),ast.parse("_T[1]+=1").body[0]],
            handlers=[ast.ExceptHandler(type=ast.Name('Exception',ast.Load()),name=None,body=[ast.Pass()])],orelse=[],finalbody=[])
def run(src,test,entry):
    t=ast.fix_missing_locations(Count().visit(ast.parse(test)))
    prog=f"{src}\n_T=[0,0]\n{ast.unparse(t)}\ncheck({entry})\nprint('TESTS',*_T)"
    try: r=subprocess.run([sys.executable,'-I','-c',prog],capture_output=True,text=True,timeout=15)
    except subprocess.TimeoutExpired: return None
    for l in r.stdout.splitlines()[::-1]:
        if l.startswith('TESTS'): return tuple(map(int,l.split()[1:]))
    return None
def task(d):
    full=d['prompt']+d['canonical_solution']; tree=ast.parse(full)
    fn=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==d['entry_point']][-1]
    doc=isinstance(fn.body[0],ast.Expr) and isinstance(fn.body[0].value,ast.Constant)
    body=ast.Module(body=fn.body[1 if doc else 0:],type_ignores=[])
    def src(b): return d['prompt'].rstrip()+'\n'+'\n'.join('    '+l for l in ast.unparse(b).splitlines())+'\n'
    good=src(body); g=run(good,d['test'],d['entry_point'])
    if not g or g[0]==0 or g[0]!=g[1]: return None
    best=None
    for s in sites(body):
        try: m=src(mutate(body,s))
        except Exception: continue
        r=run(m,d['test'],d['entry_point'])
        if not r or r[0]!=g[0] or r[1]==r[0]: continue        # must terminate and fail at least one test
        key=(r[1]/r[0], hashlib.sha256(m.encode()).hexdigest())  # subtlest fault: passes the most tests
        if best is None or key>best[0]: best=(key,m,s[1],r)
    if not best: return None
    strip=lambda x:x[len(d['prompt'].rstrip())+1:]
    return dict(id=d['task_id'],entry=d['entry_point'],spec=d['prompt'].rstrip(),good=strip(good),bad=strip(best[1]),kind=best[2],tests=g[0],bad_pass=best[3][1])
if __name__=='__main__':
    D=[json.loads(l) for l in open('HumanEval.jsonl')]
    with ThreadPoolExecutor(4) as ex: P=[p for p in ex.map(task,D) if p]
    json.dump(P,open('pairs.json','w'),indent=1)
    print(len(D),'tasks',len(P),'pairs', 'mean share of tests the faulty version passes',sum(p['bad_pass']/p['tests'] for p in P)/len(P))
