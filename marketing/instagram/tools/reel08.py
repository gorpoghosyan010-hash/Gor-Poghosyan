"""Wrong / right pairs: same shot, drawn cross, cut, drawn tick. python3 marketing/instagram/tools/reel08.py out.mp4"""
import cv2,numpy as np,subprocess,sys,tempfile,wave
from multiprocessing import Pool
A='marketing/instagram/assets/reel08/';W,H,FPS=1080,1920,30;cv2.setNumThreads(1)
# name, mark centre on the wrong and on the right picture (fractions of the frame)
P=[('tv',(.56,.67),(.56,.50)),('robot',(.42,.58),(.50,.54)),('ac',(.80,.42),(.80,.25)),('curtain',(.55,.16),(.55,.16)),('bed',(.78,.82),(.72,.56)),('switch',(.5,.5),(.5,.5))]
CUT,DUR,END=1.2,2.4,3.0;N=round((len(P)*DUR+END)*FPS)
ease=lambda x:float((lambda v:v*v*(3-2*v))(np.clip(x,0,1)))
X=[np.float32([[-88,-98],[-20,-20],[82,102]]),np.float32([[90,-96],[12,2],[-80,94]])];V=[np.float32([[-118,-8],[-72,26],[-38,76],[10,2],[72,-66],[136,-118]])]
def load(n):
    im=cv2.imread(A+n+'.jpg')
    if n[:2]=='ac':                          # no third-party brand on the unit
        for x0,x1,y0,y1 in((174,226,228,250),):
            a=im[y0:y1,x0:x1];g=cv2.cvtColor(a,6).astype(int);k=(np.abs(g-cv2.medianBlur(g.astype('uint8'),21))>7).astype('uint8');im[y0:y1,x0:x1]=cv2.inpaint(a,cv2.dilate(k,np.ones((5,5))),4,cv2.INPAINT_TELEA)
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype('f4');b=np.clip((h[...,0]-85)/12,0,1)*np.clip((150-h[...,0])/12,0,1);h[...,1]*=1-.8*b;im=cv2.cvtColor(h.astype('uint8'),cv2.COLOR_HSV2BGR)
    im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4);return cv2.addWeighted(im,1.45,cv2.GaussianBlur(im,(0,0),2.2),-.45,0)
def cam(im,z,at=None):
    h,w=im.shape[:2];s=max(W/w,H/h)*z;M=np.float32([[s,0,(W-w*s)/2],[0,s,(H-h*s)/2]])
    return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC),(at and (int(at[0]*w*s+M[0,2]),int(at[1]*h*s+M[1,2])))
def curve(p):
    t=np.linspace(0,len(p)-1,60);return np.stack([np.interp(t,range(len(p)),p[:,i]) for i in(0,1)],1)
def mark(f,strokes,c,q):
    m=np.zeros((H,W),'uint8');q*=len(strokes)
    for i,s in enumerate(strokes):
        k=np.clip(q-i,0,1)
        if k>0:
            p=curve(s);p=cv2.GaussianBlur(p.astype('f4'),(1,9),0)[:max(2,int(60*k))]*1.15+c;cv2.polylines(m,[np.int32(p*16)],False,255,17,cv2.LINE_AA,4)
    sh=cv2.GaussianBlur(m,(0,0),12).astype('f4')[...,None]/255*.45;a=m.astype('f4')[...,None]/255;return (f*(1-sh))*(1-a)+np.float32([242,250,255])*a
def seg(a):
    lo,hi,out=a;ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-threads','1','-crf','17','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    C={};get=lambda n:C.setdefault(n,None) if C.get(n) is not None else C.update({n:load(n)}) or C[n]
    end=cv2.imread(TMP+'/end.png',-1).astype('f4')
    for i in range(lo,hi):
        t=i/FPS;k=min(int(t/DUR+1e-6),len(P)-1);u=t-k*DUR;n,c0,c1=P[k]
        if u<CUT: f,c=cam(get(n+'0'),1.03+.035*u,c0);f=mark(f.astype('f4'),X,c,np.clip((u-.3)/.38,0,1)) if u>.3 else f
        else:
            v=u-CUT;f,c=cam(get(n+'1'),1.03+.035*u+.035*(1-ease(v/.35)),c1);f=mark(f.astype('f4'),V,c,np.clip((v-.3)/.28,0,1)) if v>.3 and k*DUR+u<len(P)*DUR else f
        f=f.astype('f4');e=t-len(P)*DUR
        if e>0:
            b=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(270,480)),(0,0),5),(W,H));q=ease(e/.5);f=f*(1-q)+b*.33*q;q=end[...,3:]/255*ease((e-.15)/.5);f=f*(1-q)+end[...,:3]*q
        ff.stdin.write(f.clip(0,255).astype('uint8').tobytes())
    ff.stdin.close();ff.wait();return out
def audio(path):
    """100 BPM music (cuts fall on the beat: 1.2 s / 2.4 s) plus soft marker strokes"""
    R=48000;n=int(N/FPS*R);o=np.zeros(n,'f4');p=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','marketing/instagram/assets/reel07/pencil.mp3','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'<f4')
    e=np.convolve(np.abs(p),np.ones(2400)/2400,'same');s=max(0,int(e[:len(p)-9000].argmax())-1500)
    def put(t,d,g): a=p[s:s+int(d*R)].copy();a/=np.abs(a).max()+1e-6;m=len(a);a*=np.minimum(1,np.minimum(np.arange(m)/400,np.arange(m)[::-1]/2400))*g;i=int(t*R);o[i:i+m]+=a
    for k in range(len(P)): b=k*DUR;put(b+.3,.17,.3);put(b+.49,.17,.3);put(b+CUT+.3,.27,.3)
    m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+'music.mp3','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'<f4')[:n].copy();m[-int(.8*R):]*=np.linspace(1,0,int(.8*R)) if len(m)==n else 1;o*=.8;o[:len(m)]+=m*.75
    w=wave.open(path,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((o.clip(-1,1)*32767).astype('<i2').tobytes());w.close()
if __name__=='__main__':
    TMP=tempfile.mkdtemp();subprocess.run(['node','marketing/instagram/tools/reel08_end.js',TMP+'/end.png'],check=True);audio(TMP+'/a.wav');q=np.linspace(0,N,9).astype(int)
    with Pool(4) as p: F=p.map(seg,[(q[i],q[i+1],f'{TMP}/{i}.mp4') for i in range(8)],chunksize=1)
    open(TMP+'/l.txt','w').write(''.join(f"file '{x}'\n" for x in F))
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',TMP+'/l.txt','-i',TMP+'/a.wav','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[1]],check=True);print('duration',N/FPS)
