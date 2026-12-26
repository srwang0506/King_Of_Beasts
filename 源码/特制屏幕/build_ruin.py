# -*- coding:utf-8 -*-
"""Blender 5.0.1 / standalone procedural LED plate. No imported images or geometry.
Run blender -b --factory-startup -P build_ruin.py -- final.
"""
import bpy,random,sys,time
from pathlib import Path
from mathutils import Vector as V, Euler, Matrix as M
from math import sin,cos,tau,pi,sqrt,exp,radians,atan2
from random import uniform as U,random as rnd,choice as pick
import numpy as np
root=Path(__file__).resolve().parent
test='test' in sys.argv
random.seed(22749)
begin=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
D=bpy.data;sc=bpy.context.scene
sc.name='废墟 | 失落的轨道'
sc.render.engine='CYCLES'
sc.cycles.samples=3 if test else 6
sc.cycles.max_bounces=2
sc.cycles.diffuse_bounces=0
sc.cycles.glossy_bounces=1
sc.cycles.use_denoising=True
sc.cycles.sample_clamp_direct=18;sc.cycles.sample_clamp_indirect=3
sc.render.resolution_x=2048;sc.render.resolution_y=452;sc.render.resolution_percentage=56 if test else 100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=99
sc.render.filepath=str(root/('预览.jpg' if test else '废墟.jpg'))
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.1
bpy.context.preferences.filepaths.save_version=0
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
def obj(name,data,p=O):
    o=D.objects.new(name,data);sc.collection.objects.link(o);o.location=p;return o
def aim(o,t):o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
camera=obj('长边银幕 | 2048 × 452',D.cameras.new('极宽幅'),(0,-280,30))
camera.data.lens=33.6;camera.data.clip_end=1600;camera.data.clip_start=.01;aim(camera,(0,0,30));sc.camera=camera
world=D.worlds.new('灰蓝天光');sc.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.14,.198,.282,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.49
def light(name,p,t,c,e,w,kind='AREA',height=None):
    d=D.lights.new(name,kind);d.energy=e;d.color=c
    o=obj(name,d,p);aim(o,t)
    if kind=='SUN':d.angle=radians(w)
    else:d.shape='RECTANGLE';d.size=w;d.size_y=height or w*.4
light('云后偏光',(22,140,61),(0,0,13),(.818,.91,1),4.2,8,'SUN')
light('西侧白缝',(-79,23,67),(0,0,22),(.8,.921,1),80200,80)
light('残阳穿尘',(12,44,32),(3,1,13),(1,.835,.671),129000,33)
light('冷色边光',(92,-64,66),(0,0,21),(.51,.732,1),35400,69)
def material(n,c,metal=0,rough=.65,noise=0,glow=0,amb=0):
    m=D.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1)
    nt=m.node_tree;L=nt.links.new;bs=nt.nodes.get('Principled BSDF')
    bs.inputs[0].default_value=(*c,1.);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    if glow or amb:
        bs.inputs['Emission Color'].default_value=(*c,1) if glow else (.43,.57,.74,1)
        bs.inputs['Emission Strength'].default_value=glow or amb
        m.cycles.emission_sampling='NONE'
    if noise:
        co=nt.nodes.new('ShaderNodeTexCoord');co.location=(-1170,30)
        tex=nt.nodes.new('ShaderNodeTexNoise');tex.location=(-921,108)
        tex.inputs['Scale'].default_value=noise;tex.inputs['Detail'].default_value=5.;tex.inputs['Roughness'].default_value=.71
        L(co.outputs['Object'],tex.inputs['Vector'])
        ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.location=(-573,190)
        for n0,t,v in [(0,.31,.32),(1,.68,1.36)]:
            e=ramp.color_ramp.elements[n0];e.color=(*[min(1,v*s) for s in c],1);e.position=t
        L(tex.outputs['Fac'],ramp.inputs[0]);L(ramp.outputs[0],bs.inputs[0])
        b=nt.nodes.new('ShaderNodeBump');b.location=(-438,-160)
        b.inputs['Strength'].default_value=.52;b.inputs['Distance'].default_value=.037 if metal>.4 else .24
        L(tex.outputs['Fac'],b.inputs['Height']);L(b.outputs[0],bs.inputs['Normal'])
    return m
black=material('碳化合金',(.026,.033,.044),.74,.44,.61)
steel=material('冷铸钢',(.19,.224,.265),.84,.322,.68)
gun=material('炮铜',(.083,.107,.138),.7,.45,.71)
bright=material('银铝断面',(.48,.543,.62),.88,.23,.83)
tarnish=material('氧化层',(.19,.096,.051),.68,.56,1.8)
soot=material('炭土',(.061,.063,.069),.12,.88,.64)
stone=material('灰岩',(.193,.205,.22),.03,.89,1.16)
cement=material('烟灰混凝土',(.116,.117,.12),.04,.83,.91)
pale=material('风化石灰',(.287,.269,.247),.13,.84,1.44)
coal=material('焦岩',(.033,.036,.04),.05,.89,.87)
ion=material('电离冷光',(.39,.774,1.),glow=3.23)
hot=material('远火星',(1.,.42,.106),glow=4.98)
haze=[material('地平线层 %02d'%i,(.075,.103,.137),.07,.94,.32,amb=v) for i,v in enumerate([.053,.099,.174,.276,.382,.496])]
class Mesh:
    def __init__(self):self.v=[];self.f=[];self.mats={};self.mi=[]
    def face(self,f,m):self.f.append(f);self.mi.append(self.mats.setdefault(m,len(self.mats)))
    def poly(self,v,m):
        j=len(self.v);self.v.extend(tuple(p) for p in v);self.face(tuple(range(j,len(self.v))),m)
    def box(self,p,d,m,rot=None):
        a,b,c=(k*.5 for k in d);i=len(self.v)
        if rot is None:rot=M.Identity(3)
        elif type(rot)==tuple:rot=Euler(rot).to_matrix()
        u=rot@X*a;v=rot@Y*b;w=rot@Z*c;p=V(p)
        self.v.extend(tuple(p+x*u+y*v+z*w) for z in [-1,1] for x,y in [(1,1),(-1,1),(-1,-1),(1,-1)])
        for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:self.face(tuple(i+r for r in f),m)
    def rod(self,a,b,r,m,r2=None,N=6):
        a=V(a);b=V(b);v=(b-a).normalized()
        u=(Z if abs(v.z)<.9 else X).cross(v).normalized();w=v.cross(u)
        s=len(self.v)
        for p,d in [(a,r),(b,r2 or r)]:
            self.v.extend(tuple(p+d*(u*cos(t*tau/N)+w*sin(t*tau/N))) for t in range(N))
        for j in range(N):self.face((s+j,s+(j+1)%N,s+(j+1)%N+N,s+j+N),m)
        self.face(tuple(range(s+N-1,s-1,-1)),m);self.face(tuple(range(s+N,s+N*2)),m)
    def girder(self,a,b,d,m,t=0):
        a=V(a);b=V(b);p=(a+b)*.5;rot=(b-a).to_track_quat('Z','Y').to_matrix()@M.Rotation(t,3,'Z')
        self.box(p,(d*.93,d*.095,(a-b).length),m,rot)
        for k in [-1,1]:self.box(p+rot@X*(k*d*.48),(d*.083,d*.57,(a-b).length),m,rot)
    def cable(self,a,b,drop,t,m):
        a=V(a);b=V(b);pts=[a.lerp(b,k/16)-Z*(sin(pi*k/16)*drop) for k in range(17)]
        for p,q in zip(pts,pts[1:]):self.rod(p,q,t,m,N=4)
    def finish(self,n):
        me=D.meshes.new(n);me.from_pydata(self.v,[],self.f)
        for m in self.mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.mi)
        return obj(n,me)
# Shader sky: three octaves of wind shear, with lit edges on an ash shelf.
def sky():
    m=D.materials.new('积雨云 | 逆光缺口');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    def node(typ,x,y):
        n=nt.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
    def value(n,i,x):
        if isinstance(x,(float,int)):n.inputs[i].default_value=x
        else:nt.links.new(x,n.inputs[i])
    xx=-1100;yy=650
    def mathop(op,a,b):
        nonlocal xx,yy
        n=node('Math',xx,yy);xx+=131;yy-=43;n.operation=op
        value(n,0,a);value(n,1,b);return n.outputs[0]
    def attr(name,y):
        n=node('Attribute',-1770,y);n.attribute_name=name;return n
    def noise(name,scale,detail,rough,warp,y):
        n=node('TexNoise',-1440,y)
        n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=rough;n.inputs['Distortion'].default_value=warp
        value(n,0,attr(name,y).outputs['Vector']);return n.outputs['Fac']
    g=Mesh();uv=[];uv2=[];uv3=[];grad=[];glow=[];blue=[];sf=[]
    cols=179;rows=51
    for j in range(rows+1):
        for i in range(cols+1):
            u=(i/cols-.5)*4.76;v=j/rows*1.07-.035
            g.v.append((u*66.211*2.5,420,(v-.5)*66.211*2.5+30))
            uv.append((u*1.56,v*2.47+sin(u*3.6)*.077,8.36))
            uv2.append((u*1.28,v*5.8+sin(u*2.1)*.23,1.67))
            uv3.append((u*1.82,v*3.26,7.26))
            grad.append(.184*(.58-v)+.086*exp(-((u-.1)**2*.63+(v-.33)**2*11)))
            glow.append(.31+1.02*(1.-v)+2.14*exp(-((u-.03)**2*.94+(v-.392)**2*7)))
            blue.append(3.85*exp(-((u-.096)**2*11+(v-.39)**2*51))+.31*exp(-((u+.27)**2*2.1+(v-.47)**2*13)))
            sf.append(10.8*exp(-((u-.111)**2*118+(v-.416)**2*311)))
            if i and j:
                a=j*(cols+1)+i;g.face((a-cols-2,a-cols-1,a,a-1),m)
    o=g.finish('天幕 | 原生程序云层');o.visible_shadow=False
    for name,d in [('低云',uv),('风切',uv2),('高云',uv3)]:
        o.data.attributes.new(name,'FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(d,dtype='f').ravel())
    for name,d in [('厚度',grad),('亮度',glow),('漫射',blue),('透光',sf)]:
        o.data.attributes.new(name,'FLOAT','POINT').data.foreach_set('value',np.asarray(d,dtype='f'))
    low=noise('低云',1.38,8.,.65,.49,720);mid=noise('风切',2.07,7.,.6,.4,270);h=noise('高云',5.43,6.,.612,.23,-240)
    y=mathop('ADD',mathop('ADD',mathop('MULTIPLY',low,.64),mathop('MULTIPLY',mid,.248)),mathop('MULTIPLY',h,.112))
    y=mathop('ADD',y,attr('厚度',-812).outputs['Fac'])
    n=node('ValToRGB',-210,526);value(n,0,y);c=n.color_ramp
    c.elements[0].position=.197;c.elements[0].color=(.004,.008,.017,1)
    c.elements[1].position=.738;c.elements[1].color=(.778,.853,.943,1)
    for a,col in [(.304,(.015,.025,.047)),(.39,(.045,.061,.1)),(.465,(.107,.14,.194)),(.523,(.21,.27,.34)),(.561,(.435,.541,.673)),(.618,(.273,.342,.469)),(.692,(.643,.764,.867))]:
        e=c.elements.new(a);e.color=(*col,1)
    s=node('VectorMath',100,395);s.operation='SCALE';value(s,0,n.outputs[0]);value(s,'Scale',attr('亮度',-1150).outputs['Fac'])
    a=mathop('ADD',attr('漫射',-1490).outputs['Fac'],attr('透光',-1820).outputs['Fac'])
    d=node('VectorMath',320,85);d.operation='SCALE';d.inputs[0].default_value=(1,.922,.761);value(d,'Scale',a)
    add=node('VectorMath',570,327);add.operation='ADD';value(add,0,s.outputs[0]);value(add,1,d.outputs[0])
    emit=node('Emission',816,296);value(emit,0,add.outputs[0])
    out=node('OutputMaterial',1060,290);value(out,0,emit.outputs[0]);m.cycles.emission_sampling='NONE'
sky()

def orbital(mesh,p,r,slope,ecc,width,deep,N,alt=False,breaks=.02,phase=0.):
    p=V(p);tilt=radians(slope);u=X*cos(tilt)+Z*sin(tilt)
    v=(Z*cos(tilt)-X*sin(tilt))*ecc-Y*sqrt(1-ecc*ecc);n=u.cross(v)
    def vec(t):return u*cos(t)+v*sin(t)
    def patch(a,b,R,w,d,z,mats,nn=3):
        profile=[(-.5,-.34),(-.409,-.5),(.425,-.5),(.5,-.32),(.5,.336),(.426,.5),(-.39,.5),(-.5,.316)]
        count=len(profile);start=len(mesh.v)
        for k in range(nn+1):
            q=vec(a+(b-a)*k/nn)
            prev=len(mesh.v)-count
            mesh.v.extend(tuple(p+q*(R+w*t)+n*(z+d*h)) for t,h in profile)
            if k:
                for i in range(count):
                    nxt=(i+1)%count
                    mesh.face((prev+i,prev+i+count,prev+nxt+count,prev+nxt),mats[i] if type(mats)==list else mats)
        m=mats[0] if type(mats)==list else mats
        mesh.face(tuple(range(start,start+count)),m)
        mesh.face(tuple(range(prev+2*count-1,prev+count-1,-1)),m)
    if alt:
        base=[steel,gun,gun,black,gun,steel,gun,black]
    else:base=[bright,black,bright,gun,bright,steel,bright,gun]
    if breaks<.12:
        patch(0,tau,r,width*.61,deep*.78,0,black,N*2)
        patch(0,tau,r-width*.64,width*.096,deep*.34,-deep*.28,steel,N*2)
    for j in range(N):
        a=tau*j/N+phase;b=a+tau/N
        if rnd()<breaks:continue
        m=pick((steel,black,black,gun,gun,steel,tarnish if rnd()<.22 else gun))
        cmd=base.copy();cmd[3]=m;cmd[1]=m
        patch(a+.001,b-.001,r,width,deep,0,cmd,3)
        if rnd()<.88:patch(a+.003,b-.003,r+width*.29,width*.13,deep*.082,deep*.493,bright if rnd()<.44 else gun,2)
        if rnd()<.52:patch(a+.002,b-.001,r+width*.51,width*.093,deep*.25,deep*.18,black,2)
        if j%3==1:
            t=(a+b)*.5;radial=vec(t);tangent=n.cross(radial);axes=M((radial,tangent,n)).transposed()
            mesh.box(p+radial*(r-.05*width), (width*1.31,r*(b-a)*.19,deep*1.25),steel if j%4 else black,axes)
            for sign in [-1,1]:
                mesh.box(p+radial*(r+.318*sign*width)+n*deep*.674,(width*.074,.35*width,.095*deep),bright,axes)
        if not alt and j%5==0:
            patch(a+.003,b-.008,r-width*.519,width*.056,deep*.132,-deep*.196,ion,2)
        if not alt and rnd()<.49:
            patch(a+.004,b-.006,r+width*.07,width*.094,deep*.069,deep*.547,ion if j%4 else bright,2)
g=Mesh()
orbital(g,(-3,15,39.1),44.7,16,.286,2.66,1.9,96)
orbital(g,(-3,15,39.1),49.3,16,.286,.69,.86,99,True,.209,.052)
orbital(g,(-3,15,39.1),40.6,16,.286,.41,.299,102,True,.045,.042)
orbital(g,(-2,12,31.6),33.51,7,.218,1.76,1.29,76,False,.046,.052)
orbital(g,(-2,12,31.6),36.,7,.218,.346,.391,60,True,.19,.078)
orbital(g,(.5,16,25.82),20.38,-9,.19,1.09,.89,61,True,.083,0)
g.finish('悬浮轨道 | 六圈分段合金与冷光夹层')
# Distant fragments split up the edges without drawing the eye away from the centre.
g=Mesh()
orbital(g,(-112,104,32),23.7,-11,.115,1.21,.83,54,True,.148)
orbital(g,(153,167,40),34.5,-9,.144,1.02,1.16,68,True,.031)
for i,mi in enumerate(g.mi):
    g.mi[i]=g.mats.setdefault(haze[1 if i<11000 else 2],len(g.mats))
g.finish('空中断环 | 远景')
# Haze layers, crumbled retaining walls and structural skeletons.
def hill(x,y):
    def lump(a,b,dx,dy,h):return h*exp(-((x-a)/dx)**2-((y-b)/dy)**2)
    return (.24+lump(-3,1,35,24,14.46)+lump(10,9,21,21,4.63)+lump(-36,7,19,28,5.22)
           +lump(63,-4,28,23,6.07)+lump(-79,17,13,22,4.47)+lump(-137,3,23,25,9.88)
           +lump(138,6,39,23,9.68)+lump(103,-11,19,20,4.12)
           +.79*sin(.17*x+.21*y)+.49*cos(.32*x-.23*y)+.27*sin(.84*x+.46*y))
def bridge(g,p,q,width,m):
    p=V(p);q=V(q);d=(q-p).length;u=(q-p).normalized()
    v=Y.cross(u).normalized();a=u.cross(v)
    for i in [-1,1]:
        for k in [-1,1]:
            start=p+width*(v*i*.5+a*.35*k);end=q+width*(v*i*.5+a*.35*k)
            g.rod(start,end,width*.046,m,N=5)
        cnt=max(1,int(d/width*.8))
        for j in range(cnt):
            s=1 if j%2==0 else -1
            c=p+u*j*d/cnt+a*width*.35*i
            g.rod(c+v*width*.5*s,c+u*d/cnt-v*width*.5*s,.033*width,m,N=5)
            g.rod(c-v*width*.5,c+v*width*.5,.027*width,m,N=4)
            if j%3==0:g.rod(c+v*width*.5,c+v*width*.5-a*width*.7*i,.038*width,m,N=5)
for layer,y0 in [(4,199),(3,138),(2,79),(1,43)]:
    g=Mesh()
    span=175*(1+y0/280)
    for j in range(128):
        x=U(-span,span);y=y0+U(-19,19)
        roof=U(1.61,8.)+layer*U(.36,1.91)+3.6*sin(x*.041+layer*1.69)+2.73*cos(x*.106+layer)
        if abs(x)>70:roof+=6.*(1.+sin(x*.054+layer*4.6))
        m=haze[layer]
        if abs(x)<47:roof*=.58
        w=U(2.,11)
        rot=(U(-.084,.084),U(-.073,.073),U(-.36,.36))
        g.box((x,y,(roof-10)*.5),(w,U(5,13),roof+10),m,rot)
        if rnd()<.37 and roof>3:
            x1=V((x,y,roof-1.3));x2=x1+V((U(-4,4),U(-2,2),U(3.,10.3)))
            g.girder(x1,x2,U(.44,1.02),m)
            if rnd()<.42:g.rod(x2-Z*1.46,x2+V((U(-6,6),0,3.)),.215,m,N=4)
    g.finish('逆光工业剪影 | %d'%layer)
# Low horizontal banks of ash separate the skyline from the foreground.
def ash(name,y,strength,ceiling):
    m=D.materials.new(name);m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear()
    def make(t,x,y0):
        a=nt.nodes.new('ShaderNode'+t);a.location=(x,y0);return a
    l=nt.links.new
    co=make('TexCoord',-1310,155)
    stretch=make('VectorMath',-1100,144);stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(.031,.05,.143)
    l(co.outputs['Object'],stretch.inputs[0])
    noise=make('TexNoise',-870,187);noise.inputs['Scale'].default_value=1.22
    noise.inputs['Detail'].default_value=6.2;noise.inputs['Roughness'].default_value=.64
    l(stretch.outputs[0],noise.inputs[0])
    mask=make('Attribute',-750,-230);mask.attribute_name='烟层'
    fac=make('Math',-480,117);fac.operation='MULTIPLY'
    l(noise.outputs['Fac'],fac.inputs[0]);l(mask.outputs['Fac'],fac.inputs[1])
    mix=make('MixShader',-70,23)
    trans=make('BsdfTransparent',-336,-110)
    lit=make('Emission',-329,-326);lit.inputs[0].default_value=(.36,.452,.576,1)
    l(fac.outputs[0],mix.inputs[0]);l(trans.outputs[0],mix.inputs[1]);l(lit.outputs[0],mix.inputs[2])
    out=make('OutputMaterial',207,20);l(mix.outputs[0],out.inputs[0])
    m.cycles.emission_sampling='NONE'
    g=Mesh();fall=[]
    for j in range(22):
        z=-9+j*(ceiling+9)/21
        for i in range(109):
            x=(i-54)*4
            fall.append(strength*exp(-((z-11-2.61*sin(x*.061))/(ceiling*.38))**2)*(.54+.61*exp(-(x/66)**2)))
            g.v.append((x,y,z))
            if j and i:
                q=len(g.v)-1;g.face((q-110,q-109,q,q-1),m)
    o=g.finish(name);o.visible_shadow=False
    o.data.attributes.new('烟层','FLOAT','POINT').data.foreach_set('value',np.array(fall,dtype='f'))
ash('远处扬尘 | 断墙雾带',33,.82,39)
ash('残骸间薄烟',-8,.135,22)
g=Mesh()
for y in range(-62,45,2):
    for x in range(-181,183,2):
        g.v.append((x+U(-.53,.53),y,hill(x,y)-.88+U(-.44,.16)))
        k=len(g.v)-1
        if y>-62 and x>-181:
            g.face((k-183,k-182,k),pick([coal,soot,cement]));g.face((k-183,k,k-1),pick([coal,soot]))
g.finish('冷灰山丘 | 断层')
# Shattered cantilever trusses and bowed guy wires.
g=Mesh()
for x,y,h,d,a in [(-147,12,23,3.17,13),(-116,-2,14,2.2,-24),(-92,5,8,1.43,-51),(-65,-1,7.44,1.91,37),(-49,2,14.7,2.31,64),(-23,0,10,1.54,-47),(9,1,7.36,1.72,31),(18,4,13.7,2.63,63),(42,11,10.,1.7,-28),(77,2,14.57,1.88,-65),(114,2,23.,2.98,-31),(142,-6,21.6,2.57,17)]:
    p=V((x,y,hill(x,y)-1.8))
    tip=p+V((h*sin(radians(a)),U(-5,5),h*cos(radians(a))))
    bridge(g,p,tip,d,gun)
    g.girder(tip-Z*1.78,tip+V((U(-2.1,2.1),U(-1.1,1.1),U(1.82,3.61))),d*.25,steel)
    for j in range(2):
        q=p+V((U(-20,20),U(-3,3),-1.57))
        g.cable(tip-Z*j*.9,q,U(2.61,7.1),U(.055,.105),black)
    for j in range(6):
        b=tip+V((U(-1.1,1.1),U(-1.1,1.1),-1.32))
        g.rod(b,b+V((U(-2,2),U(-1,1),U(1,4.3))),U(.056,.132),black,N=5)
for x,y,h,w,ang in [(-145,-8,22,14,.27),(-127,3,16,18,-.15),(-69,4,11,13,.34),(-9,1,7.64,12,.47),(46,7,11,15,-.53),(90,12,21,19,-.14),(124,-6,17,18,.33),(142,2,18,15,.09)]:
    p=V((x,y,hill(x,y)-2.65));r=M.Rotation(ang,3,'Y')@M.Rotation(U(-.43,.28),3,'Z')
    for j in range(5):
        base=p+r@V((w*(j/4-.5),U(-.23,.23),0));tip=base+r@Z*U(.49*h,h)
        g.girder(base,tip,U(.61,1.18),pick((black,gun,cement)),U(0,1.32))
        if j<4:
            for k in range(1,int((tip-base).length/3.82)+1):
                t=base+r@Z*k*3.77
                if rnd()<.78:g.girder(t,t+r@X*(w*.277)-Z*U(0,1.61),.54,pick((steel,gun)))
                if rnd()<.43:g.box(t-r@Z*1.77,(w*.225,.63,3.38),pick((soot,cement)),r)
        for k in range(3):g.rod(tip-Z*.4,tip+V((U(-1.24,1.24),U(-.51,.51),U(.18,2.42))),.073,gun,N=4)
g.finish('折断钢骨 | 裸露梁柱与缆线')
# Variable angular slabs with chipped edges and exposed steel on the mound.
g=Mesh()
for j in range(6400 if test else 12000):
    x=U(-151,151) if rnd()<.67 else U(-48,48);y=U(-35,19)
    z=hill(x,y);k=U(.51,1.)
    d=(.44+rnd()**3*4.38)*k
    if j>=6400:d*=.45
    p=V((x,y,z-.49*d+U(-.74,.71)))
    m=pick([cement,cement,soot,coal,stone,cement,stone,pale,soot,cement,coal])
    if rnd()<.23:
        g.box(p,(d*U(.53,2.87),d*U(.37,1.25),d*U(.14,.58)),m,(U(-1.28,1.28),U(-.51,.5),U(-pi,pi)))
    else:
        n=5;start=len(g.v);rot=U(-pi,pi)
        for k in range(n):
            a=k*tau/n+rot
            g.v.append((x+d*cos(a)*U(.52,1),y+d*sin(a)*U(.41,1.),p.z+d*U(-.51,.16)))
        for k in range(n):
            a=k*tau/n+rot
            g.v.append((x+d*cos(a)*U(.21,.85),y+d*sin(a)*U(.21,.85),p.z+d*U(.27,.87)))
        g.v.append((x+d*U(-.22,.22),y+d*U(-.28,.28),p.z+d*U(.5,.99)))
        for k in range(n):
            a=start+k;b=start+(k+1)%n
            g.face((a,b,b+n,a+n),m);g.face((a+n,b+n,start+10),m)
for j in range(705):
    x=U(-153,153) if rnd()<.64 else U(-48,48);y=U(-29,19);z=hill(x,y)
    p=V((x,y,z-.84));d=U(1.6,8.9);v=V((U(-1.4,1.4),U(-1,1),U(.041,.58)))*d
    m=pick([black,gun,gun,steel,tarnish])
    if rnd()<.47:g.girder(p,p+v,U(.125,.69),m,U(-1.7,1.7))
    else:g.rod(p,p+v,U(.091,.351),m,N=7)
g.finish('废墟坡面 | 断岩与扭曲管线')
# Windblown, non-figurative debris silhouetted against the opening.
g=Mesh()
for j in range(505):
    x=U(-78,78) if j<275 else U(-35,41);y=U(-20,57)
    z=hill(x,y)+2.+rnd()**2*U(14,37)
    sz=U(.021,.28) if j%7 else U(.31,.72)
    if z>31:sz*=.52
    g.box((x,y,z),(sz*1.63,sz*.51,sz*.68),pick([black,gun,steel,cement,soot]),(U(-pi,pi),U(-pi,pi),U(-pi,pi)))
for j in range(176):
    x=U(-135,135);y=U(-32,2);p=V((x,y,hill(x,y)+U(.1,1.96)))
    d=U(.039,.15)
    g.poly([p-X*d,p+X*d,p+Z*d*1.28],pick([hot,hot,bright]))
g.finish('风中碎片 | 零星余火')
sc.render.use_compositing=True
tree=D.node_groups.new('逆光 | 微量辉光','CompositorNodeTree')
sc.compositing_node_group=tree
tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
src=tree.nodes.new('CompositorNodeRLayers');src.location=(-300,0)
gl=tree.nodes.new('CompositorNodeGlare');gl.location=(0,0)
gl.inputs['Type'].default_value='Fog Glow';gl.inputs['Quality'].default_value='High'
gl.inputs['Threshold'].default_value=1.67;gl.inputs['Strength'].default_value=.18;gl.inputs['Size'].default_value=.51
out=tree.nodes.new('NodeGroupOutput');out.location=(340,0)
tree.links.new(src.outputs['Image'],gl.inputs['Image']);tree.links.new(gl.outputs['Image'],out.inputs[0])
print('GEOMETRY',len(sc.objects),'objects',sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'),'faces',round(time.time()-begin,1),flush=True)
if not test:bpy.ops.wm.save_as_mainfile(filepath=str(root/'废墟.blend'),compress=True)
bpy.ops.render.render(write_still=True)
