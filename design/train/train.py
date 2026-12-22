# Blender: 기차 조각을 방향별로 뽑음.  blender -b -P train.py -- 결과폴더 시작 끝 간격 [조각]
import bpy, math, sys, os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; OUT=a[0]; H=range(int(a[1]),int(a[2])+1,int(a[3])); ONLY=a[4:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
sc.render.resolution_x=sc.render.resolution_y=640; sc.render.image_settings.color_mode='RGBA'
VIEW=160 # 한 변에 들어가는 기차 단위
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=VIEW; cam.data.clip_end=2000
P=math.radians(30); cam.rotation_euler=(math.pi/2-P,0,0); T=Vector((0,0,30)); cam.location=T+Vector((0,-math.cos(P),math.sin(P)))*600
def lin(c): return tuple(((x/255)/12.92 if x/255<.04045 else ((x/255+.055)/1.055)**2.4) for x in c)
LIGHT=Vector((-.45,-.45,.77)).normalized()
def mat(col,dark=.74,hi=1.08):
    # 납작한 만화 음영: 빛 방향과의 각도로 세 단계
    key=(col,dark,hi)
    if key in M: return M[key]
    m=bpy.data.materials.new('m'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    g=n.new('ShaderNodeNewGeometry'); d=n.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; d.inputs[1].default_value=LIGHT
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='LINEAR'; e=r.color_ramp.elements
    f=lambda k:lin([min(255,x*k) for x in col])+(1,)
    e[0].position=0;e[0].color=f(dark); e[1].position=.95; e[1].color=f(hi)
    x=e.new(.28); x.color=f(dark+.05); x=e.new(.40); x.color=f(.97); x=e.new(.8); x.color=f(1)
    em=n.new('ShaderNodeEmission'); o=n.new('ShaderNodeOutputMaterial')
    mp=n.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-.7; mp.inputs[2].default_value=1
    l.new(g.outputs['Normal'],d.inputs[0]); l.new(d.outputs['Value'],mp.inputs[0]); l.new(mp.outputs[0],r.inputs[0]); l.new(r.outputs[0],em.inputs[0]); l.new(em.outputs[0],o.inputs[0]); M[key]=m; return m
M={}; ROOT=None; FACE=[]
NL=bpy.data.collections.new('noline'); sc.collection.children.link(NL)
def add(o,col,parent=None,smooth=False,**k):
    if k.pop('nl',0) or k.get('dark')==1: NL.objects.link(o)
    o.data.materials.append(mat(col,**k)); o.parent=parent or ROOT
    if smooth: 
        for p in o.data.polygons: p.use_smooth=True
    return o
def mesh(v,f,col,parent=None,smooth=False,**k):
    m=bpy.data.meshes.new('x'); m.from_pydata(v,[],f); m.update(); o=bpy.data.objects.new('x',m); sc.collection.objects.link(o); return add(o,col,parent,smooth,**k)
def box(x0,x1,y0,y1,z0,z1,col,parent=None,bev=0,**k):
    v=[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    o=mesh(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col,parent,**k)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
def lathe(pr,col,parent=None,loc=(0,0,0),axis='z',n=40,**k):
    v=[];f=[]
    for r,z in pr:
        for i in range(n):
            t=2*math.pi*i/n; c,s=r*math.cos(t),r*math.sin(t); v.append({'z':(c,s,z),'x':(z,c,s),'y':(c,z,s)}[axis])
    for j in range(len(pr)-1):
        for i in range(n):
            q=(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i); f.append(q if axis!='y' else q[::-1])
    o=mesh([(x+loc[0],y+loc[1],z+loc[2]) for x,y,z in v],f,col,parent,True,**k); return o
CR=(248,226,180); GOLD=(246,190,92); WHL=(112,122,142); WD=(128,92,68); TRIM=(247,216,164); INK=(82,56,44)
def ball(r,loc,col,parent,sq=1,**k): return lathe([(r*math.sin(math.pi*i/14),-r*sq*math.cos(math.pi*i/14)) for i in range(15)],col,parent,loc,n=24,**k)
def smile(par,z,r,s=1):
    # 얼굴은 늘 보는 쪽을 향함
    for x in (-.38,.38): ball(1.15*s,(x*r*1.05,-r*.93,z+r*.12),INK,par,1.35,dark=1,hi=1)
    pts=[]
    for i in range(9):
        t=math.pi*(1.15+.7*i/8); X=math.cos(t)*r*.42; Z=math.sin(t)*r*.42-r*.02; pts.append((X,-math.sqrt(max(0,r*r-X*X-Z*Z))-.3,z+Z))
    for i in range(8):
        a,b=Vector(pts[i]),Vector(pts[i+1]); ball(.55*s,tuple((a+b)/2),INK,par,1,dark=1,hi=1)
def piece(kind,x,y,z,face=True):
    e=bpy.data.objects.new('p',None); sc.collection.objects.link(e); e.parent=ROOT; e.location=(x,y,z); FACE.append(e)
    B=[(0,0),(10.5,0),(10.5,3),(9,5),(7.8,7)]
    if kind=='pawn': lathe(B+[(5.4,14),(5,18),(7.6,19),(7.6,21),(4,22)],CR,e); ball(8.4,(0,0,28.4),CR,e); face and smile(e,28,8)
    if kind=='rook':
        lathe(B+[(6.4,16),(6.2,20),(8.6,22),(8.6,24),(7.6,25),(8.4,34),(8.4,35),(5.6,35),(5.6,33),(0,33)],CR,e)
        for i in range(6): t=i*math.pi/3+.5; o=box(-2.1,2.1,-1.6,1.6,34,38.5,CR,e); o.location=(7*math.cos(t),7*math.sin(t),0); o.rotation_euler=(0,0,t+math.pi/2)
        face and smile(e,29.5,8.3)
    if kind=='queen':
        lathe(B+[(6,17),(5.6,21),(8.4,22),(8.4,24),(6.6,25),(7.8,35),(0,35)],CR,e); lathe([(7.9,33),(8.8,40),(7.4,40),(6.8,35)],GOLD,e)
        for i in range(6): t=i*math.pi/3+.5; ball(2.1,(8.2*math.cos(t),8.2*math.sin(t),41.5),GOLD,e)
        face and smile(e,29.5,7.6)
    if kind=='bishop': lathe(B+[(5.6,16),(5.2,20),(7.8,21),(7.8,23),(5,24),(7.6,29),(7,34),(3.6,40),(0,42)],CR,e); ball(2.2,(0,0,43.5),CR,e); face and smile(e,30.5,7.4)
    if kind=='knight':
        FACE.pop(); lathe(B+[(7,9),(7.4,12),(0,12.5)],CR,e)
        def ext(pr,w,bv,col):
            cu=bpy.data.curves.new('k','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=w; cu.bevel_depth=bv; cu.bevel_resolution=4; cu.resolution_u=6; q=cu.splines.new('BEZIER'); q.bezier_points.add(len(pr)-1); q.use_cyclic_u=True
            for i,(X,Z) in enumerate(pr): p=q.bezier_points[i]; p.co=(X*.92,Z*.95+1,0); p.handle_left_type=p.handle_right_type='AUTO'
            o=bpy.data.objects.new('k',cu); sc.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
            o=bpy.data.objects.new('k',me); sc.collection.objects.link(o); me.materials.clear(); o.rotation_euler=(math.pi/2,0,0); add(o,col,e,True)
        ext([(-6,10),(-8,18),(-7.5,26),(-4.5,33),(-.5,37),(1,41.5),(3.4,37.5),(7,34),(10.5,29.5),(15,25),(15.6,21.5),(13.4,19.4),(10,20.4),(6.6,22),(5,19),(6.4,14),(6.6,10)],2.6,1.9,CR)
        ext([(-5,13),(-10,16),(-10.6,22),(-10.2,28),(-7.8,33.5),(-3.5,38),(-.5,39),(-3,33),(-6,26),(-6.4,19)],1.5,.8,(222,186,136))
        for s in (-1,1): ball(1.15,(3.6,s*4.4,29.5),INK,e,1.3,dark=1,hi=1); ball(.7,(11,s*4.2,24),INK,e,1,dark=1,hi=1)
def wheel(x,y,r,spoke=True):
    s=-1 if y<0 else 1
    lathe([(0,-2),(r,-2),(r,2),(r*.72,2.4),(r*.66,1.2),(r*.3,1.2),(r*.26,2.8),(0,2.8)] if s>0 else [(0,-2.8),(r*.26,-2.8),(r*.3,-1.2),(r*.66,-1.2),(r*.72,-2.4),(r,-2),(r,2),(0,2)],WHL,None,(x,y,r),axis='y',n=28,dark=.7)
def car(col,ps):
    L=36;Wd=21;z0=13;z1=37
    box(-L+3,L-3,-14,14,9,14,(96,72,62))
    for x in (-21,21):
        for y in (-20,20): wheel(x,y,8)
    # 상자: 네 벽 + 바닥, 밝은 테두리
    box(-L,L,-Wd,-Wd+2.4,z0,z1,col); box(-L,L,Wd-2.4,Wd,z0,z1,col); box(-L,-L+2.4,-Wd+2.4,Wd-2.4,z0,z1,col); box(L-2.4,L,-Wd+2.4,Wd-2.4,z0,z1,col)
    box(-L+2.4,L-2.4,-Wd+2.4,Wd-2.4,z0,z0+2,WD)
    for y in (-Wd+2.6,Wd-2.6): box(-L+2.4,L-2.4,min(y,y*.985),max(y,y*.985),z0,z1-1,WD,dark=.8)
    for x in (-L+2.6,L-2.6): box(min(x,x*.99),max(x,x*.99),-Wd+2.6,Wd-2.6,z0,z1-1,WD,dark=.8)
    t=1.1
    box(-L-t,L+t,-Wd-t,-Wd+3.2,z1,z1+2.4,TRIM); box(-L-t,L+t,Wd-3.2,Wd+t,z1,z1+2.4,TRIM); box(-L-t,-L+3.2,-Wd+3.2,Wd-3.2,z1,z1+2.4,TRIM); box(L-3.2,L+t,-Wd+3.2,Wd-3.2,z1,z1+2.4,TRIM)
    li=tuple(min(255,int(c*.55+255*.45)) for c in col)
    for s in (-1,1): # 옆면 칸 무늬
        y=s*(Wd+.25)
        for x0,x1,a,b in [(-31,31,z0+4.2,z0+5.2),(-31,31,z1-5.2,z1-4.2)]+[(x-.5,x+.5,z0+4.2,z1-4.2) for x in (-30.5,-10.3,10.3,30.5)]: box(x0,x1,min(y,y-s*.3),max(y,y-s*.3),a,b,li,dark=.85,nl=1)
    box(L,L+7,-2,2,14,17,(96,72,62))
    for i,(k,f) in enumerate(ps): piece(k,[-17,17][i] if len(ps)==2 else [-23,0,23][i],0,z0+13,f)
RED=(212,94,90); DR=(186,72,72)
def engine():
    box(-46,40,-17,17,11,18,DR); box(-47,42,-19.5,19.5,17.5,20,TRIM)
    for x,r in ((-32,11),(-9,11),(14,8.5),(31,7.5)):
        for y in (-20,20): wheel(x,y,r)
    for y in (-23.6,23.6): box(-32,16,y-.9,y+.9,10,12.4,(176,184,200),bev=.6)
    # 보일러
    b=17; lathe([(0,-18),(b,-18),(b,40),(0,40)],RED,None,(0,0,37),axis='x',n=56)
    for x in (-8,18): lathe([(b,x-1.3),(b+.9,x-1.3),(b+.9,x+1.3),(b,x+1.3)],TRIM,None,(0,0,37),axis='x',n=56)
    lathe([(b,37),(b+2,37),(b+2,44),(b-1.5,45.5),(b-2.5,45.5)],RED,None,(0,0,37),axis='x',n=56)
    lathe([(b-2.3,44.5),(b-3,45.8),(b-8,47),(0,47.6)],(252,224,168),None,(0,0,37),axis='x',n=56,dark=.9)
    for s in (-1,1):
        ball(1.9,(47,s*5.6,40),INK,None,1.45,dark=1,hi=1); ball(.7,(48.8,s*5.6-.5,41.4),(255,255,255),None,1,dark=1,hi=1); ball(2.5,(45.9,s*9.6,34),(244,160,132),None,.75,dark=1,hi=1)
    for i in range(11):
        t=math.pi*(1.17+.66*i/10); ball(.75,(47.6,math.cos(t)*5,36.6+math.sin(t)*5),INK,None,1,dark=1,hi=1)
    # 굴뚝·돔·등
    lathe([(6,50),(5.6,54),(5.6,66),(8.4,67.5),(8.8,72),(8.4,74),(6.2,74),(5.8,70),(0,69)],RED,None,(28,0,0))
    lathe([(7,50),(7,57),(5.8,61),(3,63.4),(0,64)],GOLD,None,(4,0,0))
    lathe([(0,38),(5.4,38),(5.8,42),(4.6,43.4)],DR,None,(0,0,59),axis='x',n=28); lathe([(4.6,43.2),(3,44.4),(0,44.8)],(255,236,170),None,(0,0,59),axis='x',n=28,dark=.95)
    # 운전실
    x0,x1=-46,-18
    box(x0,x1,-19,19,18,62,RED)
    for s in (-1,1): y=s*19.2; box(-41,-24,min(y,y+s*.8),max(y,y+s*.8),40,58,TRIM); y=s*20; box(-39,-26,min(y,y+s*.6),max(y,y+s*.6),42,56,(196,226,236),dark=.9)
    for s in (-1,1): box(x1,x1+.8,min(s*10,s*16.5),max(s*10,s*16.5),49,59,(196,226,236),dark=.9)
    v=[];n=12
    for x in (x0-4,x1+4):
        for i in range(n+1):
            t=i/n*2-1; v.append((x,t*22.5,61.5+8.5*(1-t*t)))
        for i in range(n+1):
            t=1-i/n*2; v.append((x,t*22.5,58.7+8.5*(1-t*t)))
    m=2*(n+1); f=[tuple(range(m))[::-1],tuple(range(m,2*m))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]; mesh(v,f,(250,214,140))
    # 앞 치마
    v=[(38,-18,18),(38,18,18),(56,0,4),(38,-20,3),(38,20,3),(50,0,17)]
    v=[(39,-17,18),(39,17,18),(48,-9,18),(48,9,18),(39,-20,3),(39,20,3),(56,-9,3),(56,9,3)]
    mesh(v,[(0,2,3,1),(2,6,7,3),(0,4,6,2),(1,3,7,5),(4,5,7,6),(0,1,5,4)],DR,dark=.8)
    for y in (-6,-2,2,6): mesh([(49.2,y-.9,16),(49.2,y+.9,16),(56,y+.9,5),(56,y-.9,5)],[(0,1,2,3),(3,2,1,0)],(120,36,44),dark=1,hi=1)
    box(-54,-46,-2,2,14,17,(96,72,62))
KIT={'engine':engine,'car1':lambda:car((104,178,172),[('knight',0),('queen',1)]),'car2':lambda:car((248,190,88),[('rook',1),('pawn',1)]),'car3':lambda:car((140,186,98),[('bishop',1),('knight',0)]),'car4':lambda:car((230,120,84),[('pawn',1),('rook',1)])}
# 갈색 테두리선
sc.render.use_freestyle=True; vl=bpy.context.view_layer; vl.use_freestyle=True; fs=vl.freestyle_settings; fs.crease_angle=math.radians(125)
ls=fs.linesets[0] if fs.linesets else fs.linesets.new('l')
if ls.linestyle is None: ls.linestyle=bpy.data.linestyles.new('s')
ls.select_silhouette=True; ls.select_crease=True; ls.select_border=True; ls.linestyle.color=lin(INK); ls.linestyle.thickness=3.9; ls.select_by_collection=True; ls.collection=NL; ls.collection_negation='EXCLUSIVE'; ls.linestyle.use_chaining=True
for name,fn in KIT.items():
    if ONLY and name not in ONLY: continue
    for o in list(sc.collection.objects):
        if o is not cam: bpy.data.objects.remove(o)
    FACE.clear(); ROOT=None; r=bpy.data.objects.new('root',None); sc.collection.objects.link(r); ROOT=r; fn()
    for h in H:
        r.rotation_euler=(0,0,-math.radians(h))
        for e in FACE: e.rotation_euler=(0,0,math.radians(h))
        sc.render.filepath=os.path.join(OUT,f'{name}_{h+100:03d}.png'); bpy.ops.render.render(write_still=True)
