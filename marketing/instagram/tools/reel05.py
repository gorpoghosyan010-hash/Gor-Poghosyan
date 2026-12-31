"""Reel: one house, four angles, each pencil sketch flips into the real view by tiles; then dusk + end card. No audio. Run from repo root: python3 marketing/instagram/tools/reel05.py out.mp4"""
import cv2,numpy as np,subprocess,sys,tempfile
from multiprocessing import Pool
import reel01 as R
from reel01 import up,cam,ease,W,H,FPS
R.A=A='marketing/instagram/assets/reel05/'
# name, from, to, seconds, cascade start, cascade length, tile seed point, camera (zoom,x,y) start/end
SHOTS=[('front','as','a',5.7,2.95,.85,(.45,.6),(1.0,.5,.4),(1.05,.5,.4)),
       ('garden','bs','b',2.9,.55,.65,(.3,.65),(1.04,.2,.6),(1.14,.7,.6)),
       ('drone','ds','d',2.9,.55,.65,(.5,.5),(1.16,.5,.5),(1.03,.5,.5)),
       ('entry','cs','c',2.9,.55,.65,(.5,.8),(1.02,.5,.7),(1.16,.5,.72)),
       ('dusk','a','n',4.6,.45,.8,(.4,.62),(1.05,.5,.4),(1.1,.5,.45))]
WORDS=[('a1',.3,2.5),('a2',.85,2.5),('b1',4.0,9),('b2',4.45,9)]
def tiles(seed,c):
    """Irregular rectangles on a 60px grid, ordered outwards from point c."""
    rng=np.random.default_rng(seed);occ=np.zeros((32,18),bool);T=[]
    for y in range(32):
        for x in range(18):
            if occ[y,x]: continue
            w,h=rng.choice([2,3,4],p=[.4,.4,.2]),rng.choice([2,3],p=[.6,.4])
            while occ[y,x:x+w].any(): w-=1
            w,h=min(w,18-x),min(h,32-y);occ[y:y+h,x:x+w]=True
            T.append([np.hypot(((x+w/2)/18-c[0])*.75,(y+h/2)/32-c[1])+rng.uniform(0,.1),x*60,y*60,w*60,h*60])
    T.sort();return T
def load(n):
    im=up(n)
    if len(n)<2: return im
    g=cv2.cvtColor(im,6).astype('f4');b=cv2.resize(cv2.GaussianBlur(cv2.dilate(g[::8,::8],np.ones((5,5))),(0,0),12),(g.shape[1],g.shape[0]))
    r=np.clip(1-(1-g/b)*2,.08,1)[...,None]                      # clean paper, stronger lines, no stray colour
    return (r*np.float32([218,233,244])+(1-r)*np.float32([28,30,34])).clip(0,255).astype('uint8')
def segment(a):
    k,path=a;name,A0,A1,dur,cs,cl,pt,c0,c1=SHOTS[k];cv2.setNumThreads(1);n=round(dur*FPS)
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-threads','1','-crf','18','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
    s0,s1=load(A0),load(A1);T=tiles(k+3,pt);M=len(T);rd=lambda q:cv2.imread(A+q+'.png',-1).astype('f4')
    WD={q:rd(q) for q,_,_ in WORDS} if k==0 else {};e=rd('end') if name=='dusk' else None
    for i in range(n):
        t=i/FPS;u=i/(n-1);c=[p+(q-p)*u for p,q in zip(c0,c1)]
        m=int(M*np.clip((t-cs)/cl,0,1)**1.15)
        if k==0 and 2.6<=t<2.78: m=int(M*.1)
        f=cam(s0,*c).copy() if m<M else cam(s1,*c)
        if 0<m<M:
            g=cam(s1,*c)
            for j,(_,x,y,w,h) in enumerate(T[:m]):
                f[y:y+h,x:x+w]=g[y:y+h,x:x+w]
                if j>m-9: cv2.rectangle(f,(x,y),(x+w-1,y+h-1),(205,225,240),2)
        f=f.astype('f4')
        for q,s,o in WORDS if k==0 else []:
            if s<=t<o: v=WD[q][...,3:]/255*min(1,(t-s)/.1);f=f*(1-v)+WD[q][...,:3]*v
        if e is not None and t>1.9: v=e[...,3:]/255*ease((t-1.9)/.6);f=f*(1-v)+e[...,:3]*v
        ff.stdin.write(f.clip(0,255).astype('uint8').tobytes())
    ff.stdin.close();ff.wait();return path
if __name__=='__main__':
    d=tempfile.mkdtemp()
    with Pool(4) as p: P=p.map(segment,[(i,f'{d}/{i}.mp4') for i in range(len(SHOTS))],chunksize=1)
    open(d+'/l.txt','w').write(''.join(f"file '{x}'\n" for x in P))
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',d+'/l.txt','-c:v','copy','-an','-movflags','+faststart',sys.argv[1]],check=True)
