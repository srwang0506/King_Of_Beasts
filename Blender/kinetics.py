"""Animated beams and lightweight special effects. No external simulation files."""
def weave_profiles(o,paths,layer):
    # Deformations are baked as twelve independent shape layers, with the lens
    # position as their fixed origin. This preserves the native light fixture geometry.
    v=np.empty(len(o.data.vertices)*3,dtype='f')
    o.data.vertices.foreach_get('co',v)
    v=v.reshape((len(paths),6,14,3))
    start=np.asarray([tuple(k[0]) for k in paths],dtype='f');end=np.asarray([tuple(k[1]) for k in paths],dtype='f')
    centre=np.array((0,0,0.),dtype='f')
    radial=start.copy();radial[:,2]=0;radial/=np.linalg.norm(radial,axis=1)[:,None]
    tangent=radial[:,[1,0,2]]*np.array([-1.,1.,0.])
    wave=np.sin(np.arange(len(paths))*.59+layer)[:,None]
    side=(np.arange(len(paths))%2*2.-1)[:,None]
    rise=[42,-31,22,-27][layer]
    z=np.asarray((0.,0.,1.))
    u=np.array([0,.048,.16,.44,.74,1])[None,:,None,None]
    base=start[:,None,None,:]+u*(end-start)[:,None,None,:]
    for k,m in enumerate(PATS):
        if m=='fan':direction=end-start
        elif m=='cross':direction=radial*13+tangent*side*29+z*rise
        elif m=='column':direction=radial*3+z*rise
        elif m=='halo':direction=radial*32+tangent*5+z*rise*.45
        elif m=='wave':direction=radial*18+tangent*wave*23+z*(rise*(.63+.53*wave))
        elif m=='tunnel':direction=-radial*25+tangent*3.3+z*rise
        elif m=='sweep':direction=tangent*21+radial*19+z*rise*.62
        elif m=='crown':direction=radial*(12+side*7)+z*rise*(1.32+wave*.66)
        elif m=='laser':direction=radial*41+tangent*side*13+z*rise*.22
        elif m=='arch':direction=-radial*24+tangent*wave*15+z*rise*.88
        elif m=='rain':direction=radial*6+tangent*wave*2+z*rise*1.06
        else:direction=radial*2+tangent*4+z*rise*.55
        radius={'laser':.137,'rain':.49,'column':.74,'hush':.61,'halo':1.4}.get(m,1.)
        coords=start[:,None,None,:]+u*direction[:,None,None,:]+(v-base)*(1.+u*(radius-1.))
        if m=='arch':coords[:,:,:,2]+=(u[0,:,:,0]*(1.-u[0,:,:,0])*32)
        p=o.shape_key_add(name='图形 · '+m,from_mix=False)
        p.data.foreach_set('co',np.ascontiguousarray(coords,dtype='f').ravel())
        drive(p,'value','layer',{'layer':'灯型_'+m})
def effects():
    rng=random.Random(290314)
    U=rng.uniform;rand=rng.random
    names={'snow':'落雪','petals':'花瓣','dust':'星尘','sparks':'火星','embers':'余烬','mist':'薄雾','confetti':'彩纸','stars':'星点','rain':'雨丝'}
    colors={'snow':(.86,.945,1.),'petals':(1,.023,.066),'dust':(1,.61,.246),
            'sparks':(1,.383,.0603),'embers':(1,.109,.017),'mist':(.253,.363,.55),
            'confetti':(1,.709,.134),'stars':(.788,.885,1.),'rain':(.249,.636,.976)}
    power={'snow':5.1,'petals':2.4,'dust':6.3,'sparks':9.,'embers':7.,'mist':.087,'confetti':3.8,'stars':6.5,'rain':1.79}
    speed={'snow':2.3,'petals':2.67,'dust':.927,'sparks':5.82,'embers':2.13,'mist':.63,'confetti':2.53,'stars':.42,'rain':14.1}
    for kind in TYPES[1:]:
        label=names[kind];a=group('07.5 · '+label,fx)
        main=mat('特效 · '+label,colors[kind],glow=power[kind])
        nt=main.node_tree;surf=nt.nodes['Surface']
        drive(surf.inputs[1],'default_value',f'{power[kind]}*gain*amt',{'gain':'fx','amt':'特效_'+kind})
        if kind=='mist':
            # Transparent, feathered nimbus along the edge of the deck.
            tr=addnode(nt,'ShaderNodeBsdfTransparent',-188,397)
            add=addnode(nt,'ShaderNodeAddShader',213,198)
            out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
            nt.links.new(tr.outputs[0],add.inputs[0]);nt.links.new(surf.outputs[0],add.inputs[1]);nt.links.new(add.outputs[0],out.inputs[0])
            attr=addnode(nt,'ShaderNodeAttribute',-762,67);attr.attribute_name='浓度'
            tint=addnode(nt,'ShaderNodeMixRGB',-393,67);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1
            nt.links.new(attr.outputs['Fac'],tint.inputs[1])
            patch_rgb(tint.inputs[2],'default_value',True)
            nt.links.new(tint.outputs[0],surf.inputs[0])
        for phase in range(5):
            g=Geo();alpha=[]
            for j in range(26 if kind=='mist' else 560):
                side=j%4
                d=V((sin(side*pi*.5),-cos(side*pi*.5),0));t=Z.cross(d)
                depth=(19.4 if not side%2 else 39.3)
                width=43 if not side%2 else 23
                q=d*(depth+U(-2.7,5.9))+t*U(-width,width)+Z*U(-2.91,2.91)
                if kind=='sparks':
                    q=d*(depth+4.41)+t*(round(U(-width,width)/6)*6+U(-.61,.61))+Z*U(-1.94,1.94)
                s=U(.017,.063);p=rand()*tau;dir=t*cos(p)+d*sin(p);v=Z*cos(p)+d*sin(p)
                if kind=='mist':
                    x=U(3.3,7.9);y=U(1.517,3.51)
                    g.orb(q,(x,x*.72,y),main,15,9)
                    alpha.extend([float(sin(pi*(k//15)/9)**1.56) for k in range(150)])
                elif kind in ('rain','sparks'):
                    h=U(.201,.765) if kind=='rain' else U(.083,.382)
                    g.tube(q,q+Z*h+t*h*(.11 if kind=='rain' else U(-.32,.32)),.013 if kind=='rain' else .025,main,3,.003)
                elif kind in ('petals','confetti'):
                    w=s*dir*1.34;h=s*v*1.49
                    for ends in (-1,1):
                        g.quad(q+ends*w-h,q+ends*w+h,q+h+Z*.015,q-h+Z*.015,main if kind=='petals' or j%3 else pearl)
                else:
                    g.poly([q-dir*s,q+Z*s*1.62,q+dir*s,q-Z*s*1.62],main)
                    if kind=='stars':g.poly([q-.3*t,q+.04*Z,q+.3*t,q-.04*Z],main)
            o=g.finish(f'{label} / 落区 {phase+1}',a)
            o.visible_shadow=False;o.visible_glossy=False;o.visible_diffuse=False
            if alpha:o.data.attributes.new('浓度','FLOAT','POINT').data.foreach_set('value',alpha)
            if kind=='mist':o.display_type='WIRE'
            for field in ('hide_render','hide_viewport'):
                drive(o,field,'on<0.5 or amt<0.005',{'on':'fx','amt':'特效_'+kind})
            span=32 if kind not in ('mist','sparks','embers') else 14 if kind!='mist' else 8
            sign=-1 if kind in ('snow','petals','confetti','rain') else 1
            u=f'(t*{sign*speed[kind]}+{phase*span/5})'
            expr=f'{u}-{span}*floor({u}/{span})+1.55'
            drive(o,'location',expr,{'t':'phase'},2)
            drive(o,'location',f'1.42*sin(t*.829+{phase})',{'t':'phase'},0)
            drive(o,'location',f'.68*cos(t*.91+{phase})',{'t':'phase'},1)
    report('special effects')

