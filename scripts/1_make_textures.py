"""Generates every PBR map used by the ship (tileable) - albedo, height, roughness/metal."""
import numpy as np, os
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','textures')
N=4096
rng=np.random.default_rng(11)

def noise(n,cells,octaves=5,gain=.5,ax=(1,1),seed=0):
    """tileable value noise, 0..1"""
    r=np.random.default_rng(seed); out=np.zeros((n,n),np.float32); a=1;t=0
    for o in range(octaves):
        cy,cx=int(cells*ax[0]*2**o),int(cells*ax[1]*2**o)
        cy=max(1,min(cy,n));cx=max(1,min(cx,n))
        g=r.random((cy,cx),dtype=np.float32)
        yy=np.arange(n)*cy/n; xx=np.arange(n)*cx/n
        def lerp(g,c,axis):
            i=np.floor(c).astype(int); f=(c-i).astype(np.float32); f=f*f*(3-2*f)
            m=g.shape[axis]; A=np.take(g,i%m,axis); B=np.take(g,(i+1)%m,axis)
            f=f[:,None] if axis==0 else f[None,:]
            return A*(1-f)+B*f
        out+=a*lerp(lerp(g,yy,0),xx,1); t+=a; a*=gain
    out/=t
    lo,hi=np.percentile(out,[1,99]); return np.clip((out-lo)/(hi-lo),0,1)

def save(name,col,h,rough,metal):
    c=np.clip(col,0,1); s=np.where(c<=.0031308,c*12.92,1.055*np.power(np.maximum(c,1e-6),1/2.4)-.055)
    Image.fromarray((s*255+rng.random(s.shape)*.9).clip(0,255).astype(np.uint8)).save(f'{OUT}/{name}_albedo.png')
    Image.fromarray((np.clip(h,0,1)*65535).astype(np.uint16)).save(f'{OUT}/{name}_height.png')
    rm=np.stack([np.zeros_like(rough),rough,metal],-1)
    Image.fromarray((np.clip(rm,0,1)*255).astype(np.uint8)).save(f'{OUT}/{name}_roughmetal.png')
    print(name,'ok',flush=True)

def split(x,y,w,h,mn,mx,r,out):
    big=max(w,h)
    if big>mx or (big>mn*2.2 and r.random()<.55):
        f=r.choice([.33,.5,.5,.4,.6,.67])
        if w>=h*r.uniform(.8,1.25):
            k=int(w*f)
            if k>mn*.6 and w-k>mn*.6:
                split(x,y,k,h,mn,mx,r,out);split(x+k,y,w-k,h,mn,mx,r,out);return
        else:
            k=int(h*f)
            if k>mn*.6 and h-k>mn*.6:
                split(x,y,w,k,mn,mx,r,out);split(x,y+k,w,h-k,mn,mx,r,out);return
    out.append((x,y,w,h))

def weather(seed,scr=1500,pits=900):
    img=Image.new('L',(N,N),0);d=ImageDraw.Draw(img);r=np.random.default_rng(seed)
    for _ in range(scr):
        x,y=r.random(2)*N;a=r.random()*6.28;l=r.exponential(90)+15
        d.line([x,y,x+np.cos(a)*l,y+np.sin(a)*l],fill=int(r.integers(50,230)),width=1)
    scratch=nd.gaussian_filter(np.asarray(img,np.float32)/255,.7)
    pit=np.zeros((N,N),np.float32)
    for _ in range(pits):
        R=int(min(26,2+r.exponential(3.5)));x,y=r.integers(R*2+1,N-R*2-1,2)
        yy,xx=np.mgrid[-R*2:R*2+1,-R*2:R*2+1];q=np.sqrt(xx**2+yy**2)/R*(1+.25*np.sin(3*np.arctan2(yy,xx)+r.random()*6))
        prof=np.where(q<1,-(1-q**2),.35*np.exp(-((q-1.12)/.2)**2))
        pit[y-R*2:y+R*2+1,x-R*2:x+R*2+1]+=prof
    return scratch,pit

def font(s):
    for f in('/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf','/System/Library/Fonts/Helvetica.ttc'):
        if os.path.exists(f): return ImageFont.truetype(f,s)
    return ImageFont.load_default()

def hull(name,seed,mn,mx,tones,dark_p,accent_p,metal_all=0.):
    r=np.random.default_rng(seed); rects=[]
    # rows/cols wrap at tile border because the border is itself a seam
    split(0,0,N,N,mn,mx,r,rects)
    base=np.zeros((N,N,3),np.float32);H=np.full((N,N),.5,np.float32);R=np.zeros((N,N),np.float32);M=np.zeros((N,N),np.float32);edge=np.zeros((N,N),np.float32)
    ink=Image.new('RGBA',(N,N),(0,0,0,0));dr=ImageDraw.Draw(ink)
    words=['NO STEP','CAUTION','ISV-01','AIRLOCK 4','LOX','DANGER','HATCH 12','LIFT HERE','RCS','PWR 270V','DO NOT PAINT','RESCUE','GND','D2 / HE3','VENT','A-113','B-07']
    for (x,y,w,h) in rects:
        s=np.s_[y:y+h,x:x+w]
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
        dx=np.minimum(xx,w-1-xx);dy=np.minimum(yy,h-1-yy);e=np.minimum(dx,dy)
        t=np.array(tones[r.integers(len(tones))])*r.uniform(.94,1.04);kind=r.random()
        m=metal_all;ro=r.uniform(.42,.68)
        if kind<dark_p: t=np.array([.055,.057,.062])*r.uniform(.6,1.8);ro=r.uniform(.4,.6)
        elif kind<dark_p+accent_p: t=np.array([[.30,.16,.075],[.42,.30,.15],[.17,.10,.06]][r.integers(3)]);m=.75;ro=.4
        elif r.random()<.05: t=np.array([.40,.405,.42]);m=.9;ro=r.uniform(.3,.45)
        lv=r.choice([0,0,.03,.06,-.04]); hh=np.full((h,w),.5+lv,np.float32)
        g=np.clip(e/5,0,1); hh=hh*g+.28*(1-g)                         # seam groove w/ chamfer
        c=np.ones((h,w,3),np.float32)*t; rr=np.full((h,w),ro,np.float32);mm=np.full((h,w),m,np.float32)
        hh+=.035*np.sin(np.pi*xx/max(w-1,1))*np.sin(np.pi*yy/max(h-1,1))*r.uniform(-1,1)*min(1,min(w,h)/300)     # thin sheet bows a little between its frames
        for _ in range(int(r.integers(0,3)) if min(w,h)>160 else 0):                                              # butt joints without a change of paint
            k=r.uniform(.2,.8);l=np.exp(-(((xx-w*k) if r.random()<.5 else (yy-h*k))/1.6)**2);hh-=.13*l;c*=(1-.42*l)[...,None]
        # rivets
        if r.random()<.75 and min(w,h)>70:
            sp=int(r.choice([22,30,40]));off=14
            rv=np.zeros((h,w),np.float32)
            for px in range(off,w-off+1,sp):
                for py in(off,h-off): rv[min(py,h-1),min(px,w-1)]=1
            for py in range(off,h-off+1,sp):
                for px in(off,w-off): rv[min(py,h-1),min(px,w-1)]=1
            rv=nd.gaussian_filter(rv,2.2);rv/=rv.max()+1e-6
            hh+=.09*np.clip(rv*1.4,0,1);c*=(1-.35*np.clip(nd.gaussian_filter(rv,2.5)*3-rv*1.5,0,1))[...,None]
        q=r.random()
        def sub(fx,fy,fw,fh): 
            return int(w*fx),int(h*fy),max(8,int(w*fw)),max(8,int(h*fh))
        if min(w,h)>120:
            if q<.22:   # rounded hatch groove
                a,b,ww,hh2=sub(.18,.18,.64,.64);rad=min(ww,hh2)*.18
                qx=np.abs(xx-a-ww/2)-ww/2+rad;qy=np.abs(yy-b-hh2/2)-hh2/2+rad
                sd=np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-rad
                l=np.exp(-(sd/2.6)**2);hh-=.2*l;c*=(1-.75*l)[...,None];hh+=.04*(sd<0)
            elif q<.40: # louvres
                a,b,ww,hh2=sub(r.uniform(.1,.4),r.uniform(.1,.4),r.uniform(.3,.5),r.uniform(.25,.5))
                ins=(xx>a)&(xx<a+ww)&(yy>b)&(yy<b+hh2);ph=((yy-b)%16)/16
                hh=np.where(ins,.36+.16*ph,hh);c=np.where(ins[...,None],c*(.25+.75*ph)[...,None],c)
            elif q<.62: # raised boxes
                for _ in range(r.integers(1,5)):
                    a,b,ww,hh2=sub(r.uniform(.08,.7),r.uniform(.08,.7),r.uniform(.06,.24),r.uniform(.06,.24))
                    ed=np.minimum(np.minimum(xx-a,a+ww-xx),np.minimum(yy-b,b+hh2-yy));u=np.clip(ed/5,0,1)
                    hh+=.2*u;k=r.choice([.5,.8,1.05,.25]);c=np.where((ed>0)[...,None],c*k,c)
                    c*=(1-.55*np.exp(-(np.minimum(ed,0)/7)**2)*(ed<0))[...,None]
            elif q<.66: # mechanical recess
                a,b,ww,hh2=sub(.15,.2,.7,.6);ins=(xx>a)&(xx<a+ww)&(yy>b)&(yy<b+hh2)
                blk=r.random((h//14+1,w//90+1)).repeat(14,0)[:h].repeat(90,1)[:,:w]*np.clip((yy%14)/4,0,1)
                hh=np.where(ins,.15+.3*blk,hh);c=np.where(ins[...,None],np.array([.10,.10,.105])*(.35+blk[...,None]),c);mm=np.where(ins,.8,mm)
        if r.random()<.28 and w>150 and h>60:
            red=r.random()<.35;f=font(int(r.integers(16,34)));tx=words[r.integers(len(words))]
            px,py=x+int(w*r.uniform(.08,.4)),y+int(h*r.uniform(.12,.75));colr=(150,28,14,220) if red else (22,22,24,210)
            dr.text((px,py),tx,font=f,fill=colr)
            if red: 
                bb=dr.textbbox((px,py),tx,font=f);dr.rectangle([bb[0]-5,bb[1]-4,bb[2]+5,bb[3]+4],outline=colr,width=2)
        base[s]=c;H[s]=hh;R[s]=rr;M[s]=mm;edge[s]=e
    ink=np.asarray(ink,np.float32)/255;a=ink[...,3:]*(noise(N,60,3,seed=seed+9)[...,None]>.22);base=base*(1-a)+(ink[...,:3]**2.2)*a
    n1=noise(N,6,7,.6,seed=seed+1);n2=noise(N,24,6,.62,seed=seed+2);st=noise(N,10,5,.55,ax=(.35,9),seed=seed+3)
    scratch,pit=weather(seed+4)
    grime=np.exp(-edge/26)*(.35+.9*n2)+np.clip(st-.62,0,1)*1.1*n1+np.clip(n1-.6,0,1)*.6
    grime=np.clip(grime,0,1)
    base*=(1-.50*grime)[...,None];base+=(np.array([.055,.036,.02])*.8)*(np.clip(st-.66,0,1)*n2*1.4)[...,None]
    base*=(.86+.24*n2)[...,None]; seam=np.exp(-(edge/3.2)**2); base*=(1-.88*seam)[...,None]
    wear=.55*np.clip(np.exp(-((edge-7)/3)**2)*(n2-.68)*3,0,1); base=base*(1-wear[...,None])+np.array([.5,.5,.51])*wear[...,None]
    base+=scratch[...,None]*.07; base*=(1+.35*np.minimum(pit,0))[...,None]
    M=np.clip(M+wear*.8,0,1);R=np.clip(R+.22*(n2-.5)+.25*grime-.12*scratch,.18,.95)
    H=H+pit*.10+(n2-.5)*.012-scratch*.012
    save(name,base,H,R,M)

def tiles():
    """ceramic TPS tiles, running bond"""
    r=np.random.default_rng(5);rows=16;cols=16;hh=N//rows;ww=N//cols
    base=np.zeros((N,N,3),np.float32);H=np.zeros((N,N),np.float32);edge=np.zeros((N,N),np.float32);R=np.full((N,N),.8,np.float32)
    ink=Image.new('L',(N,N),0);dr=ImageDraw.Draw(ink);f=font(17)
    yy,xx=np.mgrid[0:hh,0:ww].astype(np.float32);e0=np.minimum(np.minimum(xx,ww-1-xx),np.minimum(yy,hh-1-yy))
    for i in range(rows):
        for j in range(cols):
            q=r.random();t=np.array([.64,.63,.60])*r.uniform(.72,1.08)
            if q<.05:t=np.array([.05,.05,.054])*r.uniform(.7,1.6)
            elif q<.16:t=np.array([.33,.33,.325])*r.uniform(.8,1.2)
            tx,ty=r.uniform(-1,1,2);tile=np.ones((hh,ww,3),np.float32)*t
            h=.55+.025*(tx*(xx/ww-.5)+ty*(yy/hh-.5))+r.uniform(-.03,.03);g=np.clip(e0/7,0,1);h=h*g+.18*(1-g)
            xs=(np.arange(ww)+j*ww+(i%2)*ww//2)%N;ys=np.arange(hh)+i*hh;ix=np.ix_(ys,xs)
            base[ix]=tile;H[ix]=h;edge[ix]=e0
            if r.random()<.5: dr.text(((j*ww+(i%2)*ww//2+20)%(N-90),i*hh+hh-34),f'{r.integers(100,999)}-{r.integers(10,99)}',font=f,fill=130)
    ink=np.asarray(ink,np.float32)/255
    # hairline cracks = zero crossings of noise, sparse
    c=noise(N,14,5,.6,seed=77);cr=np.exp(-((c-.5)/.0045)**2)*(noise(N,8,3,seed=78)>.66)
    n1=noise(N,5,7,.6,seed=71);n2=noise(N,30,6,.62,seed=72);st=noise(N,9,5,.55,ax=(.4,8),seed=73);sc,p=weather(74,900,700)
    gr=np.clip(np.exp(-edge/20)*(.25+.8*n2)+np.clip(n1-.55,0,1)*.9+np.clip(st-.68,0,1),0,1)
    base*=(1-.5*gr)[...,None]*(.85+.25*n2)[...,None];base*=(1-.8*np.exp(-(edge/4)**2))[...,None];base*=(1-.6*cr)[...,None];base*=(1-.6*ink)[...,None]
    base+=np.array([.05,.03,.012])*(np.clip(n1-.6,0,1)*n2)[...,None]
    save('tps',base,H+p*.12-cr*.12+(n2-.5)*.02,np.clip(.72+.2*n2-.15*sc,0,1),np.zeros((N,N),np.float32))

def quilt():
    """white beta-cloth insulation blanket: pillowed cells, stitching, wrinkles"""
    k=8;s=N//k;yy,xx=np.mgrid[0:N,0:N].astype(np.float32);u=(xx%s)/s;v=(yy%s)/s
    pil=(np.sin(np.pi*u)*np.sin(np.pi*v))**.45
    w1=noise(N,18,6,.6,seed=31);w2=np.abs(noise(N,26,4,.55,seed=32)-.5)*2;pk=np.exp(-np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))*14)
    H=.25+.4*pil+.18*(w1-.5)+.16*pk*(1-w2)
    ed=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))*s
    stitch=((np.abs(ed-9)<2)&((((xx+yy)//9)%2)==0)).astype(np.float32)
    n=noise(N,5,7,.6,seed=33);t=np.random.default_rng(3).uniform(.9,1.05,(k,k)).repeat(s,0).repeat(s,1).astype(np.float32)
    b=np.ones((N,N,3),np.float32)*np.array([.68,.675,.655])*t[...,None]
    g=np.clip(np.exp(-ed/14)*.6+np.clip(n-.55,0,1),0,1);b*=(1-.45*g)[...,None];b=b*(1-stitch[...,None]*.6)+np.array([.35,.24,.1])*stitch[...,None]*.6
    save('quilt',b,H,np.clip(.55+.2*w1,0,1),np.zeros((N,N),np.float32))

def radiator():
    """dark carbon heat-rejection panel: ribs, cross-bars, copper coolant pipes"""
    yy,xx=np.mgrid[0:N,0:N].astype(np.float32);p=32
    rib=.5+.5*np.cos(xx/p*2*np.pi);H=.2+.18*rib;n=noise(N,8,7,.6,seed=41);n2=noise(N,50,4,seed=42)
    b=np.ones((N,N,3),np.float32)*np.array([.05,.051,.054])*(.35+.9*rib)[...,None]*(.7+.6*n)[...,None];M=np.full((N,N),.35,np.float32);R=.5+.2*n2
    def bar(c,axis,w,h,col,met,rnd=False):
        nonlocal H,b,M,R
        q=(yy if axis==0 else xx);d=np.abs((q-c+N/2)%N-N/2)
        pr=np.sqrt(np.maximum(1-(d/w)**2,0)) if rnd else np.clip((w-d)/4,0,1);ins=d<w
        H=np.where(ins,np.maximum(H,.3+h*pr),H*(1-.25*np.exp(-(d-w)/12)*(d>=w)));cc=np.array(col)*(.75+.5*n[...,None])
        b=np.where(ins[...,None],cc,b*(1-.5*np.exp(-(np.maximum(d-w,0))/10))[...,None]);M=np.where(ins,met,M);R=np.where(ins,.35+.2*n2,R)
    for i in range(4):
        c=(i+.5)*N/4
        bar(c-60,0,26,.25,[.17,.17,.18],.9);bar(c+60,0,26,.25,[.17,.17,.18],.9);bar(c,0,17,.32,[.50,.24,.12],1,True)
        bar(c,1,30,.38,[.22,.22,.23],.9)
    save('radiator',b,H,R,M)

def wing():
    """woven light-grey heat-rejection / PV blanket used on the big wings: 8x8 cells with fine grid"""
    r=np.random.default_rng(8);k=8;s=N//k;yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
    t=r.uniform(.62,1.12,(k,k)).repeat(s,0).repeat(s,1).astype(np.float32);u=xx%s;v=yy%s;ed=np.minimum(np.minimum(u,s-1-u),np.minimum(v,s-1-v))
    f=16;g1=np.minimum(xx%f,yy%f);fine=(g1<2).astype(np.float32);n=noise(N,6,7,.6,seed=51);n2=noise(N,40,5,seed=52)
    b=np.ones((N,N,3),np.float32)*np.array([.36,.365,.385])*t[...,None]*(1-.42*fine)[...,None]*(.78+.4*n)[...,None]
    bus=(np.abs((yy%s)-s/3)<3)|(np.abs((yy%s)-2*s/3)<3);b=np.where(bus[...,None],[.55,.52,.45],b)
    seam=ed<7;b=np.where(seam[...,None],np.array([.34,.19,.09])*(.6+.7*n2[...,None]),b)
    pil=np.clip(ed/90,0,1)**.5;H=.3+.3*pil+.05*(n2-.5)-.05*fine+.25*seam
    save('wing',b,H,np.where(seam,.4,.33+.25*n2),np.where(seam,.9,.45).astype(np.float32))

def solar():
    k=8;s=N//k;yy,xx=np.mgrid[0:N,0:N].astype(np.float32);u=xx%s-s/2;v=yy%s-s/2
    ins=(np.abs(u)<s/2-8)&(np.abs(v)<s/2-8)&(np.abs(u)+np.abs(v)<s*.9);t=np.random.default_rng(6).uniform(.7,1.25,(k,k)).repeat(s,0).repeat(s,1)
    b=np.where(ins[...,None],np.array([.010,.014,.05])*t[...,None],[.45,.45,.47]);fg=(yy%12<1.6)&ins;b=np.where(fg[...,None],b*1.9+.012,b)
    bus=((np.abs(u-s/6)<2.5)|(np.abs(u+s/6)<2.5))&ins;b=np.where(bus[...,None],[.55,.42,.2],b)
    save('solar',b.astype(np.float32),np.where(ins,.5,.42).astype(np.float32),np.where(ins,.16,.4).astype(np.float32),np.where(bus,1,np.where(ins,.1,.8)).astype(np.float32))

if __name__=='__main__':
    W=[(.585,.58,.565),(.61,.605,.59),(.56,.558,.548),(.535,.535,.53)]
    import sys
    from multiprocessing import Pool
    jobs=[(hull,('hull',21,95,620,W,.018,.012)),(hull,('hullb',35,60,360,[(.40,.403,.41),(.44,.44,.44),(.36,.363,.372),(.49,.488,.478)],.05,.03)),
          (tiles,()),(quilt,()),(radiator,()),(wing,()),(solar,())]
    jobs=[j for j in jobs if len(sys.argv)<2 or (j[1][0] if j[1] else j[0].__name__) in sys.argv[1:]]
    with Pool(3) as p: [a.get() for a in [p.apply_async(f,a) for f,a in jobs]]
