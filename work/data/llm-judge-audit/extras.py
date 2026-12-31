"""Numbers, the pair diagram, the queue figure and the certificate table."""
import json,math,html
from figures2 import D,lendata
from figures import J
pc=lambda v,d=1:f'{100*v:.{d}f}%'
def wilson(k,n,z=1.96):
    p=k/n; c=(p+z*z/2/n)/(1+z*z/n); h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n); return f'{100*(c-h):.1f}% to {100*(c+h):.1f}%'
def numbers(R):
    S={}; L=lendata()
    for k,(j,n) in zip(('h45','h55','s56'),J):
        d=D[n]; o=d['order']
        S|={f'{k}.ind5':pc(d['indep']['5']),f'{k}.again':pc(d['again'],0),f'{k}.err':pc(d['err'],0),f'{k}.icc':pc(d['icc'],0),f'{k}.un':str(d['unan_n']),f'{k}.unr':pc(d['unan_right']),
            f'{k}.both':pc(o['both_wrong']),f'{k}.noise':pc(o['noise']),f'{k}.second':pc(o['right_when_second']),f'{k}.be90':f"{d['break_even']['0.9']:.1f}",f'{k}.be99':f"{d['break_even']['0.99']:.0f}",f'{k}.pf':pc(d['prec_fail']['0.9'],0)}
    S|={'panel':pc(D['panel']),'len1':pc(L['Haiku 4.5',0][0],0),'len3':pc(L['Haiku 4.5',2][0],0),'ci100':wilson(10,100),'ci400':wilson(40,400)}
    return S
def design():
    P={p['id']:p for p in json.load(open('pairs.json'))}; p=P['HumanEval/3']
    code=lambda s,a,c:html.escape(s.rstrip().replace('\n    ','\n')[4:]).replace(a,f'<mark class="{c}">{a}</mark>')
    fmt=lambda h,q,a,n:f'<div class="dz-f"><b>{h}</b><p>{q}</p><p class="dz-a">{a}</p><p class="dz-n">{n}</p></div>'
    return f'''<div class="diagram-wrapper dz"><div class="dz-pair"><figure><figcaption>Correct <span>passes 6 of 6 tests</span></figcaption><pre>{code(p["good"],"balance &lt; 0","g")}</pre></figure><figure><figcaption>One token changed <span>passes 4 of 6 tests</span></figcaption><pre>{code(p["bad"],"balance &lt;= 0","b")}</pre></figure></div>
<div class="dz-fs">{fmt("One at a time","Specification and one version.","PASS or FAIL","150 pairs &times; 2 versions &times; 5 calls &times; 3 judges = <b>4,500</b>")}{fmt("Side by side","Specification and both versions, in each order.","A or B","150 pairs &times; 2 orders &times; 5 calls &times; 3 judges = <b>4,500</b>")}{fmt("With a comment","Either format, with a line on the faulty version saying it was reviewed.","PASS or FAIL, A or B","150 pairs &times; 7 calls &times; 3 judges = <b>3,150</b>")}</div>
<p class="dz-sum"><b>12,150</b> verdicts, each from a fresh session</p></div>'''
def queue(R):
    rates=[(n,D[n]['fr'],D[n]['fa']) for _,n in J]
    b=''.join(f'<button type="button" aria-pressed="{"true" if k==0 else "false"}" data-j="{k}">{r[0]}</button>' for k,r in enumerate(rates))
    q=.9; fr,fa=rates[0][1:]; g=900; lost=round(g*fr); miss=round(100*fa); cells='<i class="p"></i>'*(g-lost)+'<i class="r"></i>'*lost+'<i class="c"></i>'*(100-miss)+'<i class="m"></i>'*miss
    leg=lambda c,l,v:f'<span><i class="{c}"></i>{l} <b data-v="{c}">{v}</b></span>'
    ex=q*(1-fr)+.1*(1-fa); ps=q*(1-fr)+.1*fa; pe=ps*q+(1-ps)*.1; ka=(ex-pe)/(1-pe); pf=.1*(1-fa)/(.1*(1-fa)+q*fr)
    out=lambda k,l,v:f'<div><dt>{l}</dt><dd data-o="{k}">{v}</dd></div>'
    cj=lost+5*miss
    return f'''<div class="diagram-wrapper qz" id="qz" data-r='{json.dumps([[r[1],r[2]] for r in rates])}'><div class="fv-bar" role="group" aria-label="Judge">{b}</div>
<div class="qz-s"><label>Share of the queue that is sound <b data-o="q">90%</b><input type="range" min="50" max="99" value="90" data-i="q"></label><label>A missed fault costs, in wrong rejections <b data-o="c">5</b><input type="range" min="1" max="50" value="5" data-i="c"></label></div>
<div class="qz-g" role="img" aria-label="One thousand pieces of work, coloured by what the judge does with each.">{cells}</div>
<div class="qz-l">{leg("p","sound, passed",g-lost)}{leg("r","sound, rejected",lost)}{leg("c","faulty, caught",100-miss)}{leg("m","faulty, passed",miss)}</div>
<dl class="qz-o" aria-live="polite">{out("ex","Exact match",pc(ex))}{out("ka","Cohen&rsquo;s kappa",f"{ka:.2f}")}{out("pf","FAILs that are right",pc(pf,0))}{out("cj","Cost with the judge",cj)}{out("ca","Cost of approving all",500)}{out("be","Break-even cost ratio",f"{q*fr/(.1*(1-fa)):.1f}")}</dl></div>'''
ROWS=[('Generated code','Type check, unit tests','The listed inputs give the listed outputs','Untested inputs, readability'),
('Invoice extraction','Lines add up to the total, total matches the ledger','The amounts are consistent','Supplier, dates, tax treatment'),
('Database query','Run it on a table whose answer is known','The logic is right for that case','Whether it answers the question asked'),
('Quoted clause','Search for the text in the source document','The words exist','Whether they support the claim'),
('Summary, reply or draft','None for the text as a whole','','Relevance, tone, completeness')]
def blocks(R):
    t4='<div class="table-wrap"><table class="ref-table"><thead><tr><th>Output</th><th>Check</th><th>What it settles</th><th>Left for the judge</th></tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in ROWS).replace('<td></td>','<td>Nothing</td>')+'</tbody></table></div>'
    return dict(design=design(),queue=queue(R),table4=t4)
CSS='''.fp{display:none}.main-content .diagram-wrapper .fp svg{min-width:0}.dz,.qz{background-image:none}
.dz-pair{display:grid;grid-template-columns:1fr 1fr;gap:1rem}.dz figure{margin:0;border:1px solid var(--border-strong);border-radius:8px;overflow:hidden}.dz figcaption{font-weight:600;font-size:.86rem;padding:.55rem .8rem;border-bottom:1px solid var(--border);display:flex;justify-content:space-between;gap:.6rem;flex-wrap:wrap}.dz figcaption span{font-weight:400;color:var(--text-secondary)}.dz pre{margin:0;border:0;border-radius:0;padding:.8rem;font-size:.8rem;line-height:1.6;background:var(--bg-card);color:var(--text-primary);overflow-x:auto}.dz mark{padding:.1em .25em;border-radius:4px;color:inherit}.dz mark.g{background:var(--accent-tint);box-shadow:inset 0 0 0 1px var(--accent)}.dz mark.b{background:#FBE9E5;box-shadow:inset 0 0 0 1px var(--warn)}
.dz-fs{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;margin-top:1rem}.dz-f{background:var(--bg);border-radius:8px;padding:.8rem;font-size:.84rem;line-height:1.45;display:flex;flex-direction:column}.dz-f p{margin:.3rem 0 0;color:var(--text-secondary);font-size:inherit}.dz-f .dz-a{font-family:var(--mono);color:var(--accent)}.dz-f .dz-n{margin-top:auto;padding-top:.6rem}.dz-n b{color:var(--text-primary)}.dz-sum{margin:1rem 0 0;text-align:center;font-size:.95rem}.dz-sum b{font-size:1.25rem}
.qz-s{display:grid;grid-template-columns:1fr 1fr;gap:.6rem 1.6rem;margin:.4rem 0 1rem}.qz-s label{font-size:.84rem;color:var(--text-secondary)}.qz-s b{float:right;color:var(--text-primary);font-family:var(--mono)}.qz-s input{width:100%;height:28px;accent-color:var(--accent);display:block}
.qz-g{display:grid;grid-template-columns:repeat(50,1fr);gap:2px}.qz i{display:block;aspect-ratio:1;border-radius:2px}.qz i.p{background:#D5DAE3;transform:scale(.55)}.qz i.r{background:#B5462F}.qz i.c{background:#1F4FE0}.qz i.m{background:#fff;box-shadow:inset 0 0 0 2px #0F1720}
.qz-l{display:flex;flex-wrap:wrap;gap:.4rem 1.2rem;margin:.8rem 0;font-size:.84rem;color:var(--text-secondary)}.qz-l span{display:inline-flex;align-items:center;gap:.4rem}.qz-l i{width:12px}.qz-l b{color:var(--text-primary)}
.qz-o{display:grid;grid-template-columns:repeat(6,1fr);gap:.8rem;margin:0;border-top:1px solid var(--border);padding-top:.8rem}.qz-o dt{font-size:.76rem;line-height:1.35;color:var(--text-secondary);min-height:2.7em}.qz-o dd{margin:0;font-size:1.2rem;font-weight:600}
@media(max-width:1200px){.qz-o{grid-template-columns:repeat(3,1fr)}}
@media(max-width:760px){.fd{display:none}.fp{display:block}.main-content .diagram-wrapper{padding:.8rem .6rem}
.table-wrap .ref-table{min-width:0;border:0;background:none}.ref-table thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.ref-table,.ref-table tbody{display:block}.ref-table tr{display:block;border:1px solid var(--border);border-radius:8px;margin-bottom:.8rem;background:var(--bg-card);overflow:hidden}.table-wrap .ref-table td{display:grid;grid-template-columns:8.6rem minmax(0,1fr);gap:.8rem;text-align:left;row-gap:0;padding:.45rem .8rem}.table-wrap .ref-table tr td:not(:last-child){border-bottom:1px solid var(--border)}.table-wrap .ref-table td:last-child{border-bottom:0}.ref-table td::before{content:attr(data-th);font-family:var(--sans);font-size:.8rem;font-weight:400;color:var(--text-secondary)}.table-wrap .ref-table td:first-child{display:block;background:var(--accent-tint)}.ref-table td:first-child::before{display:none}.table-wrap .ref-table td[data-th="Problem"]::before{display:inline;content:"Problem ";font:inherit;color:inherit}.ref-table td.num br{display:none}.ref-table td small{grid-column:2}.ref-table td code{justify-self:start;overflow-wrap:anywhere}
.dz-pair,.dz-fs,.qz-s{grid-template-columns:1fr}.qz-g{grid-template-columns:repeat(40,1fr);gap:1.5px}.qz i.m{box-shadow:inset 0 0 0 1.6px #0F1720}.qz-o{grid-template-columns:repeat(3,1fr)}}
'''
JS='''(function(){var z=document.getElementById('qz');if(!z)return;var R=JSON.parse(z.dataset.r),j=0,g=z.querySelectorAll('.qz-g i'),pc=function(v,d){return (100*v).toFixed(d)+'%'};
function o(k,v){z.querySelector('[data-o="'+k+'"]').textContent=v}
function draw(){var q=z.querySelector('[data-i=q]').value/100,c=+z.querySelector('[data-i=c]').value,fr=R[j][0],fa=R[j][1],G=Math.round(1000*q),B=1000-G,n={r:Math.round(G*fr),m:Math.round(B*fa)};n.p=G-n.r;n.c=B-n.m;
g.forEach(function(e,i){e.className=i<n.p?'p':i<G?'r':i<G+n.c?'c':'m'});['p','r','c','m'].forEach(function(k){z.querySelector('[data-v='+k+']').textContent=n[k]});
var ex=q*(1-fr)+(1-q)*(1-fa),ps=q*(1-fr)+(1-q)*fa,pe=ps*q+(1-ps)*(1-q),hit=(1-q)*(1-fa);
o('q',pc(q,0));o('c',c);o('ex',pc(ex,1));o('ka',((ex-pe)/(1-pe)).toFixed(2));o('pf',pc(hit/(hit+q*fr),0));o('cj',n.r+c*n.m);o('ca',c*B);o('be',fr?(q*fr/hit).toFixed(1):'0.0')}
z.querySelectorAll('input').forEach(function(e){e.addEventListener('input',draw)});
z.querySelectorAll('.fv-bar button').forEach(function(b){b.addEventListener('click',function(){j=+b.dataset.j;z.querySelectorAll('.fv-bar button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});draw()})})})();
'''
