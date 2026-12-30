import cv2, numpy as np, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='/tmp/claude-0/s/518614551105/scratchpad/bp/'
W,H=1080,1920
paper=np.array([239,241,243][::-1],np.float32)  # BGR of #f3f1ef approx
paper=np.array([236,240,243],np.float32)
ink=np.array([70,66,62],np.float32)
gold=(168,134,79)
FN='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def make(pid,out,seed,plan_side):
    random.seed(seed)
    img=cv2.imread(D+f'{pid}.jpg').astype(np.float32)
    # warm grade
    img=img*np.array([0.95,1.0,1.04],np.float32); img=np.clip(img,0,255)
    g=cv2.cvtColor(img.astype(np.uint8),cv2.COLOR_BGR2GRAY)
    g=cv2.bilateralFilter(g,9,60,60)
    e=cv2.Canny(g,40,110)
    e=cv2.GaussianBlur(e,(3,3),0).astype(np.float32)/255
    e=np.clip(e*1.6,0,1)
    wash=(g.astype(np.float32)/255)
    sk=np.ones_like(img)*paper
    # faint tonal wash
    sk=sk*(0.86+0.14*wash[...,None])
    sk=sk*(1-e[...,None]*0.85)+ink*(e[...,None]*0.85)
    # mask: diagonal soft transition
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    t=(yy - 0.18*xx - 700)/360
    m=np.clip(t,0,1); m=m*m*(3-2*m)
    comp=sk*(1-m[...,None])+img*m[...,None]
    comp=Image.fromarray(cv2.cvtColor(np.clip(comp,0,255).astype(np.uint8),cv2.COLOR_BGR2RGB))
    # overlay drawing at 2x
    S=2; ov=Image.new('RGBA',(W*S,H*S),(0,0,0,0)); d=ImageDraw.Draw(ov)
    f=ImageFont.truetype(FN,15*S)
    c=(60,58,55,200); cl=(60,58,55,120)
    def L(a,b,col=c,w=1): d.line([(a[0]*S,a[1]*S),(b[0]*S,b[1]*S)],fill=col,width=w*S)
    def tick(x,y): L((x-6,y+6),(x+6,y-6))
    # left vertical dimension chain
    x=46; ys=[150,420,640,900,1250]
    L((x,ys[0]),(x,ys[-1]),cl)
    for i,y in enumerate(ys):
        tick(x,y); L((x-12,y),(x+20,y),cl)
        if i: 
            txt=str(random.choice([600,900,1200,1500,2400,2800,3100]))
            tw=Image.new('RGBA',(120*S,24*S),(0,0,0,0));ImageDraw.Draw(tw).text((0,0),txt,font=f,fill=c)
            tw=tw.rotate(90,expand=True);ov.alpha_composite(tw,(int((x-26)*S),int(((ys[i-1]+y)/2-30)*S)))
    # top horizontal dimension chain
    y=118; xs=[90,330,560,820,1030]
    L((xs[0],y),(xs[-1],y),cl)
    for i,xv in enumerate(xs):
        tick(xv,y); L((xv,y-12),(xv,y+22),cl)
        if i: d.text((((xs[i-1]+xv)/2-22)*S,(y-28)*S),str(random.choice([1800,2100,2400,2650,3200])),font=f,fill=c)
    # small floor plan
    px,py=(760,170) if plan_side=='r' else (110,170)
    pw,ph=250,300
    wcol=(50,48,45,230)
    d.rectangle([px*S,py*S,(px+pw)*S,(py+ph)*S],outline=wcol,width=5*S)
    L((px+pw*0.55,py),(px+pw*0.55,py+ph*0.45),wcol,3); L((px,py+ph*0.6),(px+pw*0.35,py+ph*0.6),wcol,3); L((px+pw*0.55,py+ph*0.6),(px+pw,py+ph*0.6),wcol,3)
    d.arc([(px+pw*0.35)*S,(py+ph*0.6-60)*S,(px+pw*0.35+120)*S,(py+ph*0.6+60)*S],180,270,fill=(168,134,79,220),width=2*S)
    d.rectangle([(px+pw*0.62)*S,(py+ph*0.68)*S,(px+pw*0.92)*S,(py+ph*0.92)*S],outline=cl,width=S)
    d.rectangle([(px+pw*0.08)*S,(py+ph*0.1)*S,(px+pw*0.45)*S,(py+ph*0.3)*S],outline=cl,width=S)
    L((px,py+ph+26),(px+pw,py+ph+26),cl); tick(px,py+ph+26); tick(px+pw,py+ph+26)
    d.text((px*S,(py+ph+34)*S),'PLAN  1:50',font=f,fill=c)
    # gold accent line bottom-left
    #d.rectangle([70*S,(H-90)*S,290*S,(H-78)*S],fill=gold+(255,))
    ov=ov.resize((W,H),Image.LANCZOS)
    comp=comp.convert('RGBA'); comp.alpha_composite(ov)
    comp.convert('RGB').save(out,quality=94)
O='/home/user/Gor-Poghosyan/social/stories/renovation/'
make(6527069,O+'2-interior.jpg',1,'r')
make(6316065,O+'4-interior.jpg',2,'l')
make(6588580,O+'6-interior.jpg',3,'r')
make(6782567,O+'8-interior.jpg',4,'l')
