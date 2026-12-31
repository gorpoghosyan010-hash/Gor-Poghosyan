"""Reel: bare yard -> white line drawing -> flash -> finished pool -> details -> dusk lights -> end card. No audio. Run from repo root: python3 marketing/instagram/tools/reel02.py out.mp4"""
import cv2,numpy as np,subprocess,sys,tempfile
from multiprocessing import Pool
import reel01 as R
from reel01 import up,cam,ease,W,H,FPS
R.A=A='marketing/instagram/assets/reel02/'
def grid(h,w):
    X,Y=np.meshgrid(np.linspace(0,768,w),np.linspace(0,1376,h));return X.astype('f4'),Y.astype('f4')
def poly(h,w,p):
    m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[(np.float32(p)*[w/768,h/1376]).astype(int)],1);return m>0
def timemap(h,w):
    X,Y=grid(h,w);T=.45+.2*np.clip((Y-735)/600,0,1)                         # deck joints
    def put(m,v): T[m]=v[m] if hasattr(v,'shape') else v
    put(poly(h,w,[[300,728],[560,728],[768,930],[768,1252],[0,1252],[0,1060]]),.02+.36*(Y-728)/520)   # pool
    put(poly(h,w,[[500,1012],[768,1012],[768,1238],[535,1238]]),.36+.12*(Y-1012)/226)  # steps
    put((Y>670)&(Y<835)&(X<282),.6+.14*X/282)                                 # loungers
    put((Y>540)&(Y<728)&(X>308)&(X<556),.72+.14*(Y-540)/188)                  # pergola
    put((X>556)&(Y<840)&(Y>560)&((Y<790)|(X>690)),.84+.13*(X-556)/212)       # plants
    put((X>225)&(X<290)&(Y>670)&(Y<722),.84);return T
SHOTS=[('build',6.0),('wide',2.4),('d1',1.6),('d3',1.7),('d2',1.6),('d4',1.6),('dusk',2.8),('end',3.6)]
MOVE={'wide':((1.12,.5,.6),(1.2,.5,.66)),'d1':((1.05,.3,.6),(1.2,.6,.7)),'d3':((1.18,.5,.9),(1.14,.5,.2)),'d2':((1.14,.05,.7),(1.14,.95,.7)),'d4':((1.14,.9,.3),(1.14,.1,.6)),'dusk':((1.0,.5,.5),(1.1,.5,.6)),'end':((1.1,.5,.6),(1.16,.5,.62))}
class Water:
    def __init__(s,h,w):
        X,Y=grid(h,w);m=poly(h,w,[[328,762],[543,762],[768,975],[768,1232],[8,1232],[8,1128]]).astype('f4')
        s.m=cv2.GaussianBlur(m,(0,0),7)*m;s.d=np.clip((Y-745)/480,.05,1);s.X,s.Y=X,Y
        s.gx,s.gy=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'))
    def __call__(s,im,t):
        q=1/(s.d+.12);a=s.m*(.6+3.2*s.d)
        dx=a*(np.sin(s.Y*.11*q+t*2.3+s.X*.012)+.5*np.sin(s.X*.05*q-t*1.7))
        dy=a*.8*np.sin(s.Y*.16*q-t*2.6+np.sin(s.X*.02*q+t))
        return cv2.remap(im,s.gx+dx.astype('f4'),s.gy+dy.astype('f4'),cv2.INTER_LINEAR)
def segment(a):
    name,dur,path=a;cv2.setNumThreads(1);n=round(dur*FPS)
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-threads','1','-crf','18','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
    if name=='build':
        raw=up('raw2');g=cv2.cvtColor(cv2.imread(A+'line.jpg'),6).astype('f4')
        m=np.clip((g-cv2.GaussianBlur(g,(0,0),7)-22)/55,0,1);m[:535]=0;m[:665,:305]=0
        h,w=raw.shape[:2];m=np.clip(cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC),0,1);T=timemap(h,w)
    else:
        im=up({'wide':'fin0','dusk':'d5','end':'d5'}.get(name,name))
        if name in('wide','dusk','end'): wat=Water(*im.shape[:2])
        if name=='dusk': day=up('fin0')
        if name=='end': e=cv2.imread(A+'end.png',-1).astype('f4');ea=e[...,3:]/255
    for i in range(n):
        t=i/FPS;u=i/max(1,n-1)
        if name=='build':
            z=1.0+.12*ease(t/dur);p=(t-.8)/4.3
            f=cam(raw,z,.5,.6).astype('f4')*(1-.36*ease((t-.5)/1.2))
            r=np.clip((p*1.04-T)/.015,0,1)*m;tip=r*np.exp(-np.clip(p*1.04-T,0,1)/.03)
            r,tip=cam(r,z,.5,.6),cam(tip,z,.5,.6)
            glow=cv2.resize(cv2.GaussianBlur(cv2.resize(r*.55+tip*2.2,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),4),(W,H))
            r=np.clip(r,0,1)[...,None]*.97
            f=f*(1-r)+255*r+glow[...,None]*np.float32([150,185,215])*(1+.5*ease((t-5.2)/.5))+255*ease((t-5.65)/.33)
        else:
            (z0,x0,y0),(z1,x1,y1)=MOVE[name];k=u if name!='wide' else 1-(1-u)**2
            s=im
            if name in('wide','dusk','end'):
                tt=t+(2.8 if name=='end' else 0);s=wat(im,tt)
                if name=='dusk':
                    b=float(ease((t-.35)/1.3))
                    if b<1: s=cv2.addWeighted(wat(day,tt),1-b,s,b,0)
            f=cam(s,z0+(z1-z0)*k,x0+(x1-x0)*k,y0+(y1-y0)*k).astype('f4')
            if name=='wide': f+=255*(1-ease(t/.55))
            if name=='end': q=ea*ease((t-.5)/.7);f=f*(1-q)+e[...,:3]*q
        ff.stdin.write(f.clip(0,255).astype('uint8').tobytes())
    ff.stdin.close();ff.wait();return path
if __name__=='__main__':
    d=tempfile.mkdtemp();J=[(n,s,f'{d}/{i}.mp4') for i,(n,s) in enumerate(SHOTS)]
    with Pool(4) as p: P=p.map(segment,J,chunksize=1)
    open(d+'/l.txt','w').write(''.join(f"file '{x}'\n" for x in P))
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',d+'/l.txt','-c:v','copy','-an','-movflags','+faststart',sys.argv[1]],check=True)
