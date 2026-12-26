"""Compact, time-driven in-air lighting for Cycles.
Analytic scattering shells have a normalized chord profile, an axial fade and
advected 3D smoke. No simulation cache and no full-stadium volume march.
"""
def mathnode(tree,op,a,b,x,y):
    m=addnode(tree,'ShaderNodeMath',x,y);m.operation=op
    for idx,v in enumerate((a,b)):
        if type(v) in (float,int):m.inputs[idx].default_value=v
        else:tree.links.new(v,m.inputs[idx])
    return m.outputs[0]

def drifting_smoke(nt,geo,scale,contrast=1.):
    l=nt.links.new
    wind=addnode(nt,'ShaderNodeVectorMath',-1530,-410);wind.operation='ADD';wind.label='空气流动'
    l(geo.outputs['Position'],wind.inputs[0])
    for n,coef in enumerate([-.49,.92,-.35]):
        drive(wind.inputs[1],'default_value',f'phase*{coef}',{'phase':'phase'},n)
    noise=addnode(nt,'ShaderNodeTexNoise',-1270,-381);noise.noise_dimensions='3D'
    noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=4.
    noise.inputs['Roughness'].default_value=.587
    l(wind.outputs[0],noise.inputs['Vector'])
    m=addnode(nt,'ShaderNodeMapRange',-1050,-385);m.clamp=True;m.interpolation_type='SMOOTHERSTEP'
    for i,k in enumerate((.276,.714,1.-contrast*.94,1.+contrast*1.17),1):m.inputs[i].default_value=k
    l(noise.outputs['Fac'],m.inputs[0])
    return m.outputs[0]
def aerial_alpha(nt,exponent,scale,contrast):
    l=nt.links.new
    geo=addnode(nt,'ShaderNodeNewGeometry',-1770,70)
    dot=addnode(nt,'ShaderNodeVectorMath',-1460,70);dot.operation='DOT_PRODUCT'
    l(geo.outputs['Normal'],dot.inputs[0]);l(geo.outputs['Incoming'],dot.inputs[1])
    proj=mathnode(nt,'ABSOLUTE',dot.outputs[1],0,-1180,70)
    chord=mathnode(nt,'POWER',proj,exponent,-950,70)
    noise=drifting_smoke(nt,geo,scale,contrast)
    return mathnode(nt,'MULTIPLY',chord,noise,-740,60)
def add_shader(nt):
    surf=nt.nodes['Surface']
    output=next(i for i in nt.nodes if i.type=='OUTPUT_MATERIAL')
    add=addnode(nt,'ShaderNodeAddShader',329,46)
    tr=addnode(nt,'ShaderNodeBsdfTransparent',22,250)
    output.location=(580,50)
    nt.links.new(tr.outputs[0],add.inputs[0]);nt.links.new(surf.outputs[0],add.inputs[1])
    nt.links.new(add.outputs[0],output.inputs[0])
def no_shadows(ob):
    ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_glossy=False
    ob.display_type='WIRE';ob.show_wire=False
    ob.data.polygons.foreach_set('use_smooth',np.ones(len(ob.data.polygons),dtype=bool))
def glowbeam(n,alt=False):
    m=timed(n,(.32,.51,1),1,alt)
    nt=m.node_tree;l=nt.links.new
    shell=aerial_alpha(nt,3.9,.153,.956)
    texture=addnode(nt,'ShaderNodeTexCoord',-776,-281)
    separate=addnode(nt,'ShaderNodeSeparateXYZ',-562,-210)
    l(texture.outputs['UV'],separate.inputs[0])
    product=mathnode(nt,'MULTIPLY',shell,separate.outputs[0],-410,60)
    if field_names:
        # UV.y encodes the horizontal position of each aperture on its own
        # physical face. Upper and lower strips have separate photometry.
        meter=addnode(nt,'ShaderNodeValToRGB',-598,-495);meter.label='分区亮度 · 顶架与台口'
        ramp=meter.color_ramp
        ramp.elements[1].position=1.
        for j in range(1,23):ramp.elements.new(j/23.)
        for j,stop in enumerate(ramp.elements):
            for ix in range(3):drive(stop,'color','f',{'f':'out_'+field_names[j]},ix)
        l(separate.outputs[1],meter.inputs[0])
        product=mathnode(nt,'MULTIPLY',product,meter.outputs[0],-198,60)
    l(product,nt.nodes['Surface'].inputs[1])
    add_shader(nt)
    return m
ray1=glowbeam('光束 | 顶架分色');ray2=glowbeam('光束 | 台口分色',True)
def beamgroup(name,paths,phase):
    g=Geo();uvs=[];displ=[]
    N=14
    for p,q,r,strength,m,sweep in paths:
        if abs(p.y)/24.08>=abs(p.x)/44.08:
            field_x=p.x/44.08*(1 if p.y<0 else -1)
        else:field_x=p.y/24.08*(1 if p.x>0 else -1)
        sample=(min(11.,max(0.,5.5+field_x*6))+(12 if p.z<10 else 0))/23
        direction=(q-p).normalized()
        e=direction.cross(X if abs(direction.z)>.95 else Z).normalized();v=direction.cross(e)
        for j,(s,k) in enumerate([(0,2.14),(.048,1.12),(.16,.64),(.44,.28),(.74,.098),(1,0)]):
            pt=p.lerp(q,s)
            for i in range(N):
                angle=tau*i/N;g.v.append(pt+(e*cos(angle)+v*sin(angle))*(min(.132,r*.41)+r*s));displ.append(sweep*s)
            if j:
                a=len(g.v)-N*2
                for i in range(N):
                    z=a+i;t=a+(i+1)%N
                    g.face((z,t,t+N,z+N),m)
                    uvs.extend([(last,sample),(last,sample),(strength*k,sample),(strength*k,sample)])
            last=strength*k
    o=g.finish(name,aerial);face_uv(o,uvs)
    no_shadows(o)
    o.shape_key_add(name='初始角度')
    p=o.shape_key_add(name='扫光 | 相位 %02d'%phase)
    for i,dd in enumerate(displ):p.data[i].co+=dd
    drive(p,'value',f'.5+.49*sin(t*{.732+phase*.13} + {phase*1.79})',{'t':'phase'})
    weave_profiles(o,paths,phase)
def lamps_in_air():
    rng=random.Random(43881);u=rng.uniform
    for layer in range(4):
        paths=[]
        if layer==0:ring=path(44.08,24.08,7.93,280)
        elif layer==1:ring=path(42.90,22.90,7.,88)
        elif layer==2:ring=path(44.88,24.86,7.,88)
        else:ring=path(44.08,24.08,7.93,280)
        for i,(p,t,n) in enumerate(ring):
            if layer in (0,3):
                # Groups along the outer trim. Local fan centres stay aligned with
                # the five-element battens and follow the actual rounded corners.
                if layer==0:
                    if i%14 in (8,9,10,11,12,13):continue
                    z=35.995;rise=u(31,42);side=i%14-3.5
                    offset=3.98*side+3*sin(i*.08)
                    axis=n*(22+9*cos(i*.19))+Z*rise+t*offset;radius=u(1.35,3.7)
                    intensity=u(.111,.277);sweep=t*9.6-n*3.3
                else:
                    if i%28 not in (0,1,2,3,4,5,6,7,8,9):continue
                    z=33.934;side=i%28-4.5
                    axis=n*(22+7*cos(i*.15))-Z*26+t*side*2.48
                    radius=u(1.69,3.04);intensity=u(.064,.136);sweep=-t*9+n*3.3
                start=p+n*.237+Z*z
                m=ray2 if i%28 in (6,7) else ray1
            else:
                # Lenses are 692 mm above their yokes, 292 mm along the optical axis.
                start=p+n*.231+Z*(33.126 if layer==1 else 3.789)
                side=(i%11-5)
                if layer==1:
                    if abs(side)==5:continue
                    axis=n*(7.9+5.1*sin(i*.42))-Z*31+t*(side*3.75)
                    radius=u(1.98,3.62);intensity=u(.255,.57);sweep=t*6.9+n*4.5
                    m=ray1 if i%11 in (2,7) else ray2
                else:
                    if abs(side)>3:continue
                    axis=n*32+Z*(16+5*cos(i*.43))+t*side*6.29
                    radius=u(1.99,3.68);intensity=u(.14,.38);sweep=t*6.8+n*3.7
                    m=ray1 if i%11 in (2,8) else ray2
            paths.append((start,start+axis-sweep*.5,radius,intensity,m,sweep))
            # Split-prism mode. A matching soft halo and narrow pencil rays share
            # an aperture and move together through each lighting look.
            if (layer==0 and i%14 in (1,6)) or (layer in (1,2) and i%11 in (3,5,7)):
                for j in [-1,0,1]:
                    paths.append((start,start+axis-sweep*.5+t*1.67*j,.28 if j else .57,intensity*u(.86,1.31),m,sweep))
        beamgroup(['上沿飞扇','吊挂追束','地缘棱镜','顶架下沿帘幕'][layer],paths,layer)
lamps_in_air()

def haze_banks():
    rng=random.Random(39801)
    # Spatially limited light spill around the three rings and rig. Patches remain
    # visible in reflections only through the actual emissive fixtures.
    for level,label in enumerate(['舞台边缘','顶架散射','地面返光','主台弥散']):
        haze=timed('雾光 · '+label,(.2,.27,.89),1.,level in (2,3))
        nt=haze.node_tree;l=nt.links.new
        feather=aerial_alpha(nt,3.51,.114 if level in (0,2) else .061,.88)
        amount=addnode(nt,'ShaderNodeMath',-356,28);amount.operation='MULTIPLY'
        l(feather,amount.inputs[0]);l(amount.outputs[0],nt.nodes['Surface'].inputs[1])
        strength=(.078,.068,.039,.0098)[level]
        drive(amount.inputs[1],'default_value',
            f'{strength}*gain*amt*level*mist*(1.-quiet*.9)',
            {'gain':'main','amt':'beam','level':'power','mist':'haze','quiet':'灯型_hush'})
        add_shader(nt)
        g=Geo();h=(3.21,35.,4.3,23.)[level]
        for p,t,n in path(45.8,25.8,7.76,(32,22,21,12)[level]):
            r=(7.7,12.1,13.,22.43)[level]*rng.uniform(.71,1.36)
            g.orb(p+n*rng.uniform(-1.,1.2)+Z*(h+rng.uniform(-.4,.4)),(r,r,r*(.38,.58,.54,.62)[level]),haze,16,11)
        no_shadows(g.finish('灯光散射 · '+label,aerial))
haze_banks()
