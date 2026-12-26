"""Run standalone Blender on this script to audit the closed and reopened show.
Pass -- pictures to render four examples, or -- shots 14,164,12,1280,4 etc.
"""
from pathlib import Path
import bpy,json,sys,math
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
folder=Path(__file__).resolve().parent
base=folder/'_test' if '--mock' in args else folder
p=base/'万兽之王_纯舞台.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
D=bpy.data;sc=bpy.context.scene
show=json.loads(D.texts['show.json'].as_string())
cams={int(o.name[:2]):o for o in sc.objects if o.type=='CAMERA'}
desk=D.objects[sc['主控物体']];mod=desk.modifiers['演出控制台']
settings=json.loads(sc['调光台参数'])
bus=next(o for o in sc.objects if o.name.startswith('01 · 演出调度'))
assert len(show)==41 and len(cams)==27 and sc.frame_end==282672
assert sc.cycles.transparent_max_bounces>=128
assert sorted(m.frame for m in sc.timeline_markers)==[1+round(24*t['start']) for t in show]
assert sc.frame_current==sc['首帧预览'] and sc.camera==cams[6]
assert not D.armatures and not [im.name for im in D.images if im.source=='FILE' and not im.packed_file]
assert not [o.name for o in D.objects if any(q in o.name for q in ('人群','歌手','演员','观众','群舞','乐手','头发'))]
if not '--mock' in args and (base.parent/'art').is_dir():
    assert show==json.loads((base.parent/'show.json').read_text(encoding='utf8'))
    for k in {q['art'] for song in show for q in song['cues']}|{'白笼侧','白笼带'}:
        image=next(im for im in D.images if im.filepath=='//../art/'+k+'.jpg')
        assert image.packed_file.data==(base.parent/'art'/(k+'.jpg')).read_bytes(),k
    print('Verified all',len({q['art'] for song in show for q in song['cues']}|{'白笼侧','白笼带'}),'packed LED textures and programme data.',flush=True)
assert D.objects['LIFT | 中央雕塑总升降'] and D.objects['架子鼓 / 总控']
assert all(len([o for o in sc.objects if o.get('屏组')==k])==size for k,size in [('长边',96),('短边',44),('角屏',8),('翻转',4)])
def curves(tree):
    return {fc.data_path:fc for layer in tree.animation_data.action.layers for st in layer.strips for b in st.channelbags for fc in b.fcurves}
groups={k:D.node_groups['节目换屏 · '+k] for k in ('长边','短边','角屏','翻转')}
gates={}
for label,tree in groups.items():
    node=next(n for n in tree.nodes if n.bl_idname=='GeometryNodeIndexSwitch')
    track=curves(tree)[node.inputs[0].path_from_id('default_value')]
    gates[label]=(node,track)
tracks=curves(bus)
def F(n,t):return round((show[n-1]['start']+t)*24)+1
cues=[(F(s['id'],t['t']),t) for s in show for t in s['cues']]
for i,(start,q) in enumerate(cues):
    stop=cues[i+1][0] if i+1<len(cues) else sc.frame_end+1
    at=min(start+round(q['fade']*24),stop-1)
    for channel in ('power','rate','density','lift','gap','yaw','flip','lion'):
        value=tracks['["'+channel+'"]'].evaluate(at)
        assert abs(q[channel]-value)<.002,(i,start,channel,value,q[channel])
    for site,(node,track) in gates.items():
        dest=q['art']
        if dest=='白笼' and site!='长边':dest+='带' if site=='翻转' else '侧'
        idx=round(track.evaluate(start))
        assert node.inputs[idx+1].default_value.name.endswith(' / '+dest),(site,start,dest)
assert len(cues)==sc['演出提示数']
assert sc['环幕背箱']==1400 and sc['伺服减速器']==280
assert sc['近景模块原型面数']>12000 and sc['转轴原型面数']>8200
linked=[o for o in sc.objects if o.name.startswith('驱动背舱 | ')]
assert len(linked)==140 and all(len(o.instance_collection.objects)==11 and o.parent for o in linked)
if '谢幕 · 海报组合字标 1' in D.objects:
    marks=[ob for ob in sc.objects if ob.name.startswith('谢幕 · 海报组合字标 ')]
    assert len(marks)==4 and all(len(ob.data.uv_layers['PosterUV'].data)>0 for ob in marks)
    for frame,visible in [(F(41,8.7),False),(F(41,11.),True),(F(41,18.5),False),(F(41,92.5),False),(F(41,100),True),(sc.frame_end,True)]:
        sc.frame_set(frame)
        assert all(ob.hide_render!=visible and ob.hide_viewport!=visible for ob in marks)
    for frame,visible in [(1,True),(F(1,88),True),(F(2,10)-1,True),(F(2,10),False),(F(41,100),False)]:
        sc.frame_set(frame)
        mark=[o for o in sc.objects if o.name.startswith('开场角屏 | ')]
        assert len(mark)==16 and all(o.hide_render!=visible and o.hide_viewport!=visible for o in mark)
    print('Verified four-sided UV title, eight corner graphics and timing',flush=True)
def update(k,val):
    mod[settings[k]]=val;desk.update_tag();bpy.context.view_layer.update()
sc.frame_set(F(14,164))
upper=D.objects['A | 上幕吊点组'];lion=D.objects['LIFT | 中央雕塑总升降']
desk_light=D.materials['灯芯 · 主色'].node_tree.nodes['Surface'].inputs[1]
z=upper.location.z;gain=desk_light.default_value
update('z',.47);assert abs(upper.location.z-z-.47)<.001,(z,upper.location.z)
update('z',0.)
update('main',.3);assert abs(desk_light.default_value-.3*gain)<.002 and gain>=0,(gain,desk_light.default_value)
update('main',1.)
update('raise',True);assert abs(lion.location.z)<.001
update('raise',False)
update('fx',False)
assert all(o.hide_render for c in D.collections if c.name.startswith('07.5 · ') for o in c.objects)
update('fx',True)
update('keys',True);assert abs(D.objects['钢琴段总控 · 第 28 段'].location.z-2.919)<.001
update('keys',False)
assert not any('日轮' in o.name or '冰熊' in o.name or '狮首' in o.name for o in sc.objects)
ends=[D.objects['西端 | 金狮 · 立像'], D.objects['东端 | 青象 · 立像']]
for flag in (False,True):
    update('ends',flag)
    assert all(o.hide_render!=flag for o in ends)
for n,t,val in [(5,146,0),(8,36,0),(8,100,1),(8,270,1),(8,323,0),(16,88,0)]:
    sc.frame_set(F(n,t));assert abs(lion.location.z-11.55*(val-1.))<.001,(n,t,lion.location.z)
    if val:
        tip=D.objects['白狐 | 鼻吻 · 鼻翼与唇弧']
        x,y,z=(tip.matrix_world@tip.data.vertices[0].co)
        assert abs(x)<1.7 and y< -2.6 and 4.4<z<6.7
print('Verified central fox, stage ends and motion timeline',flush=True)
if 'follow' in settings:
    import numpy as np, hashlib
    m=next(o for o in sc.objects if o.name.startswith('02 · 实拍调光'))
    metered=('上灯R','上灯G','上灯B','下灯R','下灯G','下灯B','现场强度','屏幕明度','可信度','中屏R','中屏G','中屏B')
    assert sc['测光帧数']==sc.frame_end and sc['测光通道数'] in (12,36)
    datafile=(base if '--mock' in args else base.parent)/'meter.bin'
    if datafile.exists():
        payload=datafile.read_bytes()
        assert hashlib.sha256(payload).hexdigest()==sc['测光文件校验']
        expected=np.frombuffer(payload,dtype=np.uint8).reshape((-1,12)).astype('f')/255
        for c in (expected[:,:6],expected[:,9:]):
            c[:]=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
        if sc['测光通道数']==36:
            fp=datafile.parent/'field.bin'
            if fp.is_file():
                local=fp.read_bytes()
                assert hashlib.sha256(local).hexdigest()==sc['分区文件校验']
                metered+=tuple(('顶架' if i<12 else '台口')+f'{i%12+1:02d}' for i in range(24))
                expected=np.hstack((expected,np.frombuffer(local,dtype=np.uint8).reshape((-1,24)).astype('f')/255))
        pts=np.empty((sc.frame_end,2),dtype='f')
        for i,k in enumerate(metered):
            values=tracks['["测光_'+k+'"]'].sampled_points
            assert len(values)==sc.frame_end
            values.foreach_get('co',pts.ravel())
            assert np.all(pts[:,0]==np.arange(1,len(pts)+1))
            assert np.allclose(pts[:,1],expected[:,i],atol=.00002),k
        print('Verified all',sc.frame_end*len(metered),'photometric samples against meter.bin',flush=True)
    chips=[D.materials['灯芯 · '+name].node_tree.nodes['Surface'].inputs[0] for name in ('主色','辅色')]
    light=next(l for l in D.lights if l.name.startswith('顶侧染色'))
    led=D.materials['LED · 环幕 / 白笼'].node_tree.nodes['Surface'].inputs[1]
    for frame in (1,34871,F(14,164),142921,sc.frame_end):
        sc.frame_set(frame)
        for w in (0.,.71,1.):
            update('follow',w)
            a=w*bus['测光_可信度']
            for i,name in enumerate(metered[:6]):
                score=bus['设计_'+name];value=score+(bus['测光_'+name]-score)*a*(.968 if i<3 else .915)
                assert abs(m[name]-value)<.00002,(name,frame,w,value,m[name])
                assert abs(chips[i//3].default_value[i%3]-value)<.00002
                if i<3:assert abs(light.color[i]-value)<.00002
            assert abs(m['灯光输出']-((1-a)*bus['power']+a*bus['测光_现场强度']))<.00002
            assert abs(m['屏幕输出']-((1-a)+a*1.35*bus['测光_屏幕明度']))<.00002
            assert abs(led.default_value-m['屏幕输出']*1.95)<.00002
            assert abs(desk_light.default_value-19*m['灯光输出'])<.0003
    print('Verified master mix at zero, partial and full weight',flush=True)


# Test real geometry evaluation for both rectangular walls, portrait towers and flippers.
for n,t in [(1,20),(5,126),(14,164),(22,143),(28,45),(41,81)]:
    sc.frame_set(F(n,t));deps=bpy.context.evaluated_depsgraph_get()
    for key,(node,track) in gates.items():
        o=next(o for o in sc.objects if o.get('屏组')==key)
        me=o.evaluated_get(deps).data
        m=me.materials[me.polygons[0].material_index]
        assert m.name==node.inputs[1+round(track.evaluate(sc.frame_current))].default_value.name,(n,m.name,key)
        assert me.uv_layers.get('Canvas')
    assert abs(lion.location.z-11.55*(bus['lion']-1.))<.001
    assert abs(upper.location.z-bus['lift']-.5*bus['gap'])<.001
driven=list(D.objects)+list(D.lights)+list(D.shape_keys)+[m.node_tree for m in D.materials if m.node_tree]
dvs=[(o.name,c) for o in driven if o.animation_data for c in o.animation_data.drivers]
bad=[(s,c.data_path,c.driver.expression) for s,c in dvs if not c.driver.is_simple_expression or not c.driver.is_valid]
assert not bad,bad[:12]
print('VERIFIED',len(sc.objects),'objects,',len(cues),'cues,',len(dvs),'simple drivers,',len(cams),'cameras,',sc['打包图像'],'packed images, no armatures',flush=True)
def shot(fn,n,t,cam,w,ss):
    sc.frame_set(F(n,t));sc.camera=cams[cam];sc.cycles.samples=ss
    sc.render.resolution_x=w;sc.render.resolution_y=w//2
    sc.render.filepath=str(fn)
    bpy.ops.render.render(write_still=True)
sc.render.use_persistent_data=True
if 'pictures' in args or 'cover' in args:
    sc.cycles.denoising_prefilter='ACCURATE'
    shot(base/'01_动物世界卧狐.png',8,100,6,1300,5)
if 'pictures' in args:
    shot(base/'02_金狮岩台.png',1,60,17,1300,6)
    shot(base/'03_青象卷鼻.png',1,60,23,1300,6)
    shot(base/'04_开场角屏.png',1,38,12,1280,5)
if 'shots' in args:
    for spec in args[args.index('shots')+1:]:
        n,t,c,w,ss=(fn(s) for fn,s in zip((int,float,int,int,int),spec.split(',')))
        shot(base/f'舞台_P{n:02d}_{t:g}_机位{c:02d}.png',n,t,c,w,ss)

