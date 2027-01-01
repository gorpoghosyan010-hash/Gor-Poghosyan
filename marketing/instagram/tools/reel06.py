"""Talking hero reel: "4 things to decide before renovation". Lip sync = viseme images driven by word timings.
Run from repo root: python3 marketing/instagram/tools/reel06.py out.mp4"""
import cv2,numpy as np,subprocess,sys,tempfile,json,os,wave
from multiprocessing import Pool
import reel01 as R
from reel01 import up,cam,ease,W,H,FPS
R.A=A='marketing/instagram/assets/reel06/'
SP=1.08;GAP=.3;LEAD=.35;ENDCARD=2.6
CAPS=[["Բարև ձեզ","Վերանորոգում սկսելուց առաջ","որոշեք չորս բան,","որ հետո դժվար է փոխել"],
["Առաջինը՝ մահճակալի տեղը","Դրանից են կախված","վարդակներն ու լույսը"],["Երկրորդը՝ կոնդիցիոների վարդակը","Լարը թողնում ենք նախապես՝","հենց իր կողքին"],
["Երրորդը՝ ռոբոտ փոշեկուլի տեղը","Մեկ խորշում նախատեսում ենք","հոսանք, ջուր և կոյուղի"],["Չորրորդը՝ հեռուստացույցը","Լարերն անցկացնում ենք","պատի միջով,","որ ոչինչ չերևա"],["Դուք որոշեք,","մնացածը մենք կանենք"]]
TITLE=[None,('ՄԱՀՃԱԿԱԼԻ<br>ՏԵՂԸ','l',80,450),('ԿՈՆԴԻՑԻՈՆԵՐԻ<br>ՎԱՐԴԱԿԸ','d',80,600),('ՌՈԲՈՏ ՓՈՇԵԿՈՒԼԻ<br>ՏԵՂԸ','d',80,215),('ՀԵՌՈՒՍՏԱՑՈՒՅՑ՝<br>ԱՌԱՆՑ ԼԱՐԵՐԻ','l',80,390),None]
BG=['bg','r2','r3','r4','r5','bg']
# hero: scale, x offset of the sprite
HERO=[(1.0,0),(.62,-40),(.62,440),(.62,-60),(.62,440),(1.0,0)]
# marks: word index in the line when it appears, kind, geometry, label, label position
MARKS=[[],[(6,'ring',(735,1020),'լույս',(800,905)),(5,'ring',(880,1165),'վարդակ',(800,1225))],[(3,'line',[(863,411),(863,300),(1080,262)],None,None),(2,'ring',(863,411),'վարդակ',(770,470))],
 [(7,'ring',(735,1130),'հոսանք',(590,760)),(8,'x',None,'ջուր',(590,845)),(10,'x',None,'կոյուղի',(590,930))],[(3,'line',[(540,1012),(540,1098)],None,None),(5,'x',None,'լարերը՝ պատի մեջ',(95,1040))],[]]
def words(i): return [s for s in json.load(open(A+f'v{i}.mp3.json')) if s['text'].strip()]
def pcm(i): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A+f'v{i}.mp3','-af',f'atempo={SP}','-ac','1','-ar','44100','-f','s16le','-'],capture_output=True).stdout,np.int16).astype('f4')/32768
VIS={**{c:'mA' for c in 'ա'},**{c:'mE' for c in 'եէ'},**{c:'mO' for c in 'ոօ'},**{c:'mS' for c in 'ըիյ'},**{c:'g' for c in 'մբպփվֆ'}}
def plan():
    """Per line: start time, duration, words (t0,t1) on the global clock; viseme weight track; voice track."""
    t=0;P=[];tr=[]
    for i in range(6):
        a=pcm(i);w=[(x['text'],x['startSecond']/SP,x['endSecond']/SP) for x in words(i)]
        end=min(len(a)/44100,w[-1][2]+.25);a=a[:int(end*44100)];L=LEAD if i==0 else .18
        P.append(dict(t=t,a=t+L,d=L+end+(GAP if i<5 else .2),w=[(x,t+L+s,t+L+e) for x,s,e in w],pcm=a));t+=P[-1]['d']
    N=round((t+ENDCARD)*FPS);K=['g','mS','mE','mA','mO'];V=np.zeros((N,5),'f4');V[:,0]=1
    au=np.zeros(int((t+ENDCARD)*44100),'f4')
    for p in P: s=int(p['a']*44100);au[s:s+len(p['pcm'])]+=p['pcm']
    rms=np.array([np.sqrt((au[int(i/FPS*44100):int((i+1.5)/FPS*44100)]**2).mean()+1e-9) for i in range(N)])
    for p in P:
        for x,s,e in p['w']:
            x=x.lower().replace('ու','օ').replace('և','եվ');c=[q for q in x if 'ա'<=q<='ֆ']
            u=[2. if q in 'աեէոօ' else 1.2 if q in 'ըի' else 1. for q in c];b=np.cumsum([0]+u)/sum(u)*(e-s)+s
            for q,t0,t1 in zip(c,b,b[1:]):
                for f in range(int(round(t0*FPS)),max(int(round(t0*FPS))+1,int(round(t1*FPS)))):
                    if f<N: V[f]=0;V[f,K.index(VIS.get(q,'mS'))]=1
    lo=rms<.012;V[lo]=0;V[lo,0]=1
    V=np.stack([np.convolve(V[:,k],[.25,.5,.25],'same') for k in range(5)],1);V/=V.sum(1,keepdims=True)
    return P,t,N,V,rms,au
def sprites():
    def key(n):
        im=cv2.resize(cv2.imread(A+n+'.jpg'),(W,1935),interpolation=cv2.INTER_LANCZOS4).astype('f4')
        b,g,r=cv2.split(im);ex=g-np.maximum(r,b);al=np.clip(1-(ex-14)/90,0,1);al=cv2.GaussianBlur(al,(0,0),.7);al=np.clip((al-.25)/.7,0,1)
        g=np.minimum(g,np.maximum(r,b)*.98+2);return np.dstack([b,g,r])*al[...,None],al
    S={k:key(k) for k in('g','mS','mE','mA','mO','bl')};y=np.arange(1935,dtype='f4')/1935*1376
    return S,(np.clip((y-640)/28,0,1)*np.clip((835-y)/25,0,1))[:,None,None]
def over(f,im,x,y,a=1.):
    h,w=im.shape[:2];x=int(x);y=int(y);q=im[...,3:].astype('f4')/255*a;f[y:y+h,x:x+w]=f[y:y+h,x:x+w]*(1-q)+im[...,:3]*q
def segment(a):
    lo,hi,path=a;cv2.setNumThreads(1);P,tv,N,V,rms,_=plan();S,lm=sprites();K=['g','mS','mE','mA','mO']
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-threads','1','-crf','19','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
    png=lambda n:cv2.imread(f'{TMP}/{n}.png',-1);bgs={n:up(n) for n in set(BG)};bgs['bg']=cv2.GaussianBlur(bgs['bg'],(0,0),7);end=cv2.imread(A+'end.png',-1).astype('f4')
    yy=np.arange(1935,dtype='f4')/1935*1376;hw=np.clip((900-yy)/140,0,1);hw=(hw*hw*(3-2*hw))[:,None];gx,gy=np.meshgrid(np.arange(W,dtype='f4'),np.arange(1935,dtype='f4'))
    env=np.convolve(rms,np.ones(9)/9,'same')
    for i in range(lo,hi):
        t=i/FPS;k=max([j for j in range(6) if t>=P[j]['t']]);p=P[k];u=t-p['t'];dur=p['d']+(ENDCARD if k==5 else 0)
        z=1.02+.05*u/dur;f=cam(bgs[BG[k]],z,.5,.5).astype('f4');Z=lambda q:(int(W/2+(q[0]-W/2)*z),int(H/2+(q[1]-H/2)*z))
        en=ease(u/.35)
        if 0<k<5:
            h,c,x,y=TITLE[k];over(f,png(f't{k}'),x-26*(1-en),y,float(en))
            for m,(wi,kind,geo,lab,lp) in enumerate(MARKS[k]):
                v=t-p['w'][wi][1]
                if v<=0: continue
                e=float(ease(v/.3));geo=Z(geo) if kind=='ring' else [Z(q) for q in geo] if geo else geo
                if kind=='ring':
                    o=f.copy();rr=30+10*np.exp(-v*3)+3*np.sin(v*5);cv2.circle(o,geo,int(rr),(150,205,250),5,cv2.LINE_AA);cv2.circle(o,geo,9,(190,228,255),-1,cv2.LINE_AA)
                    gl=np.zeros((H//4,W//4),'f4');cv2.circle(gl,(geo[0]//4,geo[1]//4),9,1,-1);f=f*(1-e)+o*e+cv2.resize(cv2.GaussianBlur(gl,(0,0),9),(W,H))[...,None]*np.float32([70,110,150])*e
                elif kind=='line':
                    pts=np.float32(geo);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];q=float(ease(v/.9))*L[-1];o=f.copy()
                    for s in np.arange(0,q,22):
                        g=lambda s:(int(np.interp(s,L,pts[:,0])),int(np.interp(s,L,pts[:,1])));cv2.line(o,g(s),g(min(s+13,q)),(165,215,252),6,cv2.LINE_AA)
                    f=o
                if lab: over(f,png(f'm{k}{m}'),lp[0],lp[1]+14*(1-e),e)
        # hero
        im=sum(S[n][0]*V[i,j] for j,n in enumerate(K) if V[i,j]>.01);al=sum(S[n][1]*V[i,j] for j,n in enumerate(K) if V[i,j]>.01)
        im=S['g'][0]*(1-lm)+im*lm;al=S['g'][1]*(1-lm[...,0])+al*lm[...,0]
        bl=(t+.6)%3.1;bw=float(np.clip(1-abs(bl-.1)/.075,0,1)) if bl<.25 else 0
        if bw>0: m=(1-lm)*bw*np.clip((700-yy)/30,0,1)[:,None,None];im=im*(1-m)+S['bl'][0]*m
        an=(np.sin(t*1.1)*1.1+np.sin(t*2.3+1)*.7+min(env[i]*9,1.6)*np.sin(t*4.1))*np.pi/180;dy=-min(env[i]*40,7)+2.5*np.sin(t*1.7);cx,cy=.51*W,1935*830/1376
        ca,sa=np.cos(an*hw),np.sin(an*hw);X=gx-cx;Y=gy-cy;sway=4*np.sin(t*.8)*np.clip(1-gy/2200,0,1)
        mx=(ca*X+sa*Y+cx+sway).astype('f4');my=(-sa*X+ca*Y+cy-dy*hw).astype('f4')
        sp=cv2.remap(np.dstack([im,al*255]).astype('f4'),mx,my,cv2.INTER_LINEAR)
        sc,x0=HERO[k];sl=0 if k in(0,5) else 1-float(ease(u/.45))
        M=np.float32([[sc,0,x0+(-1 if x0<=0 else 1)*sl*700],[0,sc,H-1935*sc+2]])
        sp=cv2.warpAffine(sp,M,(W,H),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR);q=sp[...,3:]/255
        if t>tv: fo=1-float(ease((t-tv)/.4));sp=sp*fo;q=q*fo
        if k in(1,4): sp[...,:3]*=.92
        f=f*(1-q)+sp[...,:3]
        for c in range(len(CAPS[k])):
            s,e=CT[k][c]
            if s<=t<e: o=png(f'c{k}{c}');v=float(ease((t-s)/.12));over(f,o,(W-o.shape[1])/2,1475+10*(1-v),v)
        if t>tv+.1: q=end[...,3:]/255*ease((t-tv-.1)/.5);f=f*(1-q)+end[...,:3]*q
        if k and u<.13: f+=(255-f)*.5*(1-u/.13)
        ff.stdin.write(f.clip(0,255).astype('uint8').tobytes())
    ff.stdin.close();ff.wait();return path
def caption_times(P):
    out=[]
    for k,p in enumerate(P):
        j=0;r=[]
        for c in CAPS[k]: n=len(c.split());r.append([p['w'][j][1]-.05,p['w'][min(j+n,len(p['w']))-1][2]]);j+=n
        assert j==len(p['w']),(k,j,len(p['w']))
        for a,b in zip(r,r[1:]): a[1]=b[0]
        r[-1][1]+=.25;out.append(r)
    return out
if __name__=='__main__':
    TMP=tempfile.mkdtemp();P,tv,N,V,rms,au=plan();CT=caption_times(P)
    tx=[dict(id=f'c{k}{c}',cls='c',html=h) for k,L in enumerate(CAPS) for c,h in enumerate(L)]+[dict(id=f't{k}',cls='t '+x[1],html=x[0]) for k,x in enumerate(TITLE) if x]
    tx+=[dict(id=f'm{k}{m}',cls='p',html=x[3]) for k,L in enumerate(MARKS) for m,x in enumerate(L) if x[3]]
    json.dump(tx,open(TMP+'/text.json','w'));subprocess.run(['node','marketing/instagram/tools/reel06_text.js',TMP],check=True)
    w=wave.open(TMP+'/a.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(44100);w.writeframes((au.clip(-1,1)*32767).astype('<i2').tobytes());w.close()
    b=np.linspace(0,N,13).astype(int)
    with Pool(4) as p: F=p.map(segment,[(b[i],b[i+1],f'{TMP}/{i}.mp4') for i in range(12)],chunksize=1)
    open(TMP+'/l.txt','w').write(''.join(f"file '{x}'\n" for x in F))
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',TMP+'/l.txt','-i',TMP+'/a.wav','-c:v','copy','-af','loudnorm=I=-15:TP=-1.5','-ar','44100','-ac','2','-c:a','aac','-b:a','160k','-movflags','+faststart',sys.argv[1]],check=True)
    print('duration',N/FPS,[round(p['t'],2) for p in P])
