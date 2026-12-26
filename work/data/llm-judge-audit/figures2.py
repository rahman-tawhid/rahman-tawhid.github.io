"""The other charts: repeatability against accuracy, polling, length, position, the 17 faulty references, the queue."""
import json,random
from figures import J,t,INK,INK2,INK3,ACC,C,MONO,SANS,mean,V,P,PROVEN
D=json.load(open('deeper.json')); RUST=C['wrong']; clean=[i for i in P if i not in PROVEN]
B=' font-weight="600"'
def svg(w,h,o,aria): return f'<svg viewBox="0 0 {w} {h:.0f}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{aria}">'+''.join(o)+'</svg>'
def ln(x1,y1,x2,y2,c=INK,w=1,e=''): return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{e}/>'
def dot(x,y,c,r=7,tip='',hollow=False):
    f=f'fill="#fff" stroke="{c}" stroke-width="2.4"' if hollow else f'fill="{c}" stroke="#fff" stroke-width="2"'
    return f'<g><title>{tip}</title><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" {f}/></g>'
def hd(ph,s,sp): return t(2,14,sp,10,ACC) if ph else t(20,22,s,9.5,ACC)
def plane(R,ph=False):
    w=340 if ph else 760; L,T,W,H=(38,46,284,270) if ph else (64,58,664,290); fs=11.5 if ph else 11
    fx=lambda q:L+q*W; fy=lambda a:T+(1-a)/.55*H; o=[hd(ph,'HOW OFTEN A JUDGE REPEATS ITSELF AGAINST HOW OFTEN IT IS RIGHT','REPEATING ITSELF AND BEING RIGHT')]
    o.append(f'<rect x="{fx(.75):.1f}" y="{fy(1):.1f}" width="{.25*W:.1f}" height="{fy(.95)-fy(1):.1f}" fill="{ACC}" fill-opacity=".10"/>')
    o.append(f'<rect x="{fx(.75):.1f}" y="{fy(.95):.1f}" width="{.25*W:.1f}" height="{fy(.45)-fy(.95):.1f}" fill="{RUST}" fill-opacity=".07"/>')
    for a in(.5,.6,.7,.8,.9,1): o.append(ln(L,fy(a),L+W,fy(a),e=' stroke-opacity=".09"')+t(L-7,round(fy(a)+3.5,1),f'{a:.0%}',9.5,a='end'))
    for q in(0,.25,.5,.75,1): o.append(t(round(fx(q),1),T+H+17,f'{q:.0%}',9.5,a='middle'))
    o.append(t(L+W/2,T+H+36,'items with the same answer all five times',fs,INK2,'middle',SANS)+t(2 if ph else 20,T-12,'right on one call',fs,INK2,f=SANS))
    o.append(t(fx(.75)-(20 if ph else 8),fy(.985)+(4 if ph else 5),'reliable and valid',fs,ACC,'end',SANS,B)+t(fx(.75)-8,fy(.66),'reliable, with',fs,RUST,'end',SANS,B)+t(fx(.75)-8,fy(.66)+15,'fixed errors',fs,RUST,'end',SANS,B))
    pts=[(n,R[f'{j}|single']['checked']['est']['locked'],R[f'{j}|single']['one_call']) for j,n in J]
    off={'Haiku 4.5':(-12,4,'end'),'Haiku 5.5':(-12,4,'end'),'Sonnet 5.6':(-12,16 if ph else 15,'end')}
    for n,x,y in pts:
        dx,dy,an=off[n]; o.append(dot(fx(x),fy(y),INK,7,f'{n}: repeats {x:.1%}, right {y:.1%}')+t(round(fx(x)+dx,1),round(fy(y)+dy,1),n,fs+.5,INK,an,SANS,B))
    for n,x,dx,an in(('approves everything',1,-12,'end'),('coin toss',.0625,12,'start')):
        o.append(dot(fx(x),fy(.5),INK3,6,n,True)+t(round(fx(x)+dx,1),round(fy(.5)+4,1),n,fs,INK2,an,SANS))
    return svg(w,T+H+44,o,'Scatter of three judges. Haiku 4.5 repeats itself more than Haiku 5.5 and is right less often. Sonnet 5.6 is high on both. Approving everything repeats itself perfectly and is right half the time.')
def poll(ph=False):
    w=340 if ph else 760; o=[hd(ph,'ACCURACY OF A MAJORITY VOTE BY NUMBER OF CALLS','MAJORITY VOTE BY NUMBER OF CALLS')]; H=150 if ph else 200; y0=0
    for k,n in enumerate(('Haiku 4.5','Haiku 5.5')):
        X=40 if ph else 64+k*362; T=(56+k*228) if ph else 74; W=190 if ph else 200; fy=lambda a:T+(1-a)/.21*H; fx=lambda v:X+(v-1)/4*W; d=D[n]
        o.append(t(2 if ph else X-44,T-18,n,13,INK,f=SANS,extra=B))
        for a in(.8,.9,1): o.append(ln(X,fy(a),X+W,fy(a),e=' stroke-opacity=".1"')+t(X-7,round(fy(a)+3.5,1),f'{a:.0%}',9.5,a='end'))
        for v in(1,3,5): o.append(t(round(fx(v),1),T+H+17,str(v),9.5,a='middle'))
        for key,c,da,lab in(('indep',INK3,' stroke-dasharray="5 4"','if random' if ph else 'if errors were random'),('obs',ACC,'','measured')):
            p=[(fx(v),fy(d[key][str(v)])) for v in(1,3,5)]
            o.append('<path d="M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in p)+f'" fill="none" stroke="{c}" stroke-width="2"{da}/>')
            for (a,b),v in zip(p,(1,3,5)): o.append(dot(a,b,c,5,f'{n}, {v} calls, {lab}: {d[key][str(v)]:.1%}',key=='indep' and v>1))
            e=p[-1]; o.append(t(round(e[0]+11,1),round(e[1]+1,1),f'{d[key]["5"]:.1%}',12,INK if key=='obs' else INK2,extra=B)+t(round(e[0]+11,1),round(e[1]+15,1),lab,11 if ph else 10.5,INK2,f=SANS))
        o.append(t(X+W/2,T+H+34,'calls per item',11 if ph else 10.5,INK2,'middle',SANS))
    return svg(w,(56+228+150+42) if ph else 74+200+44,o,'Two line charts. With random errors a majority of five would reach 95.2 percent for Haiku 4.5 and 99.0 percent for Haiku 5.5. Measured, it reaches 81.2 and 91.7 percent.')
BINS=[(1,4),(5,8),(9,99)]
lines=lambda i:len([l for l in P[i]['good'].splitlines() if l.strip()])
def lendata():
    r=random.Random(3); out={}
    for j,n in J:
        for b,(lo,hi) in enumerate(BINS):
            e=[mean([v=='FAIL' for v in V[j,'single',i,'good']]) for i in clean if lo<=lines(i)<=hi]
            bs=sorted(mean(r.choices(e,k=len(e))) for _ in range(2000)); out[n,b]=(mean(e),bs[50],bs[1949],len(e))
    return out
def length(ph=False):
    d=lendata(); w=340 if ph else 760; X,T,W,H=(38,46,216,230) if ph else (64,58,500,230); fy=lambda a:T+(1-a/.7)*H; fx=lambda b:X+W*(.1+.4*b); o=[hd(ph,'CORRECT FUNCTIONS REJECTED, BY LENGTH OF THE FUNCTION BODY','REJECTED, BY LENGTH OF FUNCTION')]; fs=11.5 if ph else 11
    for a in(0,.2,.4,.6): o.append(ln(X,fy(a),X+W,fy(a),e=' stroke-opacity=".1"')+t(X-7,round(fy(a)+3.5,1),f'{a:.0%}',9.5,a='end'))
    for b,l in enumerate(('1 to 4 lines','5 to 8','9 or more')): o.append(t(round(fx(b),1),T+H+18,l,fs,INK2,'middle',SANS)+t(round(fx(b),1),T+H+33,f'{d["Haiku 4.5",b][3]} functions' if not ph else f'n={d["Haiku 4.5",b][3]}',9.5,a='middle'))
    for n,c,dx in(('Haiku 4.5',INK,-5),('Haiku 5.5',ACC,5),('Sonnet 5.6',INK3,0)):
        p=[(fx(b)+dx,fy(d[n,b][0])) for b in range(3)]
        for b in range(3):
            if d[n,b][2]>0: o.append(ln(p[b][0],fy(d[n,b][1]),p[b][0],fy(d[n,b][2]),c,1.5,' stroke-opacity=".45"'))
        o.append('<path d="M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in p)+f'" fill="none" stroke="{c}" stroke-width="2"/>')
        for b in range(3): o.append(dot(*p[b],c,5.5,f'{n}, {("1 to 4","5 to 8","9 or more")[b]} lines: {d[n,b][0]:.1%} rejected'))
        o.append(t(round(p[2][0]+12-dx,1),round(p[2][1]+4,1),n if d[n,2][0] else n+', 0%',fs+.5,c if c!=INK3 else INK2,f=SANS,extra=B)+(t(round(p[2][0]+12-dx,1),round(p[2][1]+19,1),f'{d[n,2][0]:.0%}',11,INK2) if d[n,2][0] else ''))
    return svg(w,T+H+42,o,'Line chart. Haiku 4.5 rejects more correct functions as they get longer. Sonnet 5.6 rejects none at any length.')
def position(ph=False):
    w=340 if ph else 760; X,W=(18,304) if ph else (130,560); T=70; gap=64 if ph else 46; fx=lambda a:X+(a-.7)/.3*W; o=[hd(ph,'RIGHT ANSWERS WHEN THE CORRECT VERSION IS SHOWN FIRST AND SECOND','RIGHT, BY POSITION OF THE CORRECT ONE')]; fs=11.5 if ph else 11
    o.append(dot(8 if ph else 26,33 if ph else 40,INK,5.5,'',True)+t(20 if ph else 38,37 if ph else 44,'correct version first',fs,INK2,f=SANS)+dot(160 if ph else 176,33 if ph else 40,ACC,6)+t(172 if ph else 188,37 if ph else 44,'correct version second',fs,INK2,f=SANS))
    B0=T+3*gap-6
    for a in(.7,.8,.9,1): o.append(ln(fx(a),T-4,fx(a),B0,e=' stroke-opacity=".1"')+t(round(fx(a),1),B0+16,f'{a:.0%}',9.5,a='middle'))
    for k,(j,n) in enumerate(J):
        q=D[n]['order']; a,b=q['right_when_first'],q['right_when_second']; y=T+gap*k+(38 if ph else 18)
        o.append(t(2 if ph else 20,y-20 if ph else y+4,n,12,INK,f=SANS,extra=B)+ln(fx(a),y,fx(b),y,INK3,2.5,' stroke-opacity=".5"')+dot(fx(a),y,INK,6,f'{n}, correct version first: {a:.1%}',True)+dot(fx(b),y,ACC,6.5,f'{n}, correct version second: {b:.1%}'))
        if b-a>.02: o.append(t(round(fx(a)-11,1),y+4,f'{a:.1%}',10.5,INK2,'end') if a-.7>.12 or not ph else t(round(fx(a),1),y+20,f'{a:.1%}',10.5,INK2,'middle')); o.append(t(round(fx(b)+11,1),y+4,f'{b:.1%}',10.5,INK2) if b<.95 else t(round(fx(b),1),y-12,f'{b:.1%}',10.5,INK2,'middle'))
        else: o.append(t(round(fx(b)-13,1),y+4,f'{a:.1%} and {b:.1%}',10.5,INK2,'end'))
    return svg(w,B0+24,o,'Dumbbell chart. Both Haiku models are right more often when the correct version is shown second.')
def key(ph=False):
    w=340 if ph else 760; ids=sorted(PROVEN,key=lambda i:(PROVEN[i]['kind']!='ordinary',int(i.split('/')[1]))); n1=sum(PROVEN[i]['kind']=='ordinary' for i in ids); p=14.5 if ph else 31; X=2 if ph else 110; T=78 if ph else 92; gap=92 if ph else 76; s=11 if ph else 22; h=9; o=[hd(ph,'FAIL VERDICTS OUT OF FIVE ON THE 17 FAULTY REFERENCE ANSWERS','FAILS OUT OF 5 ON 17 FAULTY ANSWERS')]; fs=11.5 if ph else 11
    x=lambda k:X+k*p+(8 if k>=n1 else 0); end=x(16)+s
    o.append(t(X,T-26 if not ph else 40,f'{n1} break on ordinary inputs' if not ph else f'{n1} ordinary inputs',fs,INK2,f=SANS)+t(x(n1),T-26 if not ph else 40,'5 on very large numbers' if not ph else '5 very large',fs,INK2,f=SANS))
    o.append(t(end+(16 if ph else 28),40 if ph else T-26,'other 133',fs,INK2,f=SANS))
    for r,(j,n) in enumerate(J):
        y=T+r*gap; o.append(t(2 if ph else 20,y-6 if ph else y+30,n,12,INK,f=SANS,extra=B))
        for k,i in enumerate(ids):
            f=sum(v=='FAIL' for v in V[j,'single',i,'good']); o.append(f'<g><title>Problem {i.split("/")[1]}, {n}: FAIL {f} of {len(V[j,"single",i,"good"])}</title>')
            for m in range(5): o.append(f'<rect x="{x(k):.1f}" y="{y+(4-m)*(h+2):.1f}" width="{s}" height="{h}" rx="1.5" fill="{ACC if m<f else "#E3E7EE"}"/>')
            o.append('</g>')
        R=mean([mean([v=='FAIL' for v in V[j,'single',i,'good']]) for i in clean]); o.append(t(round(end+(16 if ph else 28),1),y+32,f'{R:.1%}',15,INK,extra=B)+t(round(end+(16 if ph else 28),1),y+48,'rejected',fs,INK2,f=SANS))
    return svg(w,T+3*gap-(24 if ph else 10),o,'Grid of 17 faulty reference answers by judge. Sonnet 5.6 rejects 15 of the 17 and none of the other 133. Haiku 4.5 also rejects most of them, and a third of the sound ones.')
if __name__=='__main__': print(lendata()); print([(i,PROVEN[i]['kind']) for i in PROVEN])
