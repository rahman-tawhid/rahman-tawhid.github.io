"""The verdict grid and the order ceiling, drawn from verdicts.jsonl and results.json."""
import json, html
from audit import V, P, PROVEN, mean
J=[('claude-haiku-4-5','Haiku 4.5'),('claude-haiku-5-5','Haiku 5.5'),('claude-sonnet-5-6','Sonnet 5.6')]
MONO='font-family="Geist Mono,monospace"'; SANS='font-family="Geist,sans-serif"'
INK,INK2,INK3,ACC='#0F1720','#3F4A5C','#5E6A7D','#1F4FE0'
C={'right':'#D5DAE3','split':'#5B84F0','wrong':'#B5462F'}
def t(x,y,s,size=10,fill=INK3,a='start',f=MONO,extra=''): return f'<text x="{x}" y="{y}" {f} font-size="{size}" fill="{fill}" text-anchor="{a}"{extra}>{s}</text>'
def state(k): return 'right' if k==0 else 'wrong' if k==1 else 'split'
def err(j,i,side,checked):
    v=V[j,'single',i,side]; w=mean([x==('FAIL' if side=='good' else 'PASS') for x in v])
    return 1-w if checked and side=='good' and i in PROVEN else w
def cell(x,y,s,st):       # shape repeats the colour: small dot, half tile, full tile
    if st=='right': return f'<rect class="m" x="{x+3.2:.1f}" y="{y+3.2:.1f}" width="{s-6.4:.1f}" height="{s-6.4:.1f}" rx="1.5" fill="{C[st]}"/>'
    if st=='split': return f'<path class="m" d="M{x:.1f} {y+s:.1f}V{y:.1f}L{x+s:.1f} {y+s:.1f}Z" fill="{C[st]}"/>'
    return f'<rect class="m" x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="1.5" fill="{C[st]}"/>'
def fig1(checked=False,static=True,phone=False):
    p=13.4; s=11.4; X={'good':20,'bad':405}; top=100; gap=118; o=[]
    if phone: X={'good':2,'bad':2}; top=122; gap=228
    order={k:sorted(P,key=lambda i:(-sum(err(j,i,k,False) for j,_ in J),int(i.split('/')[1]))) for k in X}
    if not phone: o.append(t(20,22,'EVERY VERDICT, ASKED FIVE TIMES · ONE CELL PER FUNCTION, SAME POSITION IN EACH ROW',9.5,ACC))
    KEY=(('right','right all 5 times'),('split','changed its answer'),('wrong','wrong all 5 times'))
    ring=lambda x,y: f'<rect x="{x+.2}" y="{y+.2:.1f}" width="11" height="11" rx="2" fill="none" stroke="{INK}" stroke-width="1.3"/>'
    if phone:
        o.append(t(2,14,'EACH CELL IS ONE FUNCTION, ASKED 5 TIMES',10,ACC))
        for n,(st,l) in enumerate(KEY): o.append(cell(2+(n%2)*160,28+(n//2)*22,s,st)+t(20+(n%2)*160,38+(n//2)*22,l,11.5,INK2,f=SANS))
        o.append(ring(162,50)+t(180,60,'faulty reference answer',11.5,INK2,f=SANS))
    else:
        for n,(st,l) in enumerate(KEY): o.append(cell(20+132*n,33,s,st)+t(37+132*n,42.5,l,10.5,INK2,f=SANS))
        o.append(ring(416,33)+t(433,42.5,'benchmark&#8217;s own answer is faulty',10.5,INK2,f=SANS))
        o.append(t(20,72,'150 functions the benchmark calls correct',11.5,INK,f=SANS,extra=' font-weight="600"')+t(405,72,'The same 150 with one token changed',11.5,INK,f=SANS,extra=' font-weight="600"'))
    for r,(j,name) in enumerate(J):
        yb=top+r*gap
        for side in X:
            y0=yb+(100 if phone and side=='bad' else 0)
            n={'right':0,'split':0,'wrong':0}
            for k,i in enumerate(order[side]):
                e=err(j,i,side,checked); st=state(e); n[st]+=1; e2=err(j,i,side,True)
                x=X[side]+(k%25)*p; y=y0+6+(k//25)*p; v=V[j,'single',i,side]; f=side=='good' and i in PROVEN
                a='' if static else f' class="c" data-r="{r}" data-k="{k}" data-s="{side}" data-t="{i.split("/")[1]}" data-n="{html.escape(P[i]["entry"])}" data-f="{sum(q=="FAIL" for q in v)}" data-o="{len(v)}"'
                hit='' if static else f'<rect x="{x-1:.1f}" y="{y-1:.1f}" width="{p}" height="{p}" fill="#fff" fill-opacity="0"/>'
                ring=f'<rect x="{x-.6:.1f}" y="{y-.6:.1f}" width="{s+1.2:.1f}" height="{s+1.2:.1f}" rx="2" fill="none" stroke="{INK}" stroke-width="1.3"/>' if f else ''
                o.append(f'<g{a}>{hit}{cell(x,y,s,st)}{ring}</g>')
            head=name if side=='good' else ''
            if phone:
                if head: o.append(t(2,y0-19,name,13,INK,f=SANS,extra=' font-weight="600"'))
                o.append(t(2,y0-3,'Correct' if side=='good' else 'One token changed',11,INK2,f=SANS))
            elif head: o.append(t(20,y0-3,head,11,INK,f=SANS,extra=' font-weight="600"'))
            lab=f'{n["wrong"]} wrong every time · {n["split"]} changed'
            o.append(t(X[side]+25*p-2,y0-3,lab,10 if phone else 9.5,INK3,'end',extra=f' class="lab" data-r="{r}" data-s="{side}"'))
    H=top+3*gap-14-(20 if phone else 0); VW=340 if phone else 760
    return f'<svg {"" if static else "class=\"vg\" "}viewBox="0 0 {VW} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Grid of verdicts for three judges on 150 correct and 150 faulty functions, each asked five times. Wrong answers cluster on the correct functions and repeat every time.">'+''.join(o)+'</svg>'
def lab(n,x,y,an):
    H=' stroke="#fff" stroke-width="4" paint-order="stroke" stroke-linejoin="round"'
    L=n.split(', ') if ', ' in n else [n]
    return ''.join(t(round(x,1),round(y+13*k,1),q,11,INK,an,SANS,H) for k,q in enumerate(L))
def fig2(R,static=True,phone=False):
    L,T,W,Hh=(38,48,286,290) if phone else (64,56,664,300); fx=lambda q:L+q*W; fy=lambda a:T+(1-a)/.5*Hh; o=[]
    o.append(t(2,14,'THE LINE IS 1 &#8722; &#966;/2',10,ACC) if phone else t(20,22,'ACCURACY AGAINST ORDER SENSITIVITY · THE LINE IS 1 &#8722; &#966;/2',9.5,ACC))
    o.append('<defs><pattern id="h" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="#C9CFD9" stroke-width="1.2"/></pattern></defs>')
    o.append(f'<path d="M{fx(0)} {fy(1)}H{fx(1)}V{fy(.5)}Z" fill="url(#h)"/>')
    for a in(.5,.6,.7,.8,.9,1): o.append(f'<line x1="{L}" x2="{L+W}" y1="{fy(a):.1f}" y2="{fy(a):.1f}" stroke="{INK}" stroke-opacity=".08"/>'+t(L-8,round(fy(a)+3,1),f'{a:.0%}',9.5,a='end'))
    for q in(0,.2,.4,.6,.8,1): o.append(t(round(fx(q),1),T+Hh+17,f'{q:.0%}',9.5,a='middle'))
    o.append(f'<line x1="{fx(0)}" y1="{fy(1)}" x2="{fx(1)}" y2="{fy(.5)}" stroke="{INK}" stroke-width="2"/>')
    o.append(t(L+W-4,fy(.965),'Out of reach for a judge that',11,INK2,'end',SANS)+t(L+W-4,fy(.965)+14,'reverses this often on a swap',11,INK2,'end',SANS) if phone else f'<rect x="{fx(.6)}" y="{fy(.945)}" width="222" height="36" rx="4" fill="#fff"/>'+t(fx(.6)+12,fy(.945)+15,'Out of reach for any judge that',10.5,INK2,f=SANS)+t(fx(.6)+12,fy(.945)+29,'reverses this often on a swap',10.5,INK2,f=SANS))
    o.append(t(L+W/2,T+Hh+36,'&#966;, share of pairs that reverse on a swap' if phone else '&#966;, share of pairs where swapping the order changes which one wins',11 if phone else 10.5,INK2,'middle',SANS)+t(2 if phone else L-44,T-12,'accuracy',10.5,INK2,f=SANS))
    pts=[]
    for j,n in J:
        e=R[f'{j}|plain']['checked']['est']; pts.append((n,e['flip'],e['acc'],'this audit',ACC))
    ext=[('Gemini-2.0-Flash',.98,.51,'JudgeBench'),('Gemini-2.5-Pro, single-letter answer',.56,.635,'JudgeBench'),('Gemini-2.5-Pro, verdict, then reasons',.069,.885,'JudgeBench')]
    o.append(f'<path d="M{fx(.56)-9:.1f} {fy(.635)-5:.1f}L{fx(.069)+11:.1f} {fy(.885)+6:.1f}" stroke="#B7791F" stroke-width="1.5" stroke-dasharray="4 4" fill="none"/>')
    P2={'Haiku 4.5':(11,-8,'start'),'Haiku 5.5':(12,18,'start'),'Sonnet 5.6':(14,-5,'start'),'Gemini-2.0-Flash':(-13,-1,'end'),'Gemini-2.5-Pro, single-letter answer':(-6,24,'middle'),'Gemini-2.5-Pro, verdict, then reasons':(-8,24,'middle')}
    if phone: P2|={'Haiku 5.5':(-12,16,'end'),'Haiku 4.5':(12,2,'start'),'Gemini-2.5-Pro, verdict, then reasons':(-17,24,'start'),'Gemini-2.5-Pro, single-letter answer':(0,24,'middle')}
    for n,q,a,s,c in pts+[(*e,'#B7791F') for e in ext]:
        x,y=fx(q),fy(a); dx,dy,an=P2[n]; diamond=c!=ACC
        m=f'<path d="M{x:.1f} {y-7:.1f}L{x+7:.1f} {y:.1f}L{x:.1f} {y+7:.1f}L{x-7:.1f} {y:.1f}Z" fill="{c}" stroke="#fff" stroke-width="2"/>' if diamond else f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{c}" stroke="#fff" stroke-width="2"/>'
        at='' if static else f' class="p" tabindex="0" data-n="{n}" data-q="{q*100:.1f}" data-a="{a*100:.1f}" data-s="{s}"'
        o.append(f'<g{at}><circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="#fff" fill-opacity="0"/>{m}{lab(n,x+dx,y+dy,an)}</g>')
    y=T+Hh+58
    if phone: o.append(f'<circle cx="9" cy="{y-4}" r="6" fill="{ACC}"/>'+t(21,y,'this audit, 133 checked pairs',11,INK2,f=SANS)+f'<path d="M9 {y+8}l6 6l-6 6l-6-6Z" fill="#B7791F"/>'+t(21,y+18,'Kumar, Rathore and Moitra (2026)',11,INK2,f=SANS)); y+=18
    else: o.append(f'<circle cx="26" cy="{y-4}" r="6" fill="{ACC}"/>'+t(38,y,'this audit, 133 checked pairs',10.5,INK2,f=SANS)+f'<path d="M226 {y-10}l6 6l-6 6l-6-6Z" fill="#B7791F"/>'+t(238,y,'published in Kumar, Rathore and Moitra (2026)',10.5,INK2,f=SANS))
    return f'<svg {"" if static else "class=\"cg\" "}viewBox="0 0 {340 if phone else 760} {y+12}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Scatter of judge accuracy against the share of pairs where swapping order changes the winner, under the ceiling one minus phi over two.">'+''.join(o)+'</svg>'
