"""Saturn cloud map (bands advected through zonal jets + turbulence) and ring profile."""
import numpy as np, os
from scipy import ndimage as nd
from PIL import Image
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','textures')
rng=np.random.default_rng(4)
def srgb(h): 
    c=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def enc(c): c=np.clip(c,0,1);return np.where(c<=.0031308,c*12.92,1.055*np.power(np.maximum(c,1e-7),1/2.4)-.055)
G=192
def grid(sig,seed):
    g=np.random.default_rng(seed).standard_normal((G,G,G)).astype(np.float32);g=nd.gaussian_filter(g,sig,mode='wrap');return g/g.std()
def samp(g,P,k=1.): # P (...,3) in -1..1
    c=[((P[...,i]*.5*k+.5)*(G-1))%(G-1) for i in range(3)];return nd.map_coordinates(g,c,order=1,mode='wrap')
W,H=4096,2048
lon=(np.arange(W)+.5)/W*2*np.pi;lat=np.pi/2-(np.arange(H)+.5)/H*np.pi
LA,LO=np.meshgrid(lat,lon,indexing='ij');P=np.stack([np.cos(LA)*np.cos(LO),np.cos(LA)*np.sin(LO),np.sin(LA)],-1).astype(np.float32)
# storms: twist around centres (lat,lon deg, radius, turns)
def twist(P,la,lo,rad,turn):
    la,lo=np.radians([la,lo]);C=np.array([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],np.float32)
    d2=2-2*(P@C);a=turn*np.exp(-d2/rad**2);ca,sa=np.cos(a)[...,None],np.sin(a)[...,None]
    return P*ca+np.cross(C,P)*sa+C*((P@C)[...,None])*(1-ca)
storms=[]
for _ in range(9):
    storms.append((rng.choice([-1,1])*rng.uniform(14,62),rng.uniform(0,360),rng.uniform(.004,.010),rng.choice([-1,1])*rng.uniform(3,7)))
storms+=[(41,205,.017,4.5),(-36,120,.013,-4)]
psi=.0036*grid(5.5,1)+.0024*grid(2.6,2)+.0009*grid(1.4,3)
gr=np.gradient(psi);gr=[g*(G/2) for g in gr]
jets=np.random.default_rng(9)
jl=np.linspace(-np.pi/2,np.pi/2,400);jet=sum(jets.normal()*np.sin(k*jl+jets.random()*6.28)/k**.2 for k in range(6,26,2));jet=jet/np.abs(jet).max()*.034
print('advect',flush=True)
for st in storms: P=twist(P,*st)
for i in range(26):
    lt=np.arcsin(np.clip(P[...,2],-1,1));amp=.55+.45*np.cos(lt*9)
    gv=np.stack([samp(g,P) for g in gr],-1);v=np.cross(P,gv)*(amp*np.cos(lt)**.3)[...,None]*.030
    v[...,2]*=.6
    dl=np.interp(lt,jl,jet)+.0;P=P-v
    c,s=np.cos(dl),np.sin(dl);x=P[...,0]*c-P[...,1]*s;y=P[...,0]*s+P[...,1]*c
    P=np.stack([x,y,P[...,2]],-1);P/=np.linalg.norm(P,axis=-1,keepdims=True)
print('colour',flush=True)
P=np.stack([nd.zoom(np.pad(P[...,i],((0,0),(2,2)),'wrap'),(2,2),order=1)[:,4:-4] for i in range(3)],-1);P/=np.linalg.norm(P,axis=-1,keepdims=True)
lt=np.arcsin(np.clip(P[...,2],-1,1))
# band profile
L=np.linspace(-np.pi/2,np.pi/2,3000);r=np.random.default_rng(21)
def prof(n,seed): 
    q=np.random.default_rng(seed).standard_normal(3000);q=nd.gaussian_filter1d(q,3000/n);return (q-q.min())/(q.max()-q.min())
b=.56*prof(15,5)+.27*prof(52,2)+.17*prof(190,3);b=(b-b.min())/(b.max()-b.min());b=.5+(b-.5)*.92
cream,tan,brown,pale=[srgb(h) for h in('#DDBB8A','#CFA673','#B58A5A','#E8D0A3')]
stops=np.array([brown,tan,cream,pale,srgb('#EFDDB9')]);xs=[.05,.30,.55,.80,1.]
t=np.interp(lt,L,b)
f1=samp(grid(3.,31),P*np.array([.35,.35,7.],np.float32));f2=samp(grid(1.2,32),P*np.array([.4,.4,9.],np.float32),1.6)
t=np.clip(t+.030*f1+.016*f2,0,1)
col=np.stack([np.interp(t,xs,stops[:,i]) for i in range(3)],-1)
eq=np.exp(-(np.degrees(lt)/9)**2)[...,None];col=col*(1-.40*eq)+np.array([.86,.71,.47])*.40*eq
# grey-green pole + hexagon
lon2=(np.arange(W*2)+.5)/(W*2)*2*np.pi;LAT=(np.pi/2-(np.arange(H*2)+.5)/(H*2)*np.pi)[:,None]
co=np.pi/2-LAT;hexr=.21*np.cos(np.pi/6)/np.cos((lon2[None]%(np.pi/3))-np.pi/6)
pol=np.clip((np.degrees(lt)-55)/28,0,1)[...,None];col=col*(1-.42*pol)+np.array([.47,.45,.34])*.42*pol
hx=1/(1+np.exp((co-hexr)/.004));col*=(1-.22*hx-.25*np.exp(-((co-hexr)/.008)**2))[...,None]
sp=np.clip((-np.degrees(lt)-58)/28,0,1)[...,None];col=col*(1-.4*sp)+np.array([.42,.38,.30])*.4*sp
col=np.stack([nd.gaussian_filter(col[...,i],1.7,mode=('nearest','wrap')) for i in range(3)],-1);t=nd.gaussian_filter(t,5,mode=('nearest','wrap'))
Image.fromarray((enc(col)*255+rng.random(col.shape)).clip(0,255).astype(np.uint8)).save(f'{OUT}/saturn_albedo.png')
Image.fromarray((np.clip(t,0,1)*65535).astype(np.uint16)).save(f'{OUT}/saturn_height.png')

# ---------------- rings: radius in km, real boundaries
R0,R1=66900.,141500.;n=8192;km=np.linspace(R0,R1,n);r=np.random.default_rng(77)
def n1(sig,seed): q=nd.gaussian_filter1d(np.random.default_rng(seed).standard_normal(n),sig,mode='reflect');return q/q.std()
tex=.5*n1(110,1)+.6*n1(38,2)+.55*n1(13,3)+.4*n1(5,4)+.22*n1(2,5)
def reg(a,b,s=90): return 1/(1+np.exp(-(km-a)/s))*1/(1+np.exp((km-b)/s))
D,C,B1,B2,CD,A,F=reg(66900,74500,800),reg(74658,92000,160),reg(92000,104500,140),reg(104500,117580,120),reg(117580,122170,70),reg(122170,136775,80),np.exp(-((km-140180)/70)**2)
rl=np.clip(.55*n1(3.2,11)+.5*n1(9,12)+.45*n1(24,13),-2.2,2.2)            # fine ringlets
al=D*.012+C*(.09+.17*((km-74658)/17342).clip(0,1)+.05*rl.clip(-1.2,3))+B1*(.80+.09*rl)+B2*(.97+.018*rl)+CD*(.09+.05*n1(26,9))+A*(.62+.05*rl)+F*.45
al*=1-.97*np.exp(-((km-133589)/165)**4);al*=1-.9*np.exp(-((km-136505)/35)**4);al*=1-.92*np.exp(-((km-117750)/170)**4);al*=1-.7*np.exp(-((km-119950)/90)**2)
al*=1-.8*np.exp(-((km-87500)/110)**2);al*=1-.75*np.exp(-((km-77870)/90)**2);al=al.clip(0,.985)
ib=((km-92000)/12500).clip(0,1)
br=D*.2+C*(.27+.05*rl)+B1*(.42+.20*ib+.105*rl)+B2*(.70+.075*rl)+CD*(.30+.05*n1(20,4))+A*(.50+.035*rl-.05*((km-122170)/14600).clip(0,1))+F*.5
br=br.clip(.03,.92);wm=B1*(1-.35*ib)+B2*.62+C*.75+CD*.5+A*.34+D*.5
rc=np.stack([br,br*(.93-.085*wm+.004*n1(60,6)),br*(.83-.22*wm+.010*n1(80,7))],-1).clip(0,1)
out=np.concatenate([enc(rc),al[:,None]],-1);out=np.repeat(out[None],8,0)
Image.fromarray((out*255+rng.random(out.shape)*.98).clip(0,255).astype(np.uint8),'RGBA').save(f'{OUT}/rings.png');print('done')
