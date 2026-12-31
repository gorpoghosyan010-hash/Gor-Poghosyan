"""Reel: pencil sketch + words -> tiles flip it into the real room -> words -> end card. No audio. Run from repo root: python3 marketing/instagram/tools/reel04.py out.mp4"""
import cv2,numpy as np,subprocess,sys,tempfile
from multiprocessing import Pool
import reel01 as R
from reel01 import up,cam,ease,W,H,FPS
R.A=A='marketing/instagram/assets/reel04/'
DUR=10.4;N=round(DUR*FPS)
WORDS=[('a1',.35,2.75),('a2',.95,2.75),('b1',5.0,7.6),('b2',5.55,7.6)]
def tiles():
    """Irregular rectangles on a 60px grid, ordered outwards from the sofa."""
    rng=np.random.default_rng(4);occ=np.zeros((32,18),bool);T=[]
    for y in range(32):
        for x in range(18):
            if occ[y,x]: continue
            w,h=rng.choice([2,3,4],p=[.4,.4,.2]),rng.choice([2,3],p=[.6,.4])
            while occ[y,x:x+w].any(): w-=1
            w,h=min(w,18-x),min(h,32-y);occ[y:y+h,x:x+w]=True
            cx,cy=(x+w/2)/18,(y+h/2)/32
            T.append([np.hypot((cx-.55)*.75,cy-.74)+rng.uniform(0,.1),x*60,y*60,w*60,h*60])
    T.sort();return T
def segment(a):
    lo,hi,path=a;cv2.setNumThreads(1)
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-threads','1','-crf','18','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
    fin=up('fin');sk=up('sketch').astype('f4')
    pap=cv2.GaussianBlur(sk[::8,::8],(0,0),12);pap=cv2.resize(pap,(sk.shape[1],sk.shape[0]))   # stronger pencil lines
    sk=(pap-(pap-sk)*1.9).clip(0,255).astype('uint8')
    rd=lambda n:cv2.imread(A+n+'.png',-1).astype('f4')
    WD={n:rd(n) for n,_,_ in WORDS};e=rd('end');T=tiles();M=len(T)
    yy,xx=np.mgrid[0:H,0:W].astype('f4');fire=np.exp(-((xx-530)/230)**2-((yy-1250)/90)**2)[...,None]
    for i in range(lo,hi):
        t=i/FPS;z=1.0+.05*t/DUR
        n=0
        if 2.95<=t<3.15: n=int(M*.07)
        elif 3.3<=t<3.5: n=int(M*.14)
        elif t>=3.65: n=int(M*min(1,((t-3.65)/.95)**1.15))
        c=(z,.5,.62)
        if n<M: f=cam(sk,*c).copy()
        if n:
            g=cam(fin,*c).astype('f4')
            g=(g*(1+fire*.16*(np.sin(t*11)+.6*np.sin(t*17.3+1)))).clip(0,255).astype('uint8')
            if n>=M: f=g
            else:
                for j,(_,x,y,w,h) in enumerate(T[:n]):
                    f[y:y+h,x:x+w]=g[y:y+h,x:x+w]
                    if j>n-9: cv2.rectangle(f,(x,y),(x+w-1,y+h-1),(205,225,240),2)
        f=f.astype('f4')
        for k,s,o in WORDS:
            if s<=t<o:
                q=WD[k][...,3:]/255*min(1,(t-s)/.1)*(min(1,(o-t)/.25) if k[0]=='b' else 1)
                f=f*(1-q)+WD[k][...,:3]*q
        if t>7.7: q=e[...,3:]/255*ease((t-7.7)/.6);f=f*(1-q)+e[...,:3]*q
        ff.stdin.write(f.clip(0,255).astype('uint8').tobytes())
    ff.stdin.close();ff.wait();return path
if __name__=='__main__':
    d=tempfile.mkdtemp();b=np.linspace(0,N,5).astype(int)
    with Pool(4) as p: P=p.map(segment,[(b[i],b[i+1],f'{d}/{i}.mp4') for i in range(4)],chunksize=1)
    open(d+'/l.txt','w').write(''.join(f"file '{x}'\n" for x in P))
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',d+'/l.txt','-c:v','copy','-an','-movflags','+faststart',sys.argv[1]],check=True)
