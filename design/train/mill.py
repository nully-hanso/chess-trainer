# 풍차: 날개를 지우고 뒤(하늘·언덕·지붕·탑)를 이음 + 도는 날개 그림
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from draw import LN
w=lambda p:[(x/8+785,y/8) for x,y in p]; K=4
def mill(bg,A,pullpush):
    W,H=bg.size; a=np.asarray(A,float); lum=a.mean(-1)
    def m(p,dil=0):
        q=Image.new('L',(W*K,H*K)); ImageDraw.Draw(q).polygon([(x*K,y*K) for x,y in p],fill=255); q=q.resize((W,H),Image.BOX)
        return np.asarray(q.filter(ImageFilter.MaxFilter(dil)) if dil else q,float)/255
    bl=np.zeros((H,W))
    for p in ([(230,30),(545,345),(500,410),(530,500),(500,520),(100,160),(110,115),(145,115)],[(955,70),(1080,205),(745,520),(690,470),(600,520),(590,480),(620,440)],[(375,575),(445,635),(515,585),(545,600),(175,1005),(55,875)],[(600,580),(1025,965),(900,1065),(590,745),(655,680),(570,600)],[(500,490),(610,490),(615,600),(500,600)]): bl=np.maximum(bl,m(w(p),9))
    blade=bl.copy()
    roof=[(625,322),(560,342),(500,395),(440,480),(375,580),(445,640),(560,665),(700,660),(800,640),(890,600),(860,530),(810,470),(700,355)]
    tow=[(412,630),(375,790),(310,1155),(420,1200),(600,1228),(800,1205),(925,1150),(870,800),(860,625),(700,660),(560,665),(445,640)]
    bl=np.maximum(bl,m(w(roof)))
    sky=[(-200,-10),(1400,-10),(1400,880),(1160,830),(865,745),(600,700),(380,832),(180,752),(0,680),(-200,640)]
    hA=[(-200,640),(0,680),(180,752),(400,840),(400,880),(260,850),(150,830),(60,822),(0,842),(-200,880)]
    hB=[(0,842),(60,822),(150,830),(260,850),(400,880),(400,1000),(0,1003)]
    hC=[(850,740),(1160,830),(1160,850),(980,895),(850,945)]; hD=[(850,945),(980,895),(1160,850),(1160,1090),(850,1085)]
    out=np.asarray(bg,float); tm=np.maximum(m(w(tow),3),m(w(roof),3))
    for p,low in ((sky,195),(hA,165),(hB,140),(hC,165),(hD,150),(tow,205),(roof,115)):
        r=m(w(p)); inn=(m(w(p))>.99)&((bl<.01) if p is not roof else (blade<.01))&(lum>low)
        if p not in (tow,roof): inn&=tm<.01
        inn=np.asarray(Image.fromarray((inn*255).astype('uint8')).filter(ImageFilter.MinFilter(3)))>0
        f=pullpush(a,inn); k=(r*bl)[...,None]; out=out*(1-k)+f*k
    im=Image.fromarray(out.clip(0,255).astype('uint8')).resize((W*K,H*K),Image.BICUBIC); d=ImageDraw.Draw(im)
    keep=im.copy()
    def ln(p,c=LN,t=1.4): d.line([(x*K,y*K) for x,y in w(p)],fill=c,width=round(t*K),joint='curve')
    G=(96,140,112)
    ln([(100,722),(180,752),(400,840)],G,.8); ln([(60,822),(150,830),(260,850),(400,880)],G,.8); ln([(850,945),(980,895),(1010,886)],G,.8); ln([(860,743),(930,758)],G,.8)
    # 탑과 지붕을 다시 위로
    t=Image.new('L',im.size); td=ImageDraw.Draw(t); 
    for p in (tow,roof): td.polygon([(x*K,y*K) for x,y in w(p)],fill=255)
    im.paste(keep,(0,0),t); d=ImageDraw.Draw(im)
    def sm(p):
        q=np.array(p,float)
        for _ in range(3): q=np.vstack([q[:1],np.stack([q[:-1]*.75+q[1:]*.25,q[:-1]*.25+q[1:]*.75],1).reshape(-1,2),q[-1:]])
        return [tuple(x) for x in q]
    ln(sm(roof[4:9]+[roof[9]])); ln(sm([roof[9],roof[10],roof[11],roof[12],roof[0],roof[1],roof[2],roof[3],roof[4]])); ln([(412,645),(375,790),(310,1150)]); ln([(860,640),(870,800),(925,1140)])
    for q in ([(610,345),(585,400),(560,470)],[(650,350),(690,430),(705,520),(712,650)],[(470,470),(520,500),(560,505)],[(712,560),(790,565),(850,545)],[(420,560),(400,600)],[(780,570),(790,630)],[(600,420),(690,440)]): ln(sm(q),(150,84,62),.6)
    o2=np.asarray(im.resize((W,H),Image.LANCZOS),float); z=np.asarray(Image.fromarray(((bl>0)*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.6)),float)[...,None]/255
    b=np.asarray(bg,float); return Image.fromarray((b*(1-z)+o2*z).clip(0,255).astype('uint8'))
def rotor(px=320):
    # 화면 단위 160x160, 2배. 원래 날개와 같은 모양 네 장
    k=8; im=Image.new('RGBA',(160*k,160*k),LN+(0,)); d=ImageDraw.Draw(im)
    for q in range(4):
        t=np.radians(q*90+222.5); u=np.array([np.cos(t),np.sin(t)]); v=np.array([-u[1],u[0]]); P=lambda a,b:tuple((80+u*a+v*b)*k)
        d.polygon([P(24,2),P(73,2),P(73,16),P(24,16)],fill=(250,238,214)); L=lambda a,b,s:d.line([a,b],fill=LN,width=round(s*k))
        for i in range(7): x=24+49*i/6; L(P(x,2),P(x,16),1.1 if i in(0,6) else .8)
        L(P(24,16),P(73,16),1.2); L(P(24,9),P(73,9),.8)
        L(P(4,0),P(76,0),5.2); d.line([P(4,0),P(75,0)],fill=(176,128,104),width=round(3*k))
    for r,c in ((6.6,LN),(5.4,(186,116,82)),(2.6,LN),(1.8,(206,146,104))): d.ellipse([(80-r)*k,(80-r)*k,(80+r)*k,(80+r)*k],fill=c)
    return im.resize((px,px),Image.LANCZOS)
