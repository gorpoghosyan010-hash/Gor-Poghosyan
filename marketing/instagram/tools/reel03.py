"""Reel: empty plot -> white line drawing -> concrete frame rises -> flash -> finished house -> details -> dusk -> end card. No audio. Run from repo root: python3 marketing/instagram/tools/reel03.py out.mp4"""
import cv2,numpy as np,subprocess,sys,tempfile
from multiprocessing import Pool
import reel01 as R
from reel01 import up,cam,ease,W,H,FPS
R.A=A='marketing/instagram/assets/reel03/'
def timemap(h,w):
    X,Y=np.meshgrid(np.linspace(0,768,w),np.linspace(0,1376,h));X=X.astype('f4');Y=Y.astype('f4')
    T=.02+.62*np.clip((1060-Y)/890,0,1)+.03*np.sin(X/60)          # house, from the ground up
    def put(p,v):
        m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[(np.float32(p)*[w/768,h/1376]).astype(int)],1);m=m>0;T[m]=v[m]
    put([[0,1000],[768,1040],[768,1376],[0,1376]],.6+.18*(Y-1000)/376)   # steps and path
    put([[55,795],[270,795],[270,1105],[55,1105]],.78+.18*(1105-Y)/310)  # trees
    put([[612,740],[768,740],[768,1050],[612,1050]],.8+.18*(1050-Y)/310)
    put([[185,1040],[275,1040],[275,1300],[185,1300]],.8+.15*(1300-Y)/260)
    put([[290,1100],[470,1060],[768,1040],[768,1190],[500,1165],[290,1250]],.82+.14*X/768);return T
SHOTS=[('build',7.0),('wide',2.3),('d1',1.6),('d2',1.6),('d3',1.8),('d4',1.5),('dusk',2.6),('end',3.4)]
MOVE={'wide':((1.1,.5,.6),(1.18,.5,.6)),'d1':((1.05,.5,.5),(1.18,.5,.6)),'d2':((1.14,.3,.95),(1.14,.6,.1)),'d3':((1.18,.05,.6),(1.14,.95,.5)),'d4':((1.14,.95,.4),(1.14,.05,.55)),'dusk':((1.0,.5,.5),(1.08,.5,.6)),'end':((1.08,.5,.6),(1.14,.5,.62))}
def segment(a):
    name,dur,path=a;cv2.setNumThreads(1);n=round(dur*FPS)
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-threads','1','-crf','18','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
    if name.startswith('build'):
        raw=up('raw');fr=up('frame');g=cv2.cvtColor(cv2.imread(A+'line.jpg'),6).astype('f4')
        m=np.clip((g-cv2.GaussianBlur(g,(0,0),7)-22)/60,0,1);h,w=raw.shape[:2]
        m=np.clip(cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC),0,1);T=timemap(h,w);yy=np.arange(H,dtype='f4')[:,None]
    else:
        im=up({'wide':'fin','dusk':'d5','end':'d5'}.get(name,name))
        if name=='dusk': day=up('fin')
        if name=='end': e=cv2.imread(A+'end.png',-1).astype('f4');ea=e[...,3:]/255
    lo,hi={'build0':(0,n//2),'build1':(n//2,n)}.get(name,(0,n))
    for i in range(lo,hi):
        t=i/FPS;u=i/max(1,n-1)
        if name.startswith('build'):
            z=1.0+.1*ease(t/dur);p=(t-.7)/3.5;c=(z,.5,.6)
            f=cam(raw,*c).astype('f4')*(1-.36*ease((t-.4)/1.1))
            r=np.clip((p*1.04-T)/.015,0,1)*m;tip=r*np.exp(-np.clip(p*1.04-T,0,1)/.03)
            r,tip=cam(r,*c),cam(tip,*c)
            if t>4.35:                                             # concrete frame rises from the ground
                e0=H*(1.05-1.25*float(ease((t-4.35)/1.6)));k=ease((yy-e0)/300)[...,None]
                f=f*(1-k)+cam(fr,*c).astype('f4')*k
                r=r*(1-.88*k[...,0]);tip=tip+r*np.exp(-((yy-e0-150)/90)**2)*.7
            glow=cv2.resize(cv2.GaussianBlur(cv2.resize(r*.5+tip*2.2,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),4),(W,H))
            r=np.clip(r,0,1)[...,None]*.97
            f=f*(1-r)+255*r+glow[...,None]*np.float32([150,185,215])+255*ease((t-6.65)/.33)
        else:
            (z0,x0,y0),(z1,x1,y1)=MOVE[name];k=u if name!='wide' else 1-(1-u)**2
            s=im
            if name=='dusk':
                b=float(ease((t-.35)/1.2))
                if b<1: s=cv2.addWeighted(day,1-b,im,b,0)
            f=cam(s,z0+(z1-z0)*k,x0+(x1-x0)*k,y0+(y1-y0)*k).astype('f4')
            if name=='wide': f+=255*(1-ease(t/.55))
            if name=='end': q=ea*ease((t-.4)/.7);f=f*(1-q)+e[...,:3]*q
        ff.stdin.write(f.clip(0,255).astype('uint8').tobytes())
    ff.stdin.close();ff.wait();return path
if __name__=='__main__':
    d=tempfile.mkdtemp();L=[('build0',7.0),('build1',7.0)]+SHOTS[1:]
    J=[(n,s,f'{d}/{i}.mp4') for i,(n,s) in enumerate(L)]
    with Pool(4) as p: P=p.map(segment,J,chunksize=1)
    open(d+'/l.txt','w').write(''.join(f"file '{x}'\n" for x in P))
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',d+'/l.txt','-c:v','copy','-an','-movflags','+faststart',sys.argv[1]],check=True)
