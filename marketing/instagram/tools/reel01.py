"""Reel: raw concrete -> white line drawing -> flash -> finished kitchen -> details -> end card. Run from repo root: python3 marketing/instagram/tools/reel01.py out.mp4"""
import cv2,numpy as np,subprocess,sys,os,wave,tempfile
from multiprocessing import Pool
A='marketing/instagram/assets/reel01/';W,H,FPS=1080,1920,30
def up(n):
    im=cv2.imread(A+n+'.jpg');h,w=im.shape[:2]
    im=cv2.resize(im,(w*2,h*2),interpolation=cv2.INTER_LANCZOS4)
    return cv2.addWeighted(im,1.45,cv2.GaussianBlur(im,(0,0),2.2),-.45,0)
def ease(x): x=np.clip(x,0,1);return x*x*(3-2*x)
def cam(im,z,cx=.5,cy=.5):
    h,w=im.shape[:2];s=max(W/w,H/h)*z;vw,vh=W/s,H/s
    x=(w-vw)*cx;y=(h-vh)*cy
    return cv2.warpAffine(im,np.float32([[s,0,-x*s],[0,s,-y*s]]),(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def timemap(h,w):
    """0..1 = when each pixel's line is drawn; coordinates in the 768x1376 source."""
    X,Y=np.meshgrid(np.linspace(0,768,w),np.linspace(0,1376,h));X=X.astype('f4');Y=Y.astype('f4')
    T=.02+.36*X/768+.05*np.sin(Y/90)**2                      # cabinets, left to right
    c=Y<(240+X*.1);T[c]=(.02+.25*X/768)[c]                    # ceiling
    def box(x0,x1,y0,y1,t0,t1,axis='y'):
        m=(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1);v=(Y-y0)/(y1-y0) if axis=='y' else (X-x0)/(x1-x0);T[m]=(t0+(t1-t0)*v)[m]
    box(20,148,560,835,.22,.36);box(525,692,350,745,.36,.5)   # ovens, window + curtain
    box(150,690,662,770,.34,.5,'x');box(410,508,590,735,.42,.52)
    p=np.array([[174,790],[430,762],[668,762],[668,1100],[420,1190],[174,1100]],np.float32)
    m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[(p*[w/768,h/1376]).astype(int)],1);m=m>0
    T[m]=(.5+.2*(Y-762)/420)[m]                               # island
    box(385,540,715,792,.66,.72,'x');box(424,714,780,1175,.7,.86)
    for i,(x,y0,y1) in enumerate([(363,112,535),(444,168,548),(509,210,560)]): box(x-17,x+17,y0,y1,.82+.04*i,.92+.04*i)
    return T
SHOTS=[('build',6.0),('wide',2.2),('d1',1.6),('d3b',1.6),('d2',1.6),('d4',1.5),('d5',1.7),('end',3.8)]
MOVE={'wide':((1.12,.5,.5),(1.2,.5,.52)),'d1':((1.14,.1,.5),(1.14,.9,.5)),'d3b':((1.14,.5,.0),(1.16,.5,.75)),'d2':((1.05,.5,.4),(1.2,.6,.45)),'d4':((1.14,.5,.95),(1.14,.5,.05)),'d5':((1.2,.9,.5),(1.12,.1,.5)),'end':((1.16,.5,.5),(1.0,.5,.5))}
def segment(a):
    name,dur,path=a;cv2.setNumThreads(1);n=round(dur*FPS)
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-threads','1','-crf','17','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
    if name=='build':
        raw=up('raw2');g=cv2.cvtColor(cv2.imread(A+'line.jpg'),6).astype('f4')
        m=np.clip((g-cv2.GaussianBlur(g,(0,0),7)-22)/60,0,1);m[:180,740:]=0
        h,w=raw.shape[:2];m=np.clip(cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC),0,1);T=timemap(h,w)
    else: im=up('fin2' if name in('wide','end') else name)
    if name=='end': e=cv2.imread(A+'end.png',-1).astype('f4');ea=e[...,3:]/255
    for i in range(n):
        t=i/FPS;u=i/max(1,n-1)
        if name=='build':
            z=1.0+.12*ease(t/dur);p=(t-.9)/4.2
            f=cam(raw,z).astype('f4')*(1-.3*ease((t-.6)/1.2))
            r=np.clip((p*1.04-T)/.015,0,1)*m;tip=r*np.exp(-np.clip(p*1.04-T,0,1)/.03)
            pulse=1+.5*ease((t-5.2)/.5)
            r,tip=cam(r,z),cam(tip,z)
            glow=cv2.resize(cv2.GaussianBlur(cv2.resize(r*.55+tip*2.2,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),4),(W,H))
            r=np.clip(r,0,1)[...,None]*.95
            f=f*(1-r)+255*r+glow[...,None]*np.float32([150,185,215])*pulse
            f+=255*ease((t-5.65)/.33)
        else:
            (z0,x0,y0),(z1,x1,y1)=MOVE[name];k=u if name!='wide' else 1-(1-u)**2
            f=cam(im,z0+(z1-z0)*k,x0+(x1-x0)*k,y0+(y1-y0)*k).astype('f4')
            if name=='wide': f+=255*(1-ease(t/.55))
            if name=='end':
                q=ea*ease((t-.9)/.7);f=f*(1-q)+e[...,:3]*q
        ff.stdin.write(f.clip(0,255).astype('uint8').tobytes())
    ff.stdin.close();ff.wait();return path
def audio(path,total):
    sr=44100;t=np.arange(int(total*sr))/sr;y=np.zeros_like(t);rng=np.random.default_rng(1)
    for k,ch in enumerate([(110,164.8,220,277.2),(92.5,138.6,185,220,277.2),(73.4,146.8,185,220),(82.4,164.8,207.7,246.9)]*2):
        s=k*3.0;e=np.clip((t-s)/1.2,0,1)*np.clip((s+3.9-t)/1.4,0,1)
        for f in ch:
            for d in(.998,1.003): y+=e*np.sin(2*np.pi*f*d*t+rng.random()*6)*.03*(110/f)**.35
    noise=rng.normal(size=t.size);lp=np.convolve(noise,np.ones(24)/24,'same')
    y+=lp*.5*np.clip((t-4.4)/1.5,0,1)**3*(t<5.98)                                # riser
    b=t-5.95;on=b>0;y+=on*np.sin(2*np.pi*(46*b+9*(1-np.exp(-b*9))))*np.exp(-np.clip(b,0,9)*2.6)*.5   # impact
    c=6.0
    for f0 in [2.2,1.6,1.6,1.6,1.5,1.7]:
        c+=f0;b=t-c;y+=lp*.22*np.exp(-(b/.09)**2)
        y+=(b>0)*np.sin(2*np.pi*880*b)*np.exp(-np.clip(b,0,9)*5)*.025
    y*=np.clip(t/.6,0,1)*np.clip((total-t)/1.3,0,1);y=np.tanh(y*1.5)*.7
    with wave.open(path,'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((y*32767).astype('<i2').tobytes())
if __name__=='__main__':
    out=sys.argv[1];d=tempfile.mkdtemp();J=[(n,s,f'{d}/{i}.mp4') for i,(n,s) in enumerate(SHOTS)]
    with Pool(4) as p: P=p.map(segment,J,chunksize=1)
    open(d+'/l.txt','w').write(''.join(f"file '{x}'\n" for x in P));audio(d+'/a.wav',sum(s for _,s in SHOTS))
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',d+'/l.txt','-i',d+'/a.wav','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',out],check=True)
