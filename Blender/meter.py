"""Time-aligned photometry. Blender's sampled F-curves keep all original 24 Hz
values inside the .blend. No runtime file access, frame handlers or add-ons.
The score is separate so the operator can fade back to the authored programme.
"""
import hashlib
MEASURED_KEYS=('上灯R','上灯G','上灯B','下灯R','下灯G','下灯B','现场强度','屏幕明度','可信度','中屏R','中屏G','中屏B')
field_source=source/'field.bin'
field_names=tuple(('顶架' if i<12 else '台口')+f'{i%12+1:02d}' for i in range(24)) if field_source.is_file() and meter_source.is_file() else ()
def read_meter():
    if not meter_source.is_file():
        report('No meter.bin. Using authored programme only.')
        return
    blob=meter_source.read_bytes()
    if len(blob)!=sc.frame_end*12:
        raise ValueError(f'{meter_source} 应含 {sc.frame_end} 行 × 12 字节，实际 {len(blob)} 字节')
    raw=np.frombuffer(blob,dtype=np.uint8).reshape((sc.frame_end,12))
    sc['测光帧数']=int(len(raw))
    sc['测光通道数']=len(MEASURED_KEYS)+len(field_names)
    sc['采用实测帧数']=int(np.count_nonzero(raw[:,8]))
    sc['测光文件校验']=hashlib.sha256(blob).hexdigest()
    values=np.asarray(raw,dtype=np.float32)/255
    for c in (values[:,:6],values[:,9:]):
        c[:]=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    if field_names:
        local=field_source.read_bytes()
        assert len(local)==sc.frame_end*24
        sc['分区文件校验']=hashlib.sha256(local).hexdigest()
        values=np.hstack((values,np.frombuffer(local,dtype=np.uint8).reshape((-1,24)).astype('f')/255))
    co=np.empty((len(raw),2),dtype='f');co[:,0]=np.arange(1,len(raw)+1)
    mode=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    interpolation=np.full(len(raw),mode,dtype=np.int32)
    bag=bus.animation_data.action.layers[0].strips[0].channelbags[0]
    for j,name in enumerate(MEASURED_KEYS+field_names):
        path='["测光_'+name+'"]'
        bus['测光_'+name]=float(values[0,j])
        curve=bag.fcurves.new(data_path=path,index=0)
        co[:,1]=values[:,j]
        pts=curve.keyframe_points;pts.add(len(raw))
        pts.foreach_set('co',co.ravel());pts.foreach_set('interpolation',interpolation)
        curve.update()
        curve.convert_to_samples(start=1,end=len(raw)+1)
        assert len(curve.sampled_points)==len(raw),(name,len(curve.sampled_points))
        for k in (0,257,4817,len(raw)//2,len(raw)-1):
            assert abs(curve.evaluate(k+1)-values[k,j])<.0001,(k,name)
    report(f'Photometry / {len(raw):,} frames × {len(MEASURED_KEYS)+len(field_names)} exact sample tracks')
read_meter()

# Distinct IDs avoid feedback between the faders, score and mixed outputs.
mixbus=obj('02 · 实拍调光  |  自动混合',None,control)
mixbus.empty_display_size=.07;mixbus.hide_render=True;mixbus.hide_select=True
def mix_track(name,authored,measured,expression):
    mixbus[name]=0.
    variables={'score':authored}
    if meter_source.is_file():
        variables.update({'obs':'测光_'+measured,'w':'测光_可信度','blend':'follow'})
    else:expression='score'
    drive(mixbus,'["'+name+'"]',expression,variables)
for j,name in enumerate(MEASURED_KEYS[:6]):
    rgb_fn=rgb if j<3 else secondary
    channel('设计_'+name,lambda i:rgb_fn(i)[j%3])
    mix_track(name,'设计_'+name,name,
        'score+(obs-score)*w*blend*'+('0.968' if j<3 else '0.915'))
# Linear photometric levels supplied by the external meter. Keep complete
# black at a confident blackout. The screen level modulates texture radiance.
bus['屏幕基准']=1.
mix_track('灯光输出','原始强度','现场强度','score+(obs-score)*w*blend')
mix_track('屏幕输出','屏幕基准','屏幕明度','score+(1.35*obs-score)*w*blend')
for j,name in enumerate(MEASURED_KEYS[9:]):
    mix_track(name,'设计_'+MEASURED_KEYS[j+3],name,'score+(obs-score)*w*blend')
for name in field_names:
    mix_track(name,'屏幕基准',name,'score+(min(1.67,.056+3.14*obs)-score)*w*blend')
linear(bus)
def patch_rgb(host,prop,alt=False):
    for ix in range(3):
        code='out_'+MEASURED_KEYS[ix+3*int(alt)]
        drive(host,prop,'v',{'v':code},ix)

