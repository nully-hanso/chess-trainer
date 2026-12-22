
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from path import *
K=4; LN=(92,60,44)
zz=lambda p:[(x/6+325,y/6+470) for x,y in p]; zf=lambda p:[(x/6+30,(y-900)/6+280) for x,y in p]; zt=lambda p:[((x-720)/6+880,y/6+360) for x,y in p]
z1=lambda p:[(x/4+30,y/4+90) for x,y in p]; z2=lambda p:[(x/3.8+40,y/3.8+330) for x,y in p]
k=lambda p:[(x*K,y*K) for x,y in p]
def finish(base,A,WT):
    W,H=base.size; im=base.resize((W*K,H*K),Image.BICUBIC); O=A.resize((W*K,H*K),Image.LANCZOS); WT=WT.resize(im.size,Image.BICUBIC)
    def m(p,blur=0):
        q=Image.new('L',im.size); ImageDraw.Draw(q).polygon(k(p),fill=255); return q.filter(ImageFilter.GaussianBlur(blur*K)) if blur else q
    d=ImageDraw.Draw(im)
    def poly(p,f,o=LN,w=1.2):
        d.polygon(k(p),fill=f)
        if o: d.line(k(list(p)+[p[0]]),fill=o,width=round(w*K),joint='curve')
    def line(p,f=LN,w=1.2): d.line(k(p),fill=f,width=max(1,round(w*K)),joint='curve')
    def keep(p,blur=0): im.paste(O,(0,0),m(p,blur))
    def smooth(p,n=12):
        q=np.array([p[0]]+list(p)+[p[-1]],float); o=[]
        for i in range(1,len(q)-2):
            a,b,c,e=q[i-1:i+3]
            for t in np.linspace(0,1,n,endpoint=False): o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3)))
        return o+[tuple(q[-1])]
    WAT=(112,184,218); BANK=(170,122,88)
    # 1) 연기 뒤의 강: 왼쪽 둑 선은 나무다리 아래까지 이어짐
    sh=smooth(z2([(800,505),(850,545),(920,580),(990,612),(1060,650),(1130,690),(1200,735)]))
    im.paste(WT,(0,0),m(sh+z2([(1300,700),(1300,600),(1290,590),(1000,480),(815,440)]),.5))
    line(sh,(98,92,60),1.2); keep(z2([(700,300),(1000,300),(1100,505),(1000,493),(960,520),(890,505),(812,500),(700,430)]),.4)
    for p in ([(1010,560),(1060,580),(1120,615)],[(1130,560),(1190,590)]): line(smooth(z2(p)),(180,222,240),.9)
    im.paste(WT,(0,0),m([(300,458),(322,459),(338,462),(352,470),(368,480),(350,484),(318,474)],.8))
    # 2) 기관차 뒤의 강: 섬 둑 아래로 철교까지
    sh=smooth(z2([(1540,905),(1470,955),(1400,985),(1300,985),(1200,955),(1100,930),(1000,925),(900,945)]))
    bk=[(x-1,y+9) for x,y in sh]
    im.paste(WT,(0,0),m(bk+z2([(900,1000),(1190,1100),(1290,1143),(1400,1118),(1440,1130),(1530,1160)]),.5)); line(smooth(z2([(1200,1112),(1290,1146),(1400,1122),(1450,1132)])),(98,92,60),1)
    poly(sh+bk[::-1],BANK,None); line(sh,(98,92,60),1.1); line(bk,(74,104,122),1)
    for p in ([(1180,1040),(1250,1062),(1330,1065)],[(1060,1000),(1120,1012)]): line(smooth(z2(p)),(180,222,240),.9)
    keep(z2([(1425,860),(1600,820),(1600,1185),(1445,1125),(1432,1050),(1405,1030),(1405,1000)]),.6)
    # 3) 나무 인도교의 왼쪽 끝(굴뚝에 가렸던 곳)
    poly(zz([(130,300),(265,235),(480,140),(720,60),(720,250),(415,400),(420,520),(130,400)]),(190,138,90),None)
    line(zz([(130,405),(420,532)]),LN,1.3)
    for i in range(2,5): x=175+i*48; line(zz([(x,285-i*22+20),(x+110,475-i*52)]),(150,102,64),.6)
    poly(zz([(118,292),(270,222),(270,242),(130,308)]),(200,150,98),LN,1)
    for x in (165,210,250): line(zz([(x,290-(x-165)*.5),(x+4,345-(x-165)*.5)]),LN,1.4)
    line(zz([(150,345),(275,290)]),LN,1.2); poly(zz([(118,300),(150,300),(150,405),(118,395)]),(176,122,78),LN,1)
    keep(zz([(278,215),(480,120),(720,20),(720,440),(430,545),(405,530),(410,400),(395,455),(330,440),(300,330),(272,330)]),.15)
    # 4) 울타리: 가려졌던 끝 두 칸은 앞 칸을 베껴 이음
    keep(zf([(0,1270),(30,1260),(140,1200),(240,1140),(350,1085),(385,1115),(388,1275),(330,1290),(280,1300),(278,1365),(170,1420),(60,1480),(0,1480)]))
    src=zf([(278,1165),(322,1135),(326,1105),(350,1090),(378,1110),(382,1278),(328,1284),(324,1235),(278,1262)])
    for n in (1,2):
        dx,dy=n*105/6,-n*50/6; o2=ImageChops.offset(O,round(dx*K),round(dy*K)); im.paste(o2,(0,0),m([(x+dx,y+dy) for x,y in src]))
    # 5) 오른쪽 굴 안
    wl=(1315,355)
    poly(zt([(850,616),(850,370),(865,300),(900,220),(960,165),(1030,130),(1100,128),(1180,168),(1240,220),(1290,300),(1330,400),(1330,840)]),(97,79,77),None); poly(zt([(850,616),(850,370),(865,300),(900,220),(960,165),(1010,140),(960,230),(935,330),(930,570)]),(128,104,96),None)
    fl=zt([(850,616),wl,(1330,360),(1330,840)]); d.polygon(k(fl),fill=(176,148,112))
    sd=Image.new('RGB',im.size,(70,56,56)); g=np.linspace(0,1,W*K)[None]*W; x0,x1=901,980
    gm=Image.fromarray(np.broadcast_to((np.clip((g-x0)/(x1-x0),0,1)*150).astype('uint8'),(H*K,W*K)).copy())
    line(zt([(850,616),wl]),(66,50,48),1)
    # 6) 흙길 + 선로
    def track(c,L,part): # 갈림길에서 겹치지 않게 침목(0)을 다 깐 뒤 레일(1)을 놓음
        nonlocal d
        s=np.arange(0,L[-1],1.5); P0=at(s,c,L); g2=np.gradient(P0/[1,S],axis=0); g2/=np.hypot(*g2.T)[:,None]; N=np.stack([-g2[:,1],g2[:,0]],1); sc=scale(P0[:,1])[:,None]
        off=lambda h:P0+N*h*sc*[1,S]
        br=(P0[:,0]>207)&(P0[:,0]<349)&(P0[:,1]>540)
        if part==0:
         bed=Image.new('L',im.size); bd=ImageDraw.Draw(bed); a,b=off(-37),off(37)
         for i in range(len(s)-1):
             if not br[i]: bd.polygon(k([a[i],a[i+1],b[i+1],b[i]]),fill=255)
         bed=bed.filter(ImageFilter.GaussianBlur(2.2*K))
         im.paste(Image.new('RGB',im.size,(229,199,146)),(0,0),bed); d=ImageDraw.Draw(im)
         # 다리 상판
         i=np.where(br)[0]; top=off(-31)[i]; bot=off(36)[i]
         if len(i):
             poly([tuple(x) for x in top]+[tuple(x) for x in bot[::-1]],(186,136,92),None)
             for j in range(0,len(i),5): line([tuple(top[j]),tuple(bot[j])],(150,104,68),.6)
             line([tuple(x) for x in top],LN,3.4); line([tuple(x) for x in top],(196,146,98),1.6)
         for t in np.arange(4,L[-1],29):
             j=int(t/1.5); q=P0[j]; T=g2[j]; n=N[j]; z=sc[j,0]
             cor=[tuple(q+(T*u*5+n*v*31)*z*[1,S]) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
             dn=[(x,y+2.4*z) for x,y in cor]; 
             for e in range(4): poly([cor[e],cor[(e+1)%4],dn[(e+1)%4],dn[e]],(124,84,60),LN,1)
             poly(cor,(172,126,92),LN,1)
        else:
         for h in (-G/2,G/2):
             r=off(h); rr=[tuple(x) for x in r]; z=1
             for j in range(0,len(rr)-6,6):
                 seg=rr[j:j+8]; z=sc[j,0]; line([(x,y+.6) for x,y in seg],(74,68,76),5.2*z)
             for j in range(0,len(rr)-6,6): line(rr[j:j+8],(142,140,150),3.2*sc[j,0])
             for j in range(0,len(rr)-6,6): line([(x,y-.7) for x,y in rr[j:j+8]],(196,196,204),1.1*sc[j,0])
    sp=np.array(smooth([(402,254),(366,266),(320,281),(275,296),(240,308),(212,319),(187,331),(163,343.5),(144.7,354.9)],20)); dd=np.diff(sp,axis=0)
    side=(sp,np.r_[0,np.cumsum(np.hypot(dd[:,0],dd[:,1]/S)/scale(sp[1:,1]))])
    for part in (0,1): track(*side,part); track(*arc(),part)
    # 굴 속은 어둡게, 앞에 있는 것(굴 돌·언덕·다리 난간)은 원래 그림으로 덮음
    im.paste(sd,(0,0),ImageChops.multiply(gm,m(zt([(850,616),(850,370),(865,300),(900,220),(960,165),(1030,130),(1100,128),(1180,168),(1240,220),(1290,300),(1330,400),(1330,840)]),.3)))
    d=ImageDraw.Draw(im)
    pil=zt([(778,440),(850,440),(850,616),(775,583)]); poly(pil,(201,172,152),LN,1.1); line(zt([(776,530),(850,560)]),(130,98,82),.8)
    keep(RT(zt)); keep(zt([(700,0),(1330,0),(1330,420),(1290,300),(1240,220),(1180,170),(1100,130),(1030,130),(960,165),(905,215),(868,290),(850,370),(850,470),(740,470),(700,300)])); keep(LT(z1),.1)
    keep(z2([(640,945),(700,972),(1140,1163),(1140,1222),(1195,1250),(1230,1290),(1180,1330),(1000,1300),(600,1070),(604,1005),(640,1005)]),.2)
    line([(210.5,581.5),(338.5,638)],LN,3.6); line([(210.8,581.2),(338,637.6)],(208,164,114),2)
    out=im.resize((W,H),Image.LANCZOS); out.save('bg.png')
# 기차를 가리는 앞쪽 모양
RT=lambda z:z([(1330,470),(1318,380),(1290,300),(1240,220),(1180,170),(1100,130),(1060,0),(2200,0),(2200,900),(1395,900),(1395,858),(1312,828),(1318,700),(1325,560)])
LT=lambda z:z([(222,520),(222,330),(228,270),(250,200),(290,150),(330,125),(330,0),(-300,0),(-300,520)])
