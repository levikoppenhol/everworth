import math
src=open("/home/claude/gen/gen4.py").read(); A=''; f2=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
exec(src[src.index("# ---------- loop geometry"):src.index("RL,LL=lobe")])
RL,LL=lobe("R"),lobe("L"); c=cum(LL); N=15; step=0.9/(N-1); pts=[]; D=[]
for i in range(N):
    f=0.05+step*i; x,y,tx,ty=at(LL,c,f); d=math.sin(math.pi*f); D.append((x,y,3.8-1.3*d**1.2,1)); pts.append((x,y))
for k,thr,rmax,op in [(1,0.45,2.2,0.85),(2,0.75,1.6,0.65)]:
    for sgn in (1,-1):
        for i in range(N-1 if k%2 else N):
            f=0.05+step*(i+0.5 if k%2 else i); x,y,tx,ty=at(LL,c,f); d=math.sin(math.pi*f)
            if d<=thr: continue
            gg=((d-thr)/(1-thr))**0.5; off=sgn*9.5*k; px,py=x-ty*off,y+tx*off
            if any(math.dist((px,py),q)<5.2 for q in pts): continue
            pts.append((px,py)); D.append((px,py,max(0.9,rmax*gg),op))
dR=d_of(seg(RL,cum(RL),0,1))
ds="".join(f'<circle cx="{f2(a)}" cy="{f2(b)}" r="{f2(r)}" opacity="{op}"/>' for a,b,r,op in D)
def mark(w): return f'<svg class="mark" width="{w}" height="{round(w*124/232)}" viewBox="-8 -12 232 124" aria-hidden="true"><g fill="var(--ink)">{ds}</g><path d="{dR}" fill="none" stroke="var(--brass)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
dso="".join(f'<circle cx="{f2(a)}" cy="{f2(b)}" r="{f2(r)}" style="animation-delay:{f2((a-14)/96*1.6)}s"/>' for a,b,r,op in D)
orb=f'<svg class="mk" width="84" viewBox="-8 -12 232 124"><g class="dots" fill="#F1ECE0">{dso}</g><path id="orblp" d="{dR}" fill="none" stroke="#C9A45C" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><circle r="5" fill="#C9A45C"><animateMotion dur="2.8s" repeatCount="indefinite"><mpath href="#orblp"/></animateMotion></circle></svg>'
html=open("/home/claude/gen/site_tpl5.html").read().replace("%%MARK_S%%",mark(46)).replace("%%MARK_L%%",mark(120)).replace("%%MARK_ORB%%",orb)
open("/home/claude/everworth/site/index.html","w").write(html); print(len(html))
