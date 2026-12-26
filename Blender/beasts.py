"""Sculptures · modeled brass mechanisms and reworked CC0 animal studies.
Uses the rig hierarchy from stage.py. Run build_beasts() after extras.py.
"""
def build_beasts():
    import bpy, math, numpy as np
    from pathlib import Path
    from math import cos,sin,tau,pi,radians
    from mathutils import Vector as V, Matrix
    D=bpy.data
    files=Path(__file__).resolve().parent/'beasts_assets'
    sc=bpy.context.scene
    liftbase=D.objects.get('LIFT | 中央雕塑总升降')
    pivot=D.objects.get('卧狐 | 雕塑原点')
    group0=pivot.users_collection[0]
    def group(n):
        c=D.collections.new(n);group0.children.link(c);return c
    west=group('03.1  西端金狮 | 立姿与岩台')
    east=group('03.2  东端青象 | 上卷长鼻')
    crown=group('03.3  中央升降 | 卧兽雕塑')
    def mk(n,data,cl,parent=None,pos=(0,0,0)):
        o=D.objects.new(n,data);cl.objects.link(o)
        o.parent=parent;o.location=pos
        if not data:o.empty_display_type='PLAIN_AXES';o.empty_display_size=.35
        return o
    def load_animal(n,cl,title,tones,metal,rough,normal):
        before=set(D.objects)
        bpy.ops.import_scene.gltf(filepath=str(files/(n+'.glb')),import_pack_images=True,import_shading='NORMALS')
        o=next(o for o in D.objects if o not in before and o.type=='MESH')
        for c in list(o.users_collection):c.objects.unlink(o)
        cl.objects.link(o);o.name=title;o.data.name=title
        o['模型出处']='https://grab3d.com/models/animals/'+n+'/'
        o['源资产许可']='CC0 1.0'
        m=o.data.materials[0];m.name=title+' · 重制金属'
        m.diffuse_color=(*tones[2][1],1)
        nt=m.node_tree
        p=next(nd for nd in nt.nodes if nd.type=='BSDF_PRINCIPLED')
        albedo=p.inputs[0].links[0].from_socket
        for k in ['Metallic','Roughness','Base Color']:
            for lk in list(p.inputs[k].links):nt.links.remove(lk)
        p.inputs['Metallic'].default_value=metal
        p.inputs['Roughness'].default_value=rough
        p.inputs['Coat Weight'].default_value=.164
        p.inputs['Coat Roughness'].default_value=.249
        normalmap=next(nd for nd in nt.nodes if nd.type=='NORMAL_MAP')
        normalmap.inputs['Strength'].default_value=normal
        for nd in list(nt.nodes):
            if nd.type=='TEX_IMAGE' and nd.image:
                if not nd.image.packed_file:print('Embedded GLB',nd.image.name)
                nd.image.name='雕塑·'+n+' | '+str(nd.name)
            if nd.type in ['TEX_IMAGE','SEPARATE_COLOR','NORMAL_MAP']:nd.location.x-=430
        ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.location=(p.location.x-335,p.location.y)
        cr=ramp.color_ramp;cr.interpolation='EASE'
        cr.elements.remove(cr.elements[-1])
        for j,(l,co) in enumerate(tones):
            e=cr.elements.new(l) if j else cr.elements[0];e.position=l;e.color=(*co,1.)
        nt.links.new(albedo,ramp.inputs[0]);nt.links.new(ramp.outputs[0],p.inputs['Base Color'])
        return o
    gold_tones=[(.0,(.019,.008,.003)),(.018,(.226,.064,.008)),(.078,(.594,.256,.044)),(.215,(.94,.535,.127)),(.72,(.98,.819,.492))]
    white_tones=[(.0,(.077,.142,.13)),(.065,(.229,.366,.346)),(.34,(.421,.728,.657)),(.64,(.662,.839,.712)),(1,(.812,.936,.898))]
    lion=load_animal('lion',west,'西端 | 金狮 · 立像',gold_tones,.626,.409,.916)
    elephant=load_animal('elephant',east,'东端 | 青象 · 立像',white_tones,.307,.449,.941)
    run('recumbent.py')
    run('stone_animals.py')
    lift_lion(lion);lift_trunk(elephant)
    statue_roots=[]
    for d,o,c,h,theta,z0 in [(-1,lion,west,4.68,1.984,2.684),(1,elephant,east,2.53,-1.515,2.184)]:
        r=mk('西端 | 金狮台' if d<0 else '东端 | 青象台',None,c,None,(87.6*d,0,0))
        statue_roots.append(r);o.parent=r;o.scale=(h,h,h);o.rotation_mode='XYZ';o.rotation_euler=(0.,0.,theta)
        o.location.z=z0
        if d>0:o.location.x=.637
    outer_plinths(zip((west,east),statue_roots))
    for stage_part in [west,east]:
        for linked in stage_part.objects:
            for field in ['hide_render','hide_viewport']:
                drive(linked,field,'visible<.5',{'visible':'ends'})
    build_recumbent(crown,pivot,liftbase)
    for cam in sc.objects:
        if cam.type!='CAMERA':continue
        if cam.name.startswith('17 ·'):
            cam.location=(-70,-16,7.77)
            cam.rotation_euler=(V((-87,0,6.58))-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.lens=30.
        elif cam.name.startswith('23 ·'):
            cam.location=(72,-17,8.4)
            cam.rotation_euler=(V((87,0,6.6))-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.lens=28.
    for ob in list(bpy.context.selected_objects):ob.select_set(False)
    bpy.context.view_layer.objects.active=None
    sc['场边兽台']='两端立像参考杭州机位。可用总控切换其显示状态，从机位 17 和 23 查看。'
    if (files/'LICENSE.txt').exists():
        D.texts.new('05 | 雕塑原始素材').write((files/'LICENSE.txt').read_text(encoding='utf-8'))
    print('BEASTS |',len(west.objects),len(east.objects),len(crown.objects),flush=True)
