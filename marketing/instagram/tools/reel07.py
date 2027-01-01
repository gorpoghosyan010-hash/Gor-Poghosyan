"""Voice-over architectural commercial (no people). 2.5D camera moves from depth maps.
Run from repo root: python3 marketing/instagram/tools/reel07.py out.mp4 [scale: .5 preview, 1 = 1080p, 2 = 4K]"""
import cv2,numpy as np,subprocess,sys,tempfile,json,wave
from multiprocessing import Pool
A='marketing/instagram/assets/reel07/';K=float(sys.argv[2]) if len(sys.argv)>2 else 1;W,H=int(1080*K),int(1920*K);FPS=30
LEAD=1.0;TAIL=4.6;PAUSE=.32;X=.5           # extra pause between sentences, cross-dissolve
def ease(x): x=np.clip(x,0,1);return x*x*(3-2*x)
SUB=[["Լավ տունը սկսվում է","ոչ թե պատից, այլ նախագծից"],["Մինչև շինարարությունը կամ","վերանորոգումը սկսելը՝","խոսեք մեզ հետ"],
["Նախ կպատրաստենք","ճարտարապետական նախագիծը","և ինտերիերի դիզայնը"],["Կորոշենք, թե որտեղ են լինելու","լույսը, վարդակները,","օդորակիչը և ջրի խողովակները"],
["Կընտրենք նյութերը","և կկազմենք նախահաշիվը,","որ ծախսերն իմանաք սկզբից"],["Եվ միայն դրանից հետո","կսկսենք կառուցել"],["Գարոն Քոնսթրաքշն"]]
def timing():
    w=[x for x in json.load(open(A+'vo.json')) if x['text'].strip()];j=0;S=[];cuts=[]
    for i,L in enumerate(SUB):
        n=sum(len(l.split()) for l in L)+(4 if i==6 else 0);g=w[j:j+n];off=LEAD+PAUSE*i;r=0;c=[]
        for l in L: m=len(l.split());c.append([g[r]['startSecond']+off,g[r+m-1]['endSecond']+off]);r+=m
        for a,b in zip(c,c[1:]): a[1]=b[0]-.02
        c[-1][1]+=.25;S.append(dict(a=g[0]['startSecond']+off,b=g[-1]['endSecond']+off,c=c,w=[x['startSecond']+off for x in g]))
        cuts.append((g[0]['startSecond'],w[j+n]['startSecond'] if j+n<len(w) else 1e9));j+=n
    assert j==len(w),(j,len(w));return S,cuts
S,CUTS=timing();TOT=S[6]['b']+TAIL;N=round(TOT*FPS)
# scene: start time, image, depth, zoom from/to, pan from/to (x,y in frame widths), parallax strength
b=lambda i:S[i]['a']-.35
mid=S[2]['c'][2][0]-.2
SC=[('desk',0,'desk',1.10,1.26,(-.03,.01),(.03,-.01),.16),('sketch',S[0]['c'][1][0]-.1,'house',1.06,1.14,(0,.0),(0,.0),.0),('laser',b(1),'laser',1.04,1.30,(0,0),(0,0),.34),
('model',b(2),'model',1.16,1.12,(-.05,0),(.05,0),.16),('living',mid,'living',1.08,1.24,(.02,0),(-.02,0),.07),('wires',b(3),'wires',1.06,1.16,(-.02,.02),(.02,-.01),.07),
('mat',b(4),'mat',1.20,1.12,(.04,.05),(-.04,-.04),.05),('build',b(5),'house',1.05,1.14,(-.02,0),(.02,0),.12),('night',b(6),'house',1.06,1.16,(.0,0),(0,0),.10)]
END=S[6]['w'][2]-.35                       # end card with "Նախ՝ նախագիծ..."
def load(n):
    im=cv2.imread(A+n+'.jpg');im=cv2.resize(im,None,fx=min(1,W*1.35/im.shape[1]),fy=min(1,W*1.35/im.shape[1]),interpolation=cv2.INTER_AREA)
    return cv2.addWeighted(im,1.3,cv2.GaussianBlur(im,(0,0),1.6),-.3,0)
def depth(n):
    d=cv2.imread(A+n+'_d.jpg',0);d=cv2.dilate(d,np.ones((5,5)));d=cv2.GaussianBlur(d,(0,0),4).astype('f4')/255
    d=np.maximum(d,{'laser':.30,'living':.22}.get(n,0));d=cv2.GaussianBlur(d,(0,0),{'laser':14,'mat':22,'wires':16,'living':34}.get(n,1))
    return cv2.resize(d,(W//2,H//2))
class Scene:
    def __init__(s,i):
        s.n,s.t0,d,s.z0,s.z1,s.p0,s.p1,s.k=SC[i];s.t1=SC[i+1][1] if i+1<len(SC) else TOT;s.d=depth(d)
        s.im={'sketch':['house_s'],'living':['living_w','living'],'build':['house_f','house'],'night':['house','house_n']}.get(s.n,[s.n]);s.im=[load(x) for x in s.im]
        y,x=np.mgrid[0:H//2,0:W//2].astype('f4');s.x=x/(W//2)-.5;s.y=(y/(H//2)-.5)*H/W
        if s.n=='sketch': s.g=cv2.GaussianBlur(np.random.default_rng(2).random((60,34)).astype('f4'),(0,0),2.5);s.g=(s.g-s.g.min())/np.ptp(s.g);s.paper=np.float32([220,232,241])
        if s.n=='wires':
            im=s.im[0];h,w=im.shape[:2];q=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);dark=(q[...,2]<78).astype('f4');cop=((q[...,1]>95)&(q[...,2]>60)).astype('f4');Y,XX=np.mgrid[0:h,0:w].astype('f4');Y/=h;XX/=w
            box=lambda a,b,c,d:((XX>a)&(XX<b)&(Y>c)&(Y<d)).astype('f4')
            s.glow=[cv2.GaussianBlur(m,(0,0),2*w/1080) for m in(dark*box(.435,.57,0,.72),dark*box(.2,.435,.415,.465)+dark*box(.57,.9,.415,.465),dark*box(.755,.825,0,.415),cop*box(.30,.90,.675,.83))]
            ws=S[3]['w'];s.gt=[ws[5],ws[6],ws[7],ws[9]]
    def maps(s,u):
        e=float(u+.06*np.sin(u*np.pi*2)/6.28);z=(s.z0+(s.z1-s.z0)*e)*(1+s.k*(s.d-.45)*(e if s.z1>s.z0 else 1-e)*.6);px=s.p0[0]+(s.p1[0]-s.p0[0])*e;py=s.p0[1]+(s.p1[1]-s.p0[1])*e;r=(s.d-.45)*2.2*s.k*3+.35
        x=s.x/z+px*r*.55;y=s.y/z+py*r*.55
        return cv2.resize(np.clip(x+.5,.002,.998),(W,H),interpolation=cv2.INTER_LINEAR).astype('f4'),cv2.resize(np.clip(y*W/H+.5,.002,.998),(W,H),interpolation=cv2.INTER_LINEAR).astype('f4')
    def frame(s,t):
        u=float((t-s.t0+X/2)/(s.t1-s.t0+X));mx,my=s.maps(u);v=t-s.t0
        take=lambda im:cv2.remap(im,mx*(im.shape[1]-1),my*(im.shape[0]-1),cv2.INTER_CUBIC if im.ndim==3 else cv2.INTER_LINEAR).astype('f4')
        f=take(s.im[0])
        if s.n=='sketch':                # the drawing appears on paper, house first
            g=cv2.resize(s.g,(W//2,H//2));r=np.hypot(s.x*.9,(s.y-.05)*.75)+g*.16;q=ease((v*.62+.02-r)/.07);q=cv2.resize(q,(W,H))[...,None];f=s.paper*(1-q)+np.minimum(f,f*1.0)*q;f=s.paper-(s.paper-f)*1.25
        if len(s.im)>1:
            g=take(s.im[1])
            if s.n=='night': q=float(ease((v-.5)/1.6));f=f*(1-q)+g*q
            else:
                if s.n=='living': c=mx*.8+my*.35;e0=(v-.75)/1.35*1.3-.08;e=(e0-c)
                else: c=1-my+.06*mx;e0=(v-.9)/2.0*.95+.18;e=(e0-c)
                q=ease(e/.03+.5)[...,None];f=f*(1-q)+g*q
                if -.1<e0<1.3: f+=(np.exp(-(e/.004)**2)*.9+np.exp(-(e/.03)**2)*.25)[...,None]*np.float32([150,205,250])
        if s.n=='wires':
            f*=.86
            for m,a in zip(s.glow,s.gt):
                q=float(ease((t-a+.1)/.5))
                if q>0: m=take(m)*q*(.62 if t>a+.9 else 1);small=cv2.GaussianBlur(cv2.resize(m,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),9*K);f+=m[...,None]*np.float32([8,84,168])+np.minimum(cv2.resize(small,(W,H)),.35)[...,None]*np.float32([20,80,150])*.6
        if s.n in('desk','laser','living'):
            f*=1+.13*np.exp(-((s_up(s.x)+s_up(s.y)*.45-(-.9+1.9*u))/.22)**2)[...,None]
        return f
def s_up(a): return cv2.resize(np.float32(a),(W,H),interpolation=cv2.INTER_LINEAR)
def segment(a):
    lo,hi,path=a;cv2.setNumThreads(1);cache={}
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast' if K>1 else 'fast','-threads','1','-crf','20' if K>1 else '18','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
    y,x=np.mgrid[0:H,0:W].astype('f4');vg=1-.30*np.clip(((x/W-.5)/.75)**2+((y/H-.5)/.72)**2,0,1);vg=vg[...,None];low=(.34*np.clip((y/H-.62)/.2,0,1)*np.clip((1.02-y/H)/.12,0,1))[...,None]
    gr=[np.random.default_rng(i).normal(0,2.0,(H//2 if K>1 else H,W//2 if K>1 else W)).astype('f4') for i in range(3)]
    k=0;subs=[(c,f'{TMP}/s{i}.png') for i,c in enumerate([c for s in S for c in s['c']])];end=cv2.imread(TMP+'/end.png',-1).astype('f4')
    for i in range(lo,hi):
        t=i/FPS;f=None
        for j,s in enumerate(SC):
            t1=SC[j+1][1] if j+1<len(SC) else TOT
            if s[1]-X/2<=t<t1+X/2:
                if j not in cache: cache={q:v for q,v in cache.items() if q>=j-1};cache[j]=Scene(j)
                g=cache[j].frame(t)
                if f is None: f=g
                else: q=float(ease((t-s[1]+X/2)/X));f=f*(1-q)+g*q
        sk=max([j for j,s in enumerate(SC) if t>=s[1]])==1
        f=f*(1-(1-vg)*(.35 if sk else 1))
        if not sk and t<END: f*=1-low
        n=(f/255).clip(0,1);f=255*(n+.10*(n-.5)*(1-np.abs(2*n-1)));f+=s_up(gr[i%3])[...,None] if K>1 else gr[i%3][...,None]
        for (a0,b0),p in subs:
            if a0-.05<=t<b0:
                o=cv2.imread(p,-1).astype('f4');q=o[...,3:]/255*float(min(ease((t-a0+.05)/.18),ease((b0-t)/.12)));y0=int(1390*K);h=o.shape[0];f[y0:y0+h]=f[y0:y0+h]*(1-q)+o[:,:W,:3]*q
        if t>END: e=float(ease((t-END)/.7));f=f*(1-.66*e);e=float(ease((t-END-.25)/.8));q=end[:H,:W,3:]/255*e;f=f*(1-q)+end[:H,:W,:3]*q
        f*=float(ease(t/.7))*float(ease((TOT-t)/.5))
        ff.stdin.write(f.clip(0,255).astype('uint8').tobytes())
    ff.stdin.close();ff.wait();return path
def pcm(n):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+n+'.mp3','-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,'<f4').reshape(-1,2)
def audio(path):
    R=48000;n=int(TOT*R);vo=np.zeros((n,2),'f4');v=pcm('vo')
    for i,(a,c) in enumerate(CUTS):                 # sentences with a little extra air between them
        p=0 if i==0 else CUTS[i][0]-.08;q=min(c-.08,len(v)/R);s=v[int(p*R):int(q*R)].copy();m=int(.02*R);s[:m]*=np.linspace(0,1,m)[:,None];s[-m:]*=np.linspace(1,0,m)[:,None];o=int((p+LEAD+PAUSE*i)*R);vo[o:o+len(s)]+=s[:n-o]
    vo/=np.abs(vo).max()/.8;sil=np.convolve((np.abs(vo[::480,0])>.02).astype('f4'),np.ones(45)/45,'same');duck=1-.62*np.clip(sil*3,0,1);duck=np.interp(np.arange(n),np.arange(len(duck))*480,duck)[:,None]
    mu=pcm('music');mu=np.pad(mu,((0,max(0,n-len(mu))),(0,0)))[:n];mu=mu/np.sqrt((mu**2).mean())*.10*duck;fo=int(2.2*R);mu[-fo:]*=np.linspace(1,0,fo)[:,None]**1.5
    fx=np.zeros((n,2),'f4')
    def put(name,t,g):
        a=pcm(name);a=a/np.abs(a).max()*g;pk=int(np.abs(a).max(1).argmax()) if name=='whoosh' else 0;o=max(0,int(t*R)-pk);a=a[:n-o];fx[o:o+len(a)]+=a
    for s in SC[2:]: put('whoosh',s[1],.13)
    put('pencil',SC[1][1],.20);put('hit',SC[7][1]+.9,.35);put('hit',END+.2,.4)
    w=wave.open(path,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes(((vo+mu+fx).clip(-1,1)*32767).astype('<i2').tobytes());w.close()
if __name__=='__main__':
    TMP=tempfile.mkdtemp();L=[dict(t=l,k=(i==0 and j==1)) for i,x in enumerate(SUB) for j,l in enumerate(x)];json.dump(L,open(TMP+'/text.json','w'))
    subprocess.run(['node','marketing/instagram/tools/reel07_text.js',TMP,str(K)],check=True);audio(TMP+'/a.wav')
    q=np.linspace(0,N,17).astype(int)
    with Pool(4) as p: F=p.map(segment,[(q[i],q[i+1],f'{TMP}/{i}.mp4') for i in range(16)],chunksize=1)
    open(TMP+'/l.txt','w').write(''.join(f"file '{x}'\n" for x in F))
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',TMP+'/l.txt','-i',TMP+'/a.wav','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-c:a','aac','-b:a','224k','-movflags','+faststart',sys.argv[1]],check=True)
    print('duration',round(TOT,2),'scenes',[round(s[1],2) for s in SC],'end',round(END,2))
