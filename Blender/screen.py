"""One material per image. Native Geometry Nodes switch both viewport and render."""
def tag(i,site):
    art=program[i]
    if art=='白笼':
        if site=='翻转':return '白笼带'
        if site in ('短边','角屏'):return '白笼侧'
    return art
assets={}
for k in sorted(set(program)|({'白笼带','白笼侧'} if '白笼' in program else set())):
    filename=artdir/(k+'.jpg')
    if not filename.is_file():raise FileNotFoundError(filename)
    a=D.images.load(str(filename));a.pack();a.filepath='//../art/'+filename.name
    a.use_fake_user=True;assets[k]=a
def canvas(n,c,parent,pos,width,h,dd,source,x0=0,x1=1,y0=0,y1=1,nx=3,ny=3,band=None):
    g=Geo();xy=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u=i/nx;v=j/ny
            g.v.append(((u-.5)*width,dd,(v-.5)*h))
            xy.append([x0+(x1-x0)*u,y0+(y1-y0)*v])
    for j in range(ny):
        for i in range(nx):
            a=j*(nx+1)+i;g.face((a,a+1,a+nx+2,a+nx+1),source)
    o=g.finish(n,c,parent,pos)
    face_uv(o,[xy[l.vertex_index] for l in o.data.loops])
    return o
mainm={(s,b):mat(s+['下','上'][b]+' | 环形幕',(.2,.15,.183),glow=1.) for s in ['长边','短边'] for b in [0,1]}
sidepanel=mat('角塔 | 双面竖屏',(.23,.18,.21),glow=1.)
flipmat=mat('台口 | 四面翻屏',(.21,.14,.18),glow=1.)
def configure_canvases():
    materials={}
    def m_for(k,which):
        group_name='环幕' if which in ('长边','短边') else which
        if (k,group_name) in materials:return materials[k,group_name]
        m=mat(f'LED · {group_name} / {k}',(.1,.25,.6),glow=1.5)
        nt=m.node_tree;link=nt.links.new;em=nt.nodes['Surface']
        tex=addnode(nt,'ShaderNodeTexImage',-435,36);tex.image=assets[k];tex.label=k
        tex.extension='EXTEND';tex.interpolation='Linear'
        link(tex.outputs[0],em.inputs[0])
        nt.nodes.active=tex
        if which=='翻转':
            drive(em.inputs[1],'default_value','gain*observed*(0.08+1.48*flip)',{'gain':'led','flip':'flip','observed':'out_屏幕输出'})
        else:
            drive(em.inputs[1],'default_value','gain*observed*1.47' if which=='角屏' else 'gain*observed*1.95',{'gain':'led','observed':'out_屏幕输出'})
        materials[k,group_name]=m
        return m
    accounts=[]
    for site,surfaces in [('长边',[mainm['长边',k] for k in range(2)]),('短边',[mainm['短边',k] for k in range(2)]),('角屏',[sidepanel]),('翻转',[flipmat])]:
        seq=[tag(i,site) for i in range(len(program))]
        labels=list(dict.fromkeys(seq))
        ng=D.node_groups.new('节目换屏 · '+site,'GeometryNodeTree')
        for side in ('INPUT','OUTPUT'):ng.interface.new_socket(name='Geometry',in_out=side,socket_type='NodeSocketGeometry')
        link=ng.links.new
        src=addnode(ng,'NodeGroupInput',-1340,660);out=addnode(ng,'NodeGroupOutput',480,660)
        sw=addnode(ng,'GeometryNodeIndexSwitch',-322,245);sw.data_type='MATERIAL'
        while len(sw.index_switch_items)<len(labels):sw.index_switch_items.new()
        for i,k in enumerate(labels):sw.inputs[i+1].default_value=m_for(k,site)
        select=addnode(ng,'GeometryNodeSetMaterial',207,660)
        link(select.outputs[0],out.inputs[0]);link(sw.outputs[0],select.inputs['Material'])
        # Physical surface proportions. Preserve features by cropping in the short dimension.
        uv=addnode(ng,'GeometryNodeInputNamedAttribute',-1553,388);uv.data_type='FLOAT_VECTOR';uv.inputs['Name'].default_value='Canvas'
        a=addnode(ng,'GeometryNodeSwitch',-1207,88);a.input_type='VECTOR'
        for inp,white in enumerate((False,True),1):
            ratio={'长边':68/15,'短边':31/15,'角屏':10.87/19.31,'翻转':64/5}[site]
            orig=(31/15 if site in ('短边','角屏') else 64/5 if site=='翻转' else 68/15) if white else 68/15
            a.inputs[inp].default_value=(min(1.,ratio/orig),min(1.,orig/ratio),1.)
        sub=addnode(ng,'ShaderNodeVectorMath',-1207,388);sub.operation='SUBTRACT';sub.inputs[1].default_value=(.5,.5,0.)
        link(uv.outputs['Attribute'],sub.inputs[0])
        mul=addnode(ng,'ShaderNodeVectorMath',-980,337);mul.operation='MULTIPLY'
        link(a.outputs[0],mul.inputs[1]);link(sub.outputs[0],mul.inputs[0])
        add=addnode(ng,'ShaderNodeVectorMath',-758,335);add.operation='ADD';add.inputs[1].default_value=(.5,.5,0.)
        link(mul.outputs[0],add.inputs[0])
        store=addnode(ng,'GeometryNodeStoreNamedAttribute',-560,660);store.data_type='FLOAT2';store.domain='CORNER'
        store.inputs['Name'].default_value='Canvas'
        link(src.outputs[0],store.inputs['Geometry']);link(add.outputs[0],store.inputs['Value'])
        link(store.outputs[0],select.inputs[0])
        for i,k in enumerate(seq):
            if i and seq[i-1]==k:continue
            key(sw.inputs[0],'default_value',clock(i),labels.index(k))
            key(a.inputs[0],'default_value',clock(i),k.startswith('白笼'))
        setconstant(ng)
        obs=[o for o in sc.objects if o.type=='MESH' and o.active_material in surfaces]
        for o in obs:
            mod=o.modifiers.new('自动换屏 · '+site,'NODES');mod.node_group=ng
            o['屏组']=site
        accounts.append(len(obs));report(f'{site} / {len(obs)} screens, {len(labels)} cards')
    assert accounts==[96,44,8,4],accounts

