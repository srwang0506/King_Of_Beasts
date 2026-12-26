# -*- coding:utf-8 -*-
"""万兽之王  |  Stage previsualisation  ·  Blender 5.0
Run in a fresh background process. No add-ons, handlers or auto-run code required.
"""
from pathlib import Path
import bpy, sys, math, random, csv, json, time
from math import pi, sin, cos, atan2, sqrt, tau, radians
from mathutils import Vector, Matrix
root=Path(__file__).resolve().parent
# Resources are resolved relative to the project entry point.
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
test='draft' in args
out=root/'渲染预览'
import numpy as np
random.seed(317)
R=random.random
U=random.uniform
V=Vector
T=time.time()
def report(s): print('STAGE',round(time.time()-T,2),s,flush=True)
if not bpy.app.background:raise RuntimeError('请用独立的 Blender 后台进程生成舞台。')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
D=bpy.data
sc=bpy.context.scene
sc.name='万兽之王 | 四面台 · 灯光与机械'
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
sc.cycles.samples=24
sc.cycles.max_bounces=2
sc.cycles.diffuse_bounces=0
sc.cycles.glossy_bounces=1
# Dense fans overlap. Allow each ray to cross both sides of every lit shell
# without losing the visible LED surface behind the beams.
sc.cycles.transparent_max_bounces=160
sc.cycles.min_transparent_bounces=112
sc.cycles.use_denoising=True
sc.cycles.preview_samples=6
sc.cycles.use_preview_denoising=True
sc.cycles.use_light_tree=True
sc.cycles.sample_clamp_indirect=3
sc.cycles.sample_clamp_direct=12
sc.render.resolution_x=2160
sc.render.resolution_y=1080
sc.render.resolution_percentage=100
sc.render.fps=24
sc.frame_start=1
sc.frame_end=259200
sc.render.image_settings.file_format='PNG'
sc.render.filepath='//渲染预览/镜头_'
sc.sync_mode='FRAME_DROP'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.35
def group(name,parent=None):
    c=D.collections.new(name)
    (parent if parent else sc.collection).children.link(c)
    return c
def obj(n,d,c,parent=None,pos=(0,0,0)):
    o=D.objects.new(n,d);c.objects.link(o)
    if parent:o.parent=parent
    o.location=pos
    if d is None:o.empty_display_type='PLAIN_AXES';o.empty_display_size=.7
    return o
control=group('00   控制台  /  选中总控 → 修改器')
frame=group('01   场馆  /  Stadium')
tier=group('01.1   看台 · 疏散口 · 挑篷',frame)
city=group('01.2   城市天际线',frame)
floor=group('02   台体  /  93 m × 53 m')
lift=group('03   中央升降与可选场边动物雕塑')
rig=group('04   兽笼  /  顶架 · 桁架塔 · 线阵')
panels=group('05   环幕  /  机械翻板')
banners=group('06   四角转播塔  /  IMAG')
fx=group('07   灯光  /  三圈阵列与光束')
lamps=group('07.1   840 组五头灯',fx)
aerial=group('07.2   光束 · 薄雾 · 飘尘',fx)
wash=group('07.3   面光 · 染色 · 追光',fx)
crowd=group('08   空座看台  /  分区与荧光点阵')
cams=group('09   机位  /  Cameras')
Z=V((0,0,1))
X=V((1,0,0))
Y=V((0,1,0))
def key(o,k,f,val,index=-1):
    if index==-1:setattr(o,k,val)
    else:getattr(o,k)[index]=val
    o.keyframe_insert(data_path=k,frame=f,index=index)
def setconstant(block):
    a=block.animation_data.action
    for layer in a.layers:
        for st in layer.strips:
            for ch in st.channelbags:
                for fc in ch.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
def mat(n,cl,met=0,rough=.48,glow=0):
    m=D.materials.new(n)
    m.diffuse_color=(*cl,1)
    m.use_nodes=True
    tree=m.node_tree;tree.nodes.clear()
    output=tree.nodes.new('ShaderNodeOutputMaterial');output.location=(430,10)
    if glow:
        p=tree.nodes.new('ShaderNodeEmission')
        p.inputs[0].default_value=(*cl,1)
        p.inputs[1].default_value=glow
        try:m.cycles.emission_sampling='NONE'
        except:pass
    else:
        p=tree.nodes.new('ShaderNodeBsdfPrincipled')
        p.inputs[0].default_value=(*cl,1)
        p.inputs['Metallic'].default_value=met;p.inputs['Roughness'].default_value=rough
    p.location=(55,10);p.name='Surface';tree.links.new(p.outputs[0],output.inputs['Surface'])
    return m
def addnode(tree,typ,x,y):
    n=tree.nodes.new(typ);n.location=(x,y);return n
dark=mat('石墨 · 消光涂层',(.014,.021,.034),.37,.38)
rub=mat('扬声器 · 绒黑',(.006,.008,.012),.07,.86)
plate=mat('蓝钢 · 机柜',(.049,.066,.095),.68,.37)
metal=mat('桁架 · 阳极铝',(.22,.255,.32),.78,.28)
wall=mat('看台 · 混凝土',(.14,.166,.212),.14,.65)
route=mat('过道 · 浅水泥',(.29,.305,.36),.12,.72)
bronze=mat('狮鬃 · 古铜',(.33,.108,.025),.81,.31)
gold=mat('狮面 · 拉丝金',(.8,.42,.115),.83,.265)
ivory=mat('雕饰 · 香槟金',(.82,.62,.34),.75,.21)
night=mat('城景 · 玻璃',(.016,.028,.054),.53,.24)
roofmat=mat('篷布 · 珍珠白',(.33,.37,.46),.23,.41)
deck=mat('演出地屏 · 玻璃',(.026,.034,.046),.5,.22)
cool=mat('廊灯 · 冷光',(.48,.67,1),glow=.635)
warm=mat('廊灯 · 暖光',(1,.61,.29),glow=.73)
safety=mat('疏散口',(.15,1,.53),glow=.74)
red=mat('航标',(1,.035,.008),glow=5)
bead=mat('吊灯 · 水晶',(1,.71,.39),glow=4.8)
silver=mat('铂色灯芯',(.86,.94,1),glow=9)
class Geo:
    def __init__(self):
        self.v=[];self.f=[];self.mats={};self.idx=[]
    def face(self,indices,m):
        self.f.append(indices);self.idx.append(self.mats.setdefault(m,len(self.mats)))
    def poly(self,pts,m):
        k=len(self.v);self.v.extend(pts);self.face(tuple(range(k,len(self.v))),m)
    def quad(self,a,b,c,d,m):self.poly((a,b,c,d),m)
    def box(self,loc,size,m,theta=0):
        x,y,z=loc;a,b,c=[t*.5 for t in size];co,si=cos(theta),sin(theta)
        k=len(self.v)
        self.v.extend((x+i*co-j*si,y+i*si+j*co,z+l) for l in (-c,c) for i,j in ((-a,-b),(a,-b),(a,b),(-a,b)))
        for inds in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            self.face(tuple(k+i for i in inds),m)
    def tube(self,p,q,r,m,N=6,r2=None,cap=True):
        p,q=V(p),V(q);d=q-p
        if d.length<.00001:return
        d.normalize();ax=d.cross(Z if abs(d.z)<.95 else Y).normalized();ay=d.cross(ax)
        v=[ax*cos(i*tau/N)+ay*sin(i*tau/N) for i in range(N)]
        k=len(self.v)
        self.v.extend(tuple(p+a*r) for a in v);self.v.extend(tuple(q+a*(r if r2 is None else r2)) for a in v)
        for i in range(N):
            j=(i+1)%N;self.face((k+i,k+j,k+N+j,k+N+i),m)
        if cap:
            self.face(tuple(range(k+N-1,k-1,-1)),m);self.face(tuple(range(k+N,k+N*2)),m)
    def ring(self,p,r,m,N=64):
        for a,b in zip(p,p[1:]+p[:1]):self.tube(a,b,r,m,N,cap=False)
    def circle(self,x,y,z,R,r,m,n=72):
        self.ring([(x+R*cos(t*tau/n),y+R*sin(t*tau/n),z) for t in range(n)],r,m,6)
    def orb(self,p,scales,m,n=10,h=6):
        x,y,z=p;a,b,c=scales;k=len(self.v)
        for j in range(h+1):
            t=(j/h-.5)*pi
            for i in range(n):
                u=(i+(j%2)*.5)*tau/n
                self.v.append((x+a*cos(t)*cos(u),y+b*cos(t)*sin(u),z+c*sin(t)))
        for j in range(h):
            for i in range(n):
                l=k+j*n+i;rr=k+j*n+(i+1)%n
                self.face((l,rr,rr+n,l+n),m)
    def finish(self,name,c,parent=None,pos=(0,0,0)):
        me=D.meshes.new(name);me.from_pydata(self.v,[],self.f)
        for m in self.mats:me.materials.append(m)
        if self.idx:me.polygons.foreach_set('material_index',self.idx)
        me.update()
        return obj(name,me,c,parent,pos)
def rect(a,b,r,n=10):
    return [(xx+r*cos(k*pi/2+i*pi/2/n),yy+r*sin(k*pi/2+i*pi/2/n)) for k,(xx,yy) in enumerate([(a-r,b-r),(-a+r,b-r),(-a+r,-b+r),(a-r,-b+r)]) for i in range(n+1)]
def path(a,b,r,count):
    pts=rect(a,b,r,36);seg=[]
    for u,v in zip(pts,pts[1:]+pts[:1]):
        v=V((*v,0));u=V((*u,0));seg.append((u,(v-u).normalized(),(v-u).length))
    length=sum(s[-1] for s in seg);j=0;base=0
    for i in range(count):
        d=(i+.5)*length/count
        while d>base+seg[j][2]:base+=seg[j][2];j+=1
        p,t,l=seg[j]
        yield p+t*(d-base),t,t.cross(Z)
def slab(g,a,b,r,z1,z2,m):
    curve=rect(a,b,r,16)
    for h,pts in ((z1,curve[::-1]),(z2,curve)):g.poly([(*p,h) for p in pts],m)
    for u,v in zip(curve,curve[1:]+curve[:1]):g.quad((*u,z1),(*v,z1),(*v,z2),(*u,z2),m)
def trim(g,a,b,r,z,w,m):g.ring([(*p,z) for p in rect(a,b,r,16)],w,m,6)
def truss(g,a,b,w,d,step=2.1,rad=.064):
    a,b=V(a),V(b);u=b-a;n=max(round(u.length/step),1);h=u/n
    ax=(u.cross(Z) if abs(u.z)<.99*u.length else X).normalized()
    ay=u.normalized().cross(ax)
    corners=[ax*i*w*.5+ay*j*d*.5 for i,j in [(1,1),(-1,1),(-1,-1),(1,-1)]]
    for x,y in zip(corners,corners[1:]+corners[:1]):
        g.tube(a+x,b+x,rad,metal)
        for j in range(n):
            p=a+h*j
            g.tube(p+x,p+y,rad*.61,plate,5,cap=False)
            g.tube(p+(x if j%2 else y),p+h+(y if j%2 else x),rad*.59,metal,5,cap=False)
        g.tube(b+x,b+y,rad*.64,metal,5)
def face_uv(o,uv):
    layer=o.data.uv_layers.new(name='Canvas')
    layer.data.foreach_set('uv',[x for pair in uv for x in pair])
