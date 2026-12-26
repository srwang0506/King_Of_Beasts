"""Concert end mark. UVs on the original ADON key visual. No font substitution."""
def build_end_mark():
    if not (source/'brand.json').exists():return
    group_credits=group('05.9 · 谢幕题字 | EVOLUTION',panels)
    meshdata=json.loads((source/'brand.json').read_text())['mesh']
    im=D.images.load(str(source/'branding'/'ADON-巡演主海报.jpg'));im.pack()
    im.filepath='//../branding/ADON-巡演主海报.jpg'
    def finish_material(sub):
        m=mat('官方海报投影 · '+('下款' if sub else '万兽之王'),(.98,.98,.98),glow=1.7)
        nt=m.node_tree;link=nt.links.new;em=nt.nodes['Surface']
        tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-610,20)
        nt.nodes.active=tex
        if sub:
            gray=nt.nodes.new('ShaderNodeRGBToBW');gray.location=(-360,25)
            ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.location=(-160,22)
            ramp.color_ramp.elements[0].position=.075
            ramp.color_ramp.elements[1].position=.274
            link(tex.outputs[0],gray.inputs[0]);link(gray.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],em.inputs[0])
        else:link(tex.outputs[0],em.inputs[0])
        drive(em.inputs[1],'default_value','gain*2.2',{'gain':'led'})
        return m
    face=finish_material(False);sub=finish_material(True)
    pts=[];polys=[];coords=[];mats=[]
    S=.01425
    for region in meshdata:
        v=region['v'];start=len(pts);k=len(v)
        for offset in (0,.026):
            pts.extend([((x-504)*S,offset,(414-y)*S) for x,y in v]);coords.extend(v)
        for tri in region['faces']:
            polys.append(tuple(start+j for j in tri[::-1]));mats.append(0)
        for a,b in region['edges']:
            polys.append((start+a,start+b,start+k+b,start+k+a));mats.append(1)
    n=len(pts)
    for x,y in [(45,804),(957,804),(957,762),(45,762)]:
        pts.append(((x-504)*S,0,(414-y)*S));coords.append((x,y))
    polys.append(tuple(range(n,n+4)));mats.append(2)
    m=D.meshes.new('谢幕字标 / 官方主视觉 UV');m.from_pydata(pts,[],polys);m.update()
    for material in (face,metal,sub):m.materials.append(material)
    for poly,i in zip(m.polygons,mats):poly.material_index=i
    uv=m.uv_layers.new(name='PosterUV')
    for idx,loop in enumerate(m.loops):
        x,y=coords[loop.vertex_index]
        uv.data[idx].uv=((447+x*.5)/1383.,1.-(1535+y*.5)/2048.)
    for side,depth in enumerate([15.5,34.,15.5,34.]):
        a=side*pi/2
        ob=obj('谢幕 · 海报组合字标 '+str(side+1),m,group_credits,None,(sin(a)*(depth+.212),-cos(a)*(depth+.212),19.55))
        ob.rotation_euler.z=a;ob.visible_shadow=False
        ob['图源']='ADON · https://www.adonvision.com/work/king-of-beasts'
        ob['设计说明']='原海报主标题区域的 UV 投影。第41段抽看可见，四面布局按预演推定。'
        drive(ob,'location','19.55+height+trim',{'height':'lift','trim':'z'},2)
        for n,show_mark in [(1,False),(F(41,8.8),True),(F(41,18),False),(F(41,92.6),True),(sc.frame_end,True)]:
            for prop in ('hide_render','hide_viewport'):
                setattr(ob,prop,not show_mark);ob.keyframe_insert(data_path=prop,frame=n)
    # Four freestanding corner screens have distinct outward and inward faces.
    # Reuse the source UVs in portrait crop and cover the timed feed with black.
    opening=group('06.1 · 开场角屏标题',banners)
    matte=mat('角屏 | 素黑底',(.0007,.00085,.0012),glow=1.)
    g=Geo()
    g.quad((-5.438,0,-9.659),(5.438,0,-9.659),(5.438,0,9.659),(-5.438,0,9.659),matte)
    screens=[o for o in sc.objects if o.get('屏组')=='角屏']
    assert len(screens)==8
    for k,surface in enumerate(screens):
        if not k:
            black=g.finish('开场角屏 | 黑底 01',opening,surface,(0,-.702,0))
            blackdata=black.data
        else:black=obj(f'开场角屏 | 黑底 {k+1:02d}',blackdata,opening,surface,(0,-.702,0))
        mark=obj(f'开场角屏 | 官方题字 {k+1:02d}',m,opening,surface,(0,-.744,0))
        mark.scale=(.658,)*3
        for item in (mark,black):
            item.visible_shadow=False
            for prop in ('hide_render','hide_viewport'):
                for tick,invisible in ((1,False),(F(2,10.),True)):
                    setattr(item,prop,invisible)
                    item.keyframe_insert(data_path=prop,frame=tick)
            setconstant(item)
    report('EVOLUTION / 4 end-title reliefs and 8 opening corner faces')
build_end_mark()
