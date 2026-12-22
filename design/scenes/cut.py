# 그림 한 장을 배경과 움직이는 조각으로 나눔: python3 cut.py kingdom brick chef yi
# 조각 목록과 움직임은 pieces.py. 결과: img/ui/scene/<이름>-bg.webp, <이름>.webp(조각 모음), scenes-data.js
import sys, os, json, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0,'../train'); sys.dont_write_bytecode=True
from bg import pullpush
W,H=1050,700; TMP=tempfile.gettempdir()+'/scenecut'; os.makedirs(TMP,exist_ok=True)
SEG=TMP+'/seg'
if not os.path.exists(SEG): subprocess.run(['swiftc','-O','seg.swift','-o',SEG],check=True)
def poly(p,K=4):
    m=Image.new('L',(W*K,H*K)); ImageDraw.Draw(m).polygon([(x*K,y*K) for x,y in p],fill=255); return np.asarray(m.resize((W,H),Image.BOX),float)/255
def grow(m,n):
    im=Image.fromarray((np.clip(m,0,1)*255).astype('uint8')); return np.asarray(im.filter(ImageFilter.MaxFilter(n) if n>0 else ImageFilter.MinFilter(-n)),float)/255
def comps(b): # 이어진 덩어리 번호
    im=Image.fromarray(np.where(b,255,0).astype('uint8')).convert('I'); a=np.array(im); n=0; out=np.zeros(a.shape,int)
    for y,x in np.argwhere(b):
        if out[y,x]: continue
        n+=1; st=[(y,x)]; out[y,x]=n
        while st:
            i,j=st.pop()
            for u,v in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
                if 0<=u<b.shape[0] and 0<=v<b.shape[1] and b[u,v] and not out[u,v]: out[u,v]=n; st.append((u,v))
    return out,n
def big(m,few=.12): # 가장 큰 덩어리와 그 12%가 넘는 것만, 안쪽 구멍은 메움
    c,n=comps(m>.4)
    if n:
        s=np.bincount(c.ravel())[1:]; keep=np.isin(c,1+np.flatnonzero(s>=s.max()*few)); m=m*grow(keep.astype(float),3)
    return m
def holes(m):
    q=np.pad(m<.5,1,constant_values=True); c,n=comps(q); return np.where((c!=c[0,0])[1:-1,1:-1],1,m)
def vision(a,b,pad=14,z=5):
    x0,y0,x1,y1=max(0,b[0]-pad),max(0,b[1]-pad),min(W,b[2]+pad),min(H,b[3]+pad); c=a.crop((x0,y0,x1,y1)); z=max(2,min(z,900/max(c.size)))
    c.resize((round(c.width*z),round(c.height*z)),Image.LANCZOS).save(TMP+'/c.png')
    if subprocess.run([SEG,TMP+'/c.png',TMP+'/m.png'],capture_output=True).returncode: return None
    m=np.zeros((H,W)); m[y0:y1,x0:x1]=np.asarray(Image.open(TMP+'/m.png').convert('L').resize(c.size,Image.BOX),float)/255; return m
def cut(A,a,p):
    b=p['box']; lim=poly(p['poly']) if 'poly' in p else poly([(b[0]-1,b[1]-1),(b[2]+1,b[1]-1),(b[2]+1,b[3]+1),(b[0]-1,b[3]+1)])
    how=p.get('cut','v')
    if how=='v':
        m=vision(A,b)
        if m is None: print('  못 찾음',p['n'],b); how='d'
        else: m=m*lim
    if how=='d': # 둘레 색과 다른 화소
        s=20; x0,y0,x1,y1=max(0,b[0]-s),max(0,b[1]-s),min(W,b[2]+s),min(H,b[3]+s); sl=np.s_[y0:y1,x0:x1]
        f=pullpush(a[sl],grow(lim,3)[sl]<.01); d=np.abs(a[sl]-f).max(-1); m=np.zeros((H,W)); m[sl]=np.clip((d-p.get('lo',12))/p.get('w',22),0,1); m=m*lim
    if how=='p': return lim
    for q in p.get('cutout',()): m=m*(1-poly(q))
    b2=np.s_[max(0,b[1]-6):b[3]+6,max(0,b[0]-6):b[2]+6]; m[b2]=holes(m[b2]) if p.get('fill',1) else m[b2]; m[b2]=big(m[b2],p.get('few',.12)); return m
def homog(q): # 네 꼭짓점(왼·앞·오른·뒤) -> 0..1 칸 좌표
    A=[]; 
    for (x,y),(u,v) in zip(q,((0,0),(1,0),(1,1),(0,1))): A+=[[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    return np.linalg.svd(np.array(A,float))[2][-1].reshape(3,3)
def checker(a,known,B): # 체스판: 줄 자리를 그림에 맞춘 뒤, 칸마다 같은 칸의 아는 화소로만 메움
    n=B['n']; q=np.array(B['q'],float); lum=a.mean(-1); im=Image.fromarray(lum.astype('f')); dark=np.where(known,np.asarray(Image.fromarray(lum.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(4)),float)-lum,0)
    T=np.linspace(0,1,200)
    def lines(q):
        M=np.linalg.inv(homog(q)); g=np.arange(n+1)/n; U,V=np.meshgrid(g[1:-1],T); P=np.concatenate([np.stack([U,V],-1),np.stack([V,U],-1)],1); P=np.concatenate([P,np.ones(P.shape[:-1]+(1,))],-1)@M.T; return P[...,:2]/P[...,2:]
    def score(q): p=lines(q); return dark[p[...,1].round().astype(int),p[...,0].round().astype(int)].sum()
    st=3.; best=score(q)
    while st>.2:
        up=False
        for i in range(4):
            for k in range(2):
                for s in (st,-st):
                    r=q.copy(); r[i,k]+=s; v=score(r)
                    if v>best: best,q,up=v,r,True
        if not up: st/=2
    print('  판 꼭짓점',q.round(1).tolist())
    yy,xx=np.mgrid[0:H,0:W]; g=np.stack([xx,yy,np.ones((H,W))],-1)@homog(q).T; g=g[...,:2]/g[...,2:]*n; c=np.floor(g).astype(int); ins=((c>=0)&(c<n)).all(-1); edge=np.abs(g-np.round(g)).min(-1)<.07; out=np.full(a.shape,np.nan)
    teal=a[...,2]>a[...,0]+20; ok=ins&known&~edge; col=[np.median(a[ok&(teal==z)&(a.mean(-1)>140)],0) for z in (False,True)]
    for i in range(n):
        for j in range(n): # 그림 속 판이 딱 번갈아 칠해져 있지는 않아서, 칸마다 보이는 색을 따름
            r=ins&(c[...,0]==i)&(c[...,1]==j); k=r&ok; z=teal[k].mean()>.5 if k.sum()>15 else (i+j)%2==0; q2=k&(np.abs(a-col[int(z)]).max(-1)<14); out[r]=np.median(a[q2],0) if q2.sum()>25 else col[int(z)]
    big=Image.fromarray(np.nan_to_num(out).clip(0,255).astype('uint8')).resize((W*4,H*4),Image.BICUBIC); d=ImageDraw.Draw(big); p=lines(q)
    for i in range(p.shape[1]): d.line([tuple(x*4) for x in p[:,i]],fill=B['ln'],width=B['lw'])
    return np.asarray(big.resize((W,H),Image.LANCZOS),float),ins
def main(names):
    import pieces; R='../../'; out=R+'img/ui/scene/'; os.makedirs(out,exist_ok=True)
    dj=R+'scenes-data.js'; data=json.loads(open(dj).read().split('=',1)[1].rstrip(';\n')) if os.path.exists(dj) else {}
    for n in names:
        S=pieces.S[n]; A=Image.open(R+f'img/ui/pic-{n}.webp').convert('RGB'); a=np.asarray(A,float); P=S['p']
        for i,p in enumerate(P):
            p.setdefault('n',str(i)); p['m']=cut(A,a,p)
            if p['m'].max()<.5: print('  비었음',n,p['n'],p['box'])
        # 앞에 있는 조각이 가린 곳은 뒤 조각에서 뺌(같은 묶음 안), 딸린 조각은 어미에서 뺌
        for i,p in enumerate(P):
            for q in P[i+1:]:
                if q.get('up')==p['n'] and q.get('erase'): p['hole']=np.maximum(p.get('hole',0),q['m'])
                elif not q.get('up') and not p.get('up') and p.get('front',1): p['m']=p['m']*(1-(q['m']>.5))
        bg=a.copy(); er=np.zeros((H,W)); known=np.ones((H,W),bool)
        for p in P:
            if p.get('erase') and not p.get('up'): er=np.maximum(er,grow(p['m'],p.get('g',5)))
        for q in S.get('wipe',()): er=np.maximum(er,poly(q))
        known=er<.01; soft=np.asarray(Image.fromarray((er*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8)),float)/255
        fill=pullpush(a,known)
        # 결 살리기: 옆에서 그대로 옮겨 오기
        for p in P:
            if isinstance(p.get('erase'),tuple):
                dx,dy=p['erase']; r=grow(p['m'],p.get('g',5))>0; ys,xs=np.nonzero(r); Y,X=np.clip(ys+dy,0,H-1),np.clip(xs+dx,0,W-1); ok=known[Y,X]&(a[Y,X,2]>a[Y,X,0]+45)&(a[Y,X,2]>150); fill[ys[ok],xs[ok]]=a[Y[ok],X[ok]]
            if 'bank' in p: # 둑과 풀밭: 둑을 따라 옆으로 옮겨 온 그림으로
                x0,y0,sl=p['bank']; r=grow(p['m'],p.get('g',5))>0; ys,xs=np.nonzero(r); o=ys<y0+sl*(xs-x0)+13; ys,xs=ys[o],xs[o]
                for dx in (-90,-75,-60,-45,-30): Y,X=np.clip(ys+round(dx*sl),0,H-1),np.clip(xs+dx,0,W-1); ok=known[Y,X]; fill[ys[ok],xs[ok]]=a[Y[ok],X[ok]]
        if 'board' in S: c,ins=checker(a,known,S['board']); fill[ins]=c[ins]
        yy,xx=np.mgrid[0:H,0:W]
        for p in P: # 말이 뛰었을 때 받침 자리에 남는 그늘
            if p.get('foot'):
                b=p['box']; rx=(b[2]-b[0])/2; e=((xx-(b[0]+b[2])/2-1)/(rx+1))**2+((yy-b[3]+rx*.5)/(rx*.55))**2; fill*=(1-.1*np.clip((1.15-e)*4,0,1))[...,None]
        if 'grass' in S:
            r=poly(S['grass']); g=(a[...,1]>a[...,0]+8)&(a[...,1]>a[...,2]+45)&(a.mean(-1)>140); y0=np.s_[0:110,330:575]; f=pullpush(a[y0],g[y0]&known[y0]); fill[y0]=f; soft=np.maximum(soft,r)
        bg=a*(1-soft[...,None])+fill*soft[...,None]
        if 'paint' in S: bg=S['paint'](bg,a)
        Image.fromarray(bg.clip(0,255).astype('uint8')).save(out+n+'-bg.webp',quality=88,method=6)
        # 조각 모음
        it=[]
        for p in P:
            if p.get('ghost'): continue
            m=p['m']; h=p.get('hole'); c=a
            if h is not None: c=a*(1-(grow(h,5)>.01)[...,None])+pullpush(a,(grow(h,5)<.01)&(m>.9))*(grow(h,5)>.01)[...,None]; 
            if p.get('open') and h is not None: m=m*(1-grow(h,3))
            ys,xs=np.nonzero(m>.02)
            if not len(ys): continue
            x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1; im=np.dstack([c,m*255])[y0:y1,x0:x1].clip(0,255).astype('uint8'); it.append((p,Image.fromarray(im,'RGBA'),int(x0),int(y0)))
        for k,im in S.get('extra',{}).items(): it.append(({'n':k,'mv':None},*im(a)))
        order=sorted(range(len(it)),key=lambda i:-it[i][1].height); X=Y=L=0; WW=max(1024,max(i[1].width for i in it)+2); pos={}
        for i in order:
            w,h=it[i][1].size
            if X+w+2>WW: X=0; Y+=L; L=0
            pos[i]=(X+1,Y+1); X+=w+2; L=max(L,h+2)
        at=Image.new('RGBA',(WW,Y+L))
        for i,q in pos.items(): at.paste(it[i][1],q)
        at.save(out+n+'.webp',quality=88,method=6)
        L=[]
        for i,(p,im,x,y) in enumerate(it):
            d={'id':p['n'],'q':[*pos[i],*im.size],'x':x,'y':y}
            if p.get('up'): d['up']=p['n'] and p['up']
            d.update(p['mv'] or {}); L.append(d)
        data[n]={'p':L,**S.get('fx',{})}; print(n,len(L),'조각',at.size,os.path.getsize(out+n+'.webp')//1024,'KB, 배경',os.path.getsize(out+n+'-bg.webp')//1024,'KB')
    open(dj,'w').write('// design/scenes/cut.py가 만든 파일이에요. 고칠 때는 design/scenes/pieces.py를 고치고 다시 만들어요\nwindow.SCENES='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
if __name__=='__main__': main(sys.argv[1:] or ['kingdom','brick','chef','yi'])
