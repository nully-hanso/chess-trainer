import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from path import *
A=Image.open('../../img/ui/pic-train.webp').convert('RGB'); W,H=A.size; K=4
z1=lambda p:[(x/4+30,y/4+90) for x,y in p]; z2=lambda p:[(x/3.8+40,y/3.8+330) for x,y in p]; z3=lambda p:[(x/3.6+620,y/3.6+340) for x,y in p]
def mask(polys,blur=0):
    m=Image.new('L',(W*K,H*K)); d=ImageDraw.Draw(m)
    for p in polys: d.polygon([(x*K,y*K) for x,y in p],fill=255)
    m=m.resize((W,H),Image.BOX)
    return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m
def pullpush(img,known):
    # 아는 화소에서 빈 곳을 부드럽게 채움
    lv=[(img*known[...,None],known.astype(float))]
    while min(lv[-1][1].shape)>2:
        c,w=lv[-1]; h2,w2=(w.shape[0]+1)//2,(w.shape[1]+1)//2
        c=np.pad(c,((0,h2*2-c.shape[0]),(0,w2*2-c.shape[1]),(0,0))); w=np.pad(w,((0,h2*2-w.shape[0]),(0,w2*2-w.shape[1])))
        c=c.reshape(h2,2,w2,2,3).sum((1,3)); w=w.reshape(h2,2,w2,2).sum((1,3)); s=np.minimum(1,w)/np.maximum(w,1e-6); lv.append((c*s[...,None],w*s))
    c,w=lv[-1]; out=np.where(w[...,None]>1e-6,c/np.maximum(w,1e-6)[...,None],c.sum((0,1))/max(w.sum(),1e-6)) # 모르는 칸은 평균색
    for c,w in lv[-2::-1]:
        up=np.asarray(Image.merge('RGB',[Image.new('L',(1,1))]*3)) if 0 else np.stack([np.asarray(Image.fromarray(out[...,i].astype('f')).resize((w.shape[1],w.shape[0]),Image.BILINEAR)) for i in range(3)],-1)
        out=c+(1-w)[...,None]*up
    return out
L1=z1([(700,560),(800,540),(960,560),(1080,480),(1290,490),(1330,640),(1330,790),(1010,930),(740,1060),(560,1150),(430,1260),(350,1400),(90,1400),(80,1330),(100,1200),(110,1070),(255,925),(330,890),(420,790),(590,730),(640,660)])
L2=z2([(75,140),(200,0),(380,40),(400,170),(330,330),(345,440),(420,480),(540,500),(610,560),(700,580),(840,590),(850,680),(960,660),(1000,1000),(860,1010),(640,970),(560,1010),(400,920),(230,790),(90,620),(30,470),(40,330)])
SM=z2([(815,490),(1000,500),(1150,500),(1260,620),(1280,760),(1180,760),(980,650),(820,560)])
EN=z2([(820,680),(1140,680),(1200,730),(1310,820),(1390,900),(1400,1040),(1425,1160),(1400,1230),(1180,1210),(850,1010)])
XX=[(880,440),(901,443),(929,477),(929,506),(880,506)]
X2=[(290,500),(312,500),(312,514),(290,514)]
BT=[(395,622),(520,640),(640,625),(700,615),(700,665),(640,672),(520,692),(400,690),(360,672),(350,650)]
TN=z1([(228,395),(480,470),(760,560),(760,650),(640,690),(222,520)])
R1=z3([(80,900),(160,770),(260,770),(300,690),(380,690),(420,600),(500,530),(590,560),(640,470),(700,570),(760,450),(870,380),(940,350),(985,380),(1000,560),(1310,540),(1310,600),(1090,690),(860,830),(620,960),(320,1100),(200,1120),(80,1050)])
if __name__=='__main__':
    a=np.asarray(A,float); lum=a.mean(-1)
    train=np.asarray(mask([L1,L2,SM,EN,R1,BT,TN,XX,X2]))>0
    # 풀빛 화소만 믿음: 테두리선·꽃·흙·물은 뺌
    r,g,b=a[...,0],a[...,1],a[...,2]
    grass=(g>r-6)&(g-b>55)&(lum>140)
    gi=Image.fromarray((grass*255).astype('uint8')).filter(ImageFilter.MinFilter(5)); known=(np.asarray(gi)>0)&~np.asarray(Image.fromarray((train*255).astype('uint8')).filter(ImageFilter.MaxFilter(5))).astype(bool)
    G=pullpush(a,known); rng=np.random.default_rng(3); n=np.asarray(Image.fromarray(rng.normal(0,1.6,(H//7,W//7)).astype('f')).resize((W,H),Image.BICUBIC)); G=np.clip(G+n[...,None],0,255)
    m=np.asarray(mask([L1,L2,SM,EN,R1,BT,TN,XX,X2],1.5),float)[...,None]/255
    out=a*(1-m)+G*m

    wk=(b>r+45)&(b>150)&(g>140)&~(np.asarray(mask([SM,EN,L2],2))>0); wk[:350]=0
    WT=np.clip(pullpush(a,wk),0,255).astype('uint8')
    base=Image.fromarray(out.astype('uint8')); base.save('g0.png')
    from draw import finish; finish(base,A,Image.fromarray(WT))
    from mill import mill,rotor
    B=mill(Image.open('bg.png').convert('RGB'),A,pullpush); B.save('bg.png'); rotor().save('rotor.png')
