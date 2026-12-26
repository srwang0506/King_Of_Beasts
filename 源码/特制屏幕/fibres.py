"""Self-contained optical fibre backdrop, 2048 x 452. Blender 5.0 background only."""
from pathlib import Path
from math import pi, tau, sin, cos, sqrt
from mathutils import Vector as V
import numpy as np
import bpy, random
if not bpy.app.background:raise RuntimeError('Use a separate background Blender process.')
bpy.ops.wm.read_factory_settings(use_empty=True)
D=bpy.data;scene=bpy.context.scene
rng=random.Random(20260614);U=rng.uniform;R=rng.random;choice=rng.choice

def obj(n,data,p=(0,0,0)):
    o=D.objects.new(n,data);scene.collection.objects.link(o);o.location=p;return o

def alloy(name,c,m=.64,r=.28,emit=.053):
    mat=D.materials.new(name);mat.use_nodes=True
    p=mat.node_tree.nodes['Principled BSDF']
    for s,v in {'Base Color':(*c,1),'Metallic':m,'Roughness':r,'Emission Color':(*c,1),'Emission Strength':emit,'Coat Weight':.19,'Coat Roughness':.19}.items():p.inputs[s].default_value=v
    return mat
black=alloy('碳纤',(.008,.01,.021),.754,.344,.43)
steel=alloy('蓝钢',(.068,.094,.149),.85,.28,.28)
cool=alloy('银灰',(.246,.301,.405),.78,.244,.177)
white=alloy('银白',(.78,.799,.854),.775,.227,.212)
ivory=alloy('珠光',(.926,.951,1),.46,.25,.584)
light=alloy('闪银',(.831,.921,1),.42,.212,3.22)
ox=alloy('赤铜',(.184,.002,.008),.587,.33,.297)
red=alloy('胭脂',(.641,.0035,.014),.47,.286,.471)
hot=alloy('红玉',(.952,.003,.011),.318,.226,1.19)
core=alloy('赤芯',(1,.008,.023),.042,.207,4.13)
rose=alloy('玫瑰',(1,.213,.156),.56,.31,.691)
mats=[black,steel,cool,white,ivory,light,ox,red,hot,core,rose]
def new(name,bevel):
    c=D.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=bevel;c.bevel_resolution=0
    for m in mats:c.materials.append(m)
    o=obj(name,c)
    return c
def wire(c,pts,material,rad):
    spline=c.splines.new('POLY')
    spline.points.add(len(pts)-1)
    arr=np.ones((len(pts),4),dtype='f');arr[:,:3]=pts
    spline.points.foreach_set('co',arr.ravel());spline.material_index=mats.index(material)
    spline.points.foreach_set('radius',np.full(len(pts),rad,dtype='f'))

cam=obj('视窗',D.cameras.new('全景'),(0,-25,0))
cam.rotation_euler.x=pi/2;cam.data.lens=44;scene.camera=cam
def area(pos,target,power,w,h,color):
    lamp=D.lights.new('柔光','AREA');lamp.shape='RECTANGLE';lamp.size=w;lamp.size_y=h;lamp.color=color;lamp.energy=power
    o=obj('灯',lamp,pos);o.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
for i,s in enumerate((-1,1)):
    area((s*6,-3.5,5.6),(s*5,.1,0),491,5.96,.855,(.854,.917,1))
    area((s*8.4,2.6,-4.31),(s*7.5,0,.04),426,1.11,6.8,(.667,.783,1))
    area((s*7.2,-5.5,-4.3),(s*6,0,0),177,.576,3.1,(1,.163,.157))
area((.24,2.3,3.6),(0,0,0),580,7.31,.925,(.763,.869,1))
area((.72,-4.76,.138),(0,0,0),273,.371,3.8,(1,.91,.867))
area((-3.4,-3.99,-3.52),(-3,0,0),215,4.1,.38,(.904,.927,1))
world=D.worlds.new('冷光暗房');world.use_nodes=True;scene.world=world
world.node_tree.nodes['Background'].inputs[0].default_value=(.124,.146,.202,1)
# Slate backlight with diagonal wisps and a cool central hotspot.
mesh=D.meshes.new('底幕')
mesh.from_pydata([(-17,10,-5),(17,10,-5),(17,10,5),(-17,10,5)],[],[(0,1,2,3)])
back=alloy('深空',(.04,.06,.11),0,1,0);nt=back.node_tree;ln=nt.links.new
em=nt.nodes.new('ShaderNodeEmission');tc=nt.nodes.new('ShaderNodeTexCoord')
noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2.6;noise.inputs['Detail'].default_value=4.3
ln(tc.outputs['Object'],noise.inputs[0])
dist=nt.nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(.464,.5,.682)
ln(tc.outputs['Generated'],dist.inputs[0])
def op(k,a,b):
    q=nt.nodes.new('ShaderNodeMath');q.operation=k
    for i,f in enumerate([a,b]):
        if type(f)==float:q.inputs[i].default_value=f
        else:ln(f,q.inputs[i])
    return q.outputs[0]
z=op('ADD',op('MULTIPLY',dist.outputs[1],1.659),op('MULTIPLY',noise.outputs[0],.29))
ramp=nt.nodes.new('ShaderNodeValToRGB');rr=ramp.color_ramp
rr.elements[0].color=(.644,.678,.76,1);rr.elements[1].color=(.005,.006,.011,1)
rr.elements.new(.332).color=(.291,.333,.429,1);rr.elements.new(.666).color=(.027,.04,.076,1)
ln(z,ramp.inputs[0]);ln(ramp.outputs[0],em.inputs[0]);ln(em.outputs[0],nt.nodes['Material Output'].inputs[0])
mesh.materials.append(back);obj('底幕',mesh)

# Tall, slightly bowed peripheral strands span both halves of the LED wall.
loom=new('背层 / 经线',.0065)
for i in range(17):
    x0=U(-12.2,12.2);y0=U(2.4,8);skew=U(-1.84,1.84)
    bend=U(-2.2,2.2)
    z=np.linspace(-4,4,76)
    for j in range(rng.randint(24,66)):
        k=rng.gauss(0,.146);t=U(-.055,.055)
        x=x0+k+z*(skew+t)+bend*(1-(z*.26)**2)+.23*np.sin(.969*z+i+k*.18)
        y=y0+.275*np.cos(z*.627+j*.17)
        wire(loom,np.column_stack([x,y,z]),choice([black,black,black,steel,steel,cool,white,ox]),U(.29,1.73))
# Sweeping knots behind the optical pair, with slack curves and isolated red threads.
x=np.linspace(-15.2,15.2,237)
for i in range(5):
    c=new('远丝束 %02d'%i,.0068)
    phase=i*.892;freq=U(.39,.653)
    for j in range(96):
        k=rng.gauss(0,.155);t=rng.gauss(0,.108)
        y=U(2.01,3.3)+.46*np.cos(x*.59+k*1.1)
        z=U(-.108,.108)+(2.19+k)*np.sin(x*freq+phase+t)+.33*np.sin(x*1.32+t+phase)
        wire(c,np.column_stack([x,y,z]),choice([black,black,steel,steel,cool,white,ox]),U(.28,1.41))

# Principal helices. Each independent cable contains several sub-bundles, with
# different winding pitches so the filaments migrate between lit and shadowed faces.
def major(side):
    c=new('赤色主束' if not side else '银色主束',.0094)
    tone=[black,ox,ox,ox,red,red,red,hot,hot,core,rose] if not side else [black,steel,steel,cool,cool,white,white,ivory,light]
    x=np.linspace(-12.4,12.4,249)
    n=.734*x+.221*np.sin(.812*x+.241)+.51+side*pi
    k=.092*x+.199*np.cos(.851*x)
    for branch in range(12):
        a=tau*branch/12+.254
        off=U(.101,.438)
        palette=choice(tone)
        for j in range(56):
            u=U(-.14,.14);rot=a+u+x*.44+.087*np.sin(.726*x+j*.1)
            d=off+rng.gauss(0,.076)
            spread=rng.gauss(0,.047)
            if j%9==0:spread*=3.17
            theta=n+spread+.057*np.cos(rot*1.979+u)
            expansion=1+.209*np.sin(.921*x+a+side)+.086*np.cos(x*1.139-u*3.3)
            y=1.27*np.cos(theta)+d*np.cos(rot)*expansion
            z=.716*k*.24+(1.791+.206*np.cos(x*.663)+d*np.sin(rot)*expansion)*np.sin(theta)+.207*np.cos(1.716*x+side)
            z+=d*.504*np.sin(rot+.96)*np.cos(theta)
            col=choice(tone) if R()<.629 else palette
            if j in (1,17) and branch%3==1:col=light if side else core
            if j%25==1:col=choice([black,cool,ox])
            rad=U(.35,1.459)
            if col in (core,light):rad*=.58
            wire(c,np.column_stack([x,y,z]),col,rad)
    # Feather edges and discrete filaments escaping the main rope.
    for j in range(88):
        a=U(0,tau);off=U(.41,.827);t=n+U(-.167,.167)
        y=1.259*np.cos(t)+off*np.sin(.413*x+a)
        z=.15*k+(1.79+.226*np.cos(.61*x)+off*np.cos(.567*x+a))*np.sin(t)+.201*np.cos(1.716*x+side)
        wire(c,np.column_stack([x,y,z]),choice(tone),U(.23,.65))
major(0);major(1)
# A second, narrower intertwining pair keeps the anamorphic floor crop legible.
for side in range(2):
    c=new('副螺旋 %d'%side,.0078)
    for j in range(81):
        x=np.linspace(-13,13,258)
        t=x*1.136+side*pi+rng.gauss(0,.106)
        y=-1.62+.294*np.cos(t)+rng.gauss(0,.034)
        z=.113*np.sin(x*.913)+(.536+rng.gauss(0,.065))*np.sin(t)
        wire(c,np.column_stack([x,y,z]),choice([black,black,steel,white,ivory,light] if side else [black,ox,red,red,hot,core]),U(.216,.89))
# Sparse polished chips, glinting in the gaps and providing depth cues.
g=D.meshes.new('晶体');vs=[];faces=[];ids=[]
for i in range(921):
    p=V((U(-12.2,12.2),U(-2.63,6.6),U(-3.15,3.15)))
    r=.004+R()**5*.038
    a=V((U(-1,1),U(-1,1),U(-1,1))).normalized()*r
    b=V((.36,-.725,.044)).cross(a).normalized()*r*.57
    d=a.cross(b).normalized()*r*.38
    k=len(vs);vs.extend([p+a,p+b,p-a,p-b,p+d,p-d])
    col=mats.index(choice([steel,cool,cool,white,light,light,ivory,ox,core]))
    for s in range(4):
        faces.extend([(k+s,k+(s+1)%4,k+4),(k+(s+1)%4,k+s,k+5)]);ids.extend([col,col])
g.from_pydata(vs,[],faces)
for m in mats:g.materials.append(m)
g.polygons.foreach_set('material_index',ids);obj('悬浮银屑',g)
scene.render.engine='CYCLES';scene.cycles.samples=6;scene.cycles.max_bounces=2
scene.cycles.diffuse_bounces=0;scene.cycles.glossy_bounces=1
scene.cycles.sample_clamp_indirect=3;scene.cycles.use_denoising=False
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - High Contrast';scene.view_settings.exposure=-.085
scene.render.use_compositing=True
tree=D.node_groups.new('柔光','CompositorNodeTree');scene.compositing_node_group=tree
tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=tree.nodes.new('CompositorNodeRLayers');gl=tree.nodes.new('CompositorNodeGlare')
gl.inputs['Type'].default_value='Fog Glow';gl.inputs['Quality'].default_value='High'
gl.inputs['Threshold'].default_value=1.117;gl.inputs['Strength'].default_value=.411;gl.inputs['Size'].default_value=.389
out=tree.nodes.new('NodeGroupOutput')
tree.links.new(rl.outputs['Image'],gl.inputs['Image']);tree.links.new(gl.outputs['Image'],out.inputs[0])
scene.render.resolution_x=2048;scene.render.resolution_y=452;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=97
scene.render.filepath=str(Path(__file__).resolve().parent/'纤维.jpg')
bpy.ops.render.render(write_still=True)
