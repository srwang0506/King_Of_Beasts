"""Store the selected mixing surface, programme sheet, source manifest and camera index."""
assert len(angles)==27 and not any(o.type=='ARMATURE' for o in D.objects)
assert len(sc.timeline_markers)==41
shot=F(8,100)
sc.frame_set(shot);sc.camera=angles[5]
sc.render.filepath='//渲染预览/舞台_'
sc['场景']='万兽之王  /  纯舞台'
sc['说明']='纯舞美预演。灯光受录像测光数据和节目表共同驱动，机构尺寸、轨迹与屏幕为现场观察基础上的设计推断。'
if sc.get('测光帧数'):
    D.texts.new('04  /  实拍测光').write('洛阳场 · 测光数据以每秒 24 帧写入 01 演出调度对象。\n灯光总控中的“实拍跟随”按可信度混合现场测光和节目预设，零为关闭。\n'+str(sc['测光帧数'])+' 帧，'+str(sc['测光通道数'])+' 路。RGB 已转为线性光。\n灯光预演并非现场控台参数。\n')
sc['演出提示数']=len(program);sc['机位数']=len(angles);sc['空座灯阵']=len(spots)
sc['主屏叶片']=140;sc['角塔屏面']=8;sc['翻屏']=4
sc['主控物体']=desk.name
sc['调光台参数']=json.dumps({k:v[0] for k,v in settings.items()})
sc['首帧预览']=shot
for im in D.images:
    if im.source=='FILE':
        im.use_fake_user=True
        if not im.packed_file:im.pack()
        assert im.packed_file,im.name
sc['打包图像']=sum(1 for im in D.images if im.packed_file)
D.texts.new('show.json').write(json.dumps(show,ensure_ascii=False,indent=2))
D.texts.new('00  /  打开工程').write((root/'使用说明.txt').read_text(encoding='utf-8'))
D.texts.new('01  /  分段标记').write('\n'.join(f"{s['id']:02d}   {code(F(s['id']))}    {s['title']}    帧 {F(s['id'])}    {s['design']}" for s in show))
D.texts.new('02  /  灯光与机械提示').write('\n'.join(f"{code(ticks[i])}   {indices[i]:02d}   {q['name']}    {q['art']}   {q['a']}   {q['b']}   {q['pattern']}   {q['fx']}" for i,q in enumerate(timeline)))
D.texts.new('03  /  机位索引').write('\n'.join(f"{cam.name}    {cam.data.lens:.1f} mm" for cam in angles))
for ob in list(bpy.context.selected_objects):ob.select_set(False)
desk.select_set(True)
bpy.context.view_layer.objects.active=desk
bpy.context.view_layer.update()
for screen in D.screens:
    for area in screen.areas:
        sp=area.spaces.active
        if area.type=='VIEW_3D':
            sp.camera=sc.camera;sp.overlay.show_overlays=False;sp.clip_end=1600;sp.clip_start=.02
            sp.shading.type='SOLID';sp.shading.color_type='TEXTURE'
            sp.shading.light='STUDIO';sp.shading.show_cavity=False;sp.shading.show_object_outline=False
            sp.region_3d.view_distance=103;sp.region_3d.view_location=(0,0,15)
            sp.region_3d.view_rotation=sc.camera.matrix_world.to_quaternion()
            sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=7.8
        if area.type=='PROPERTIES':
            try:sp.context='MODIFIER'
            except TypeError:pass
        if area.type=='TEXT_EDITOR':sp.text=D.texts['00  /  打开工程']
        if area.type=='DOPESHEET_EDITOR':sp.show_markers=True
if 'Layout' in D.workspaces:D.workspaces['Layout'].name='舞台总控'
if 'Scripting' in D.workspaces:D.workspaces['Scripting'].name='使用说明'
target=root/'万兽之王_纯舞台.blend'
if '--data' in args:target=source/target.name
report(f'{len(D.objects)} objects, {len(angles)} cameras, {sc["打包图像"]} images')
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
report('SAVED '+str(target))

