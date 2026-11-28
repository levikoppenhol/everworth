import json, os, math, random, importlib.util
R="/home/claude/everworth/project"
keep=open(R+"/canvas.json").read()
spec=importlib.util.spec_from_file_location("g","/home/claude/gen/gen.py"); g=importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
open(R+"/canvas.json","w").write(keep)
W,H=g.W,g.H; page=g.page; SUB=g.SUB
A='style="color: {{accent}}"'
GR='style="color: {{ground}}"'
f2=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
# ---------- loop geometry ----------
def lobe(side,a=96,cx=110,cy=50,sy=1.25,n=400):
    t0,t1=(-math.pi/2,math.pi/2) if side=="R" else (math.pi/2,3*math.pi/2)
    P=[]
    for i in range(n+1):
        t=t0+(t1-t0)*i/n; d=1+math.sin(t)**2
        P.append((cx+a*math.cos(t)/d, cy+sy*a*math.sin(t)*math.cos(t)/d))
    return P
def cum(P):
    c=[0]
    for i in range(1,len(P)): c.append(c[-1]+math.dist(P[i],P[i-1]))
    return c
def at(P,c,f):
    s=f*c[-1]; i=1
    while i<len(c)-1 and c[i]<s: i+=1
    u=(s-c[i-1])/max(c[i]-c[i-1],1e-9)
    x=P[i-1][0]+u*(P[i][0]-P[i-1][0]); y=P[i-1][1]+u*(P[i][1]-P[i-1][1])
    L=math.dist(P[i],P[i-1]); tx=(P[i][0]-P[i-1][0])/L; ty=(P[i][1]-P[i-1][1])/L
    return x,y,tx,ty
def d_of(pts): return "M"+" L".join(f"{f2(x)} {f2(y)}" for x,y in pts)
def seg(P,c,fa,fb,step=1.2):
    n=max(2,int((fb-fa)*c[-1]/step)+2)
    return [at(P,c,fa+(fb-fa)*i/(n-1))[:2] for i in range(n)]
def solid(P,sw=3.4,attr=A):
    c=cum(P); return f'<path d="{d_of(seg(P,c,0,1))}" fill="none" {attr} stroke="currentColor" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def dots(P,n=26,r=lambda f:1.7,m=0.035,attr=""):
    c=cum(P); o=[]
    for i in range(n):
        f=m+(1-2*m)*i/(n-1); x,y,_,_=at(P,c,f)
        o.append(f'<circle cx="{f2(x)}" cy="{f2(y)}" r="{f2(r(f))}" fill="currentColor"/>')
    return f'<g {attr}>'+"".join(o)+'</g>'
def mark(inner,w=210,vb="0 0 220 100",label="Loop that runs from a dotted half to a solid half"):
    vw,vh=[float(v) for v in vb.split()[2:]]
    return f'<svg width="{w}" height="{round(w*vh/vw)}" viewBox="{vb}" role="img" aria-label="{label}" style="flex: none">{inner}</svg>'
RL,LL=lobe("R"),lobe("L")
print("lobe len",cum(LL)[-1])
MONT="family=Montserrat:wght@300;400&family=Jost:wght@500"
COR="family=Cormorant+Garamond:wght@500;600&family=Jost:wght@500"
def low(sz=46): return f'<div style="font-size: {sz}px; font-weight: 300; letter-spacing: 0.14em; padding-left: 0.14em; line-height: 1">everworth</div>'
NAVY=("#14213D","#F1ECE0","#C9A45C"); BONE=("#F4F0E6","#14213D","#9A7430")
MF="'Montserrat', sans-serif"
B=[]
def add(fn,title,fq,cols,font,body,direction="column",gap=34): B.append((fn,title,fq,*cols,font,body,direction,gap))
# 1 precise
add("HV01.dc.html","08i-1 Precise",MONT,NAVY,MF,mark(dots(LL)+solid(RL))+'\n'+low())
# 2 emerging: dots grow toward the crossing
add("HV02.dc.html","08i-2 Emerging",MONT,NAVY,MF,mark(dots(LL,n=24,r=lambda f:0.8+1.7*(1-math.sin(math.pi*f)),m=0.05)+solid(RL))+'\n'+low())
# 3 ribbon
def ribbon(P):
    c=cum(P); up=[];dn=[]
    for i in range(241):
        f=i/240; x,y,tx,ty=at(P,c,f); w=1.4+5.0*math.sin(math.pi*f)**1.3
        up.append((x-ty*w/2,y+tx*w/2)); dn.append((x+ty*w/2,y-tx*w/2))
    return f'<path d="{d_of(up+dn[::-1])} Z" {A} fill="currentColor"/>'
add("HV03.dc.html","08i-3 Ribbon",MONT,NAVY,MF,mark(dots(LL,n=28,r=lambda f:1.5)+ribbon(RL))+'\n'+low())
# 4 noise to signal
random.seed(11); c=cum(LL); o=[]
for i in range(30):
    f=0.04+0.92*i/29; x,y,tx,ty=at(LL,c,f); amp=5.5*math.sin(math.pi*f)**1.4; j=random.gauss(0,1)*amp
    o.append(f'<circle cx="{f2(x-ty*j)}" cy="{f2(y+tx*j)}" r="1.6" fill="currentColor"/>')
for i in range(16):
    f=random.uniform(0.2,0.8); x,y,tx,ty=at(LL,c,f); j=random.choice([-1,1])*random.uniform(7,15)
    o.append(f'<circle cx="{f2(x-ty*j)}" cy="{f2(y+tx*j)}" r="1" fill="currentColor" opacity="0.55"/>')
add("HV04.dc.html","08i-4 Noise to signal",MONT,NAVY,MF,mark("<g>"+"".join(o)+"</g>"+solid(RL),vb="-6 -8 226 116",w=216)+'\n'+low())
# 5 dot to dash to line
c=cum(RL); Lr=c[-1]; pos=4.5; dl=0.1; o=[]
while pos<Lr:
    end=pos+dl
    if dl>34 or Lr-end<8: end=Lr
    o.append(f'<path d="{d_of(seg(RL,c,pos/Lr,end/Lr))}"/>')
    pos=end+4.6; dl=dl*1.55+0.9
add("HV05.dc.html","08i-5 Dot, dash, line",MONT,NAVY,MF,mark(dots(LL,n=26,r=lambda f:1.7)+f'<g {A} fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round">'+"".join(o)+'</g>')+'\n'+low())
# 6 growth: small dotted lobe, large solid lobe
Ls=lobe("L",a=62,cx=84); Rb=lobe("R",a=122,cx=84)
add("HV06.dc.html","08i-6 Growth",MONT,NAVY,MF,mark(dots(Ls,n=18,r=lambda f:1.6,m=0.05)+solid(Rb,3.6),vb="14 -8 200 116",w=224)+'\n'+low())
# 7 the node
add("HV07.dc.html","08i-7 The connecting point",MONT,NAVY,MF,mark(dots(LL)+solid(RL,3,attr="")+f'<circle cx="110" cy="50" r="6" {A} fill="currentColor"/>')+'\n'+low())
# 8 inline
add("HV08.dc.html","08i-8 Inline",MONT,NAVY,MF,
'<div style="font-size: 50px; font-weight: 300; letter-spacing: 0.14em; line-height: 1">ever</div>\n'+mark(dots(LL,n=20,r=lambda f:2.2,m=0.05)+solid(RL,4.6),w=96)+'\n<div style="font-size: 50px; font-weight: 300; letter-spacing: 0.14em; line-height: 1">worth</div>',"row",14)
# 9 light horizontal
add("HV09.dc.html","08i-9 Light, horizontal",MONT,BONE,MF,
mark(dots(LL)+solid(RL),w=150)+'\n<div style="width: 1px; height: 64px; background: currentColor; opacity: 0.25"></div>\n<div style="display: flex; flex-direction: column; gap: 12px">'+f'<div style="font-size: 44px; font-weight: 300; letter-spacing: 0.14em; line-height: 1">everworth</div>{SUB}</div>',"row",30)
# 10 emblem with serif caps
add("HV10.dc.html","08i-10 Emblem, serif",COR,("#12332A","#EFE7D6","#C9A45C"),"'Cormorant Garamond', serif",
mark('<circle cx="110" cy="110" r="104" fill="none" stroke="currentColor" stroke-width="1.2" opacity="0.5"/><g transform="translate(22 68) scale(0.8)">'+dots(LL,r=lambda f:1.9)+solid(RL,3.8)+'</g>',w=150,vb="0 0 220 220",label="Dotted-to-solid loop in a ring")+'\n<div style="font-size: 44px; font-weight: 600; letter-spacing: 0.22em; padding-left: 0.22em; line-height: 1">EVERWORTH</div>',"column",28)
NL=len(B)
# ---------- shield ----------
SH="M10 8 H86 V56 C86 82 68 98 48 110 C28 98 10 82 10 56 Z"
SHR="M10 8 H86 V62 A38 38 0 0 1 10 62 Z"
V=[(24,34),(36,80),(48,50),(60,80),(72,34)]
def wline(V,sw=2,attr=A): return f'<polyline points="{" ".join(f"{x},{y}" for x,y in V)}" fill="none" {attr} stroke="currentColor" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
def nodes(V,r=4.2,attr=A): return f'<g {attr}>'+"".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="currentColor"/>' for x,y in V)+'</g>'
def shield(inner,w=104,path=SH,sw=2.2,outline=True,label="Shield with a W drawn between connected nodes"):
    o=f'<path d="{path}" fill="none" stroke="currentColor" stroke-width="{sw}" stroke-linejoin="round"/>' if outline else ''
    return f'<svg width="{w}" height="{round(w*118/96)}" viewBox="0 0 96 118" role="img" aria-label="{label}" style="flex: none">{o}{inner}</svg>'
CG="'Cormorant Garamond', serif"
def word(sz=46,wt=600): return f'<div style="font-size: {sz}px; font-weight: {wt}; letter-spacing: 0.2em; padding-left: 0.2em; line-height: 1">EVERWORTH</div>'
def hlock(m,sz=44,divider=True):
    d='\n<div style="width: 1px; height: 76px; background: currentColor; opacity: 0.25"></div>' if divider else ''
    return m+d+f'\n<div style="display: flex; flex-direction: column; gap: 14px"><div style="font-size: {sz}px; font-weight: 600; letter-spacing: 0.2em; line-height: 1">EVERWORTH</div>{SUB}</div>'
LG=("#F4F0E6","#12332A","#8A6A2B"); DG=("#12332A","#EFE7D6","#C9A45C")
std=wline(V)+nodes(V)
add("SN01.dc.html","07i-1 Refined, with divider",COR,LG,CG,hlock(shield(std,92)),"row",30)
add("SN02.dc.html","07i-2 Stacked, light",COR,LG,CG,shield(std,112)+'\n'+word()+'\n'+SUB,"column",24)
add("SN03.dc.html","07i-3 Stacked, deep green",COR,DG,CG,shield(std,112)+'\n'+word()+'\n'+SUB,"column",24)
add("SN04.dc.html","07i-4 Solid shield",COR,LG,CG,hlock(shield(f'<path d="{SH}" fill="currentColor"/>'+wline(V,2,GR)+nodes([V[0],V[1],V[3],V[4]],4.2,GR)+nodes([V[2]],5,A),92,outline=False)),"row",30)
inner_sh="M15.5 13.5 H80.5 V56 C80.5 78.5 65 93 48 103.6 C31 93 15.5 78.5 15.5 56 Z"
add("SN05.dc.html","07i-5 Engraved double line",COR,NAVY,CG,shield(f'<path d="{inner_sh}" fill="none" stroke="currentColor" stroke-width="0.8" opacity="0.7"/>'+wline([(27,36),(37.5,78),(48,51),(58.5,78),(69,36)])+nodes([(27,36),(37.5,78),(48,51),(58.5,78),(69,36)],3.8),112,sw=2.4)+'\n'+word()+'\n'+SUB,"column",24)
faint="".join(f'<circle cx="{x}" cy="{y}" r="2" fill="currentColor" opacity="0.38"/>' for x,y in [(48,22),(22,20),(74,20),(19,52),(77,52),(48,68),(48,96),(34,92),(62,92),(30,58),(66,58),(48,36),(60,60),(36,60),(24,70),(72,70)])
add("SN06.dc.html","07i-6 Pattern in the noise",COR,LG,CG,hlock(shield(faint+std,92,label="Shield with scattered points and a W connecting five of them")),"row",30)
VT=[(26,8),(37,72),(48,38),(59,72),(70,8)]
add("SN07.dc.html","07i-7 W anchored in the frame",COR,DG,CG,shield(wline(VT)+nodes(VT),112)+'\n'+word()+'\n'+SUB,"column",24)
VR=[(24,32),(36,76),(48,48),(60,76),(72,32)]
hollow=nodes(VR,5,A)+nodes(VR,2.6,GR)
add("SN08.dc.html","07i-8 Rounded, open nodes",COR,LG,CG,hlock(shield(wline(VR,1.8)+hollow,92,path=SHR,sw=1.8)),"row",30)
add("SN09.dc.html","07i-9 The key connection",COR,LG,CG,shield(wline(V,2,"")+nodes([V[0],V[1],V[3],V[4]],3.2,"")+nodes([V[2]],6,A),112)+'\n'+word()+'\n'+SUB,"column",24)
rule='<div style="width: 44px; height: 1px; background: {{accent}}"></div>'
add("SN10.dc.html","07i-10 Oxblood, ruled",COR,("#4A1620","#F3EBDD","#C9A45C"),CG,shield(std,112)+'\n'+word()+f'\n<div style="display: flex; align-items: center; gap: 16px">{rule}{SUB}{rule}</div>',"column",24)
idx=json.loads(keep)
for i,b in enumerate(B):
    f,title=b[0],b[1]
    open(os.path.join(R,f),"w").write(page(title,*b[2:]))
    base=5220 if i<NL else 6720; k=i if i<NL else i-NL
    idx["boards"][f]={"x":(k%5)*(W+80),"y":base+(k//5)*(H+120),"w":W,"h":H,"title":title}
    idx["order"].append(f)
idx["notes"]["hv"]={"x":0,"y":4920,"text":"08i Hidden to visible — 10 refinements","kind":"title1","maxW":3920}
idx["notes"]["sn"]={"x":0,"y":6420,"text":"07i Shield with connected nodes — 10 refinements","kind":"title1","maxW":3920}
idx["title"]="Everworth logo variations"
json.dump(idx,open(os.path.join(R,"canvas.json"),"w"),indent=1)
print(json.dumps([{"as":"project/"+b[0],"path":R+"/"+b[0]} for b in B]+[{"as":"project/canvas.json","path":R+"/canvas.json"}]))
