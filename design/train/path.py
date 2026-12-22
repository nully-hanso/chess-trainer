import numpy as np
S=.5 # 땅의 세로 눌림
# 선로 가운데(화면 좌표). 왼쪽 굴 -> 굽이 -> 다리 -> 오른쪽 굴
P=[(-120,129),(-20,162),(85,197),(150,219),(200,239),(233,262),(236,288),(208,316),(165,342),(122,371),(90,405),(74,445),(80,487),(112,524),(163,554),(222,579),(285,603),(350,632),(430,657),(520,667),(610,653),(690,622),(764,585),(840,544),(910,508),(973,474),(1060,427),(1180,362)]
def curve(n=60):
    p=np.array(P,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]; t=np.linspace(0,1,n,endpoint=False)[:,None]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    c=np.vstack(o)
    k=np.hanning(61); k/=k.sum(); pad=np.vstack([np.repeat(c[:1],30,0),c,np.repeat(c[-1:],30,0)])
    return np.stack([np.convolve(pad[:,i],k,'valid') for i in (0,1)],1)
def scale(y): return np.interp(y,[190,660],[.68,1.12])
G=43 # 두 레일 사이(기차 단위)
def arc():
    c=curve(); d=np.diff(c,axis=0); ds=np.hypot(d[:,0],d[:,1]/S)/scale((c[1:,1]+c[:-1,1])/2); return c,np.r_[0,np.cumsum(ds)]
def at(s,c,L): return np.stack([np.interp(s,L,c[:,i]) for i in (0,1)],-1)
