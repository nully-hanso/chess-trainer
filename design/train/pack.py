# 방향별 그림을 시트로 묶고, 앱이 쓸 선로 좌표를 뽑음
import numpy as np, json, sys
from PIL import Image
from path import *
D,OUT=sys.argv[1],sys.argv[2]; HS=range(-52,137,4); N=len(HS); COL=8; U=2 # 기차 단위 하나 = 2픽셀
c,L=arc(); s=np.arange(0,L[-1],12); p=at(s,c,L)
meta={}
for n in ('engine','car1','car2','car3','car4'):
    ims=[Image.open(f'{D}/{n}_{h+100:03d}.png').convert('RGBA') for h in HS]
    b=np.array([i.getchannel('A').point(lambda v:255*(v>8)).getbbox() for i in ims]); x0,y0,x1,y1=b[:,0].min()//4*4,b[:,1].min()//4*4,-(-b[:,2].max()//4)*4,-(-b[:,3].max()//4)*4
    w,h=int(x1-x0)//2,int(y1-y0)//2; sh=Image.new('RGBA',(w*COL,h*-(-N//COL)))
    for i,im in enumerate(ims):
        q=im.crop((x0,y0,x1,y1)); a=np.asarray(q,float).copy(); a[...,:3]*=a[...,3:]/255 # 테두리에 검은 물 안 들게 미리 곱해 줄임
        a=a.reshape(h,2,w,2,4).mean((1,3)); a[...,:3]=np.where(a[...,3:]>0,a[...,:3]*255/np.maximum(a[...,3:],1e-3),0)
        sh.paste(Image.fromarray(a.round().clip(0,255).astype('uint8')),(i%COL*w,i//COL*h))
    sh.save(f'{OUT}/{n}.webp',quality=86,alpha_quality=92,method=6)
    # 바닥 원점: 가운데 (320, 320+30*cos30*4)
    meta[n]=[w,h,round(float(320-x0)/2/U,2),round((320+30*.8660254*4-float(y0))/2/U,2)]
Image.open('bg.png').save(f'{OUT}/bg.webp',quality=90,method=6); Image.open('rotor.png').save(f'{OUT}/rotor.webp',quality=90,method=6)
print(json.dumps(meta)); print('['+','.join(f'{x:.1f},{y:.1f}'.replace('.0','') for x,y in p)+']')
