"""Convert the shared concert score into ordinary keyframes and simple drivers."""
source=Path(args[args.index('--data')+1]).resolve() if '--data' in args else root.parent
show=json.loads((source/'show.json').read_text(encoding='utf-8-sig'))
artdir=source/'art'
assert len(show)==41
startframes=[];program=[];ticks=[];indices=[];timeline=[];cursor=0.
PATS='fan cross column halo wave tunnel sweep crown laser arch rain hush'.split()
TYPES='none snow petals dust sparks embers mist confetti stars rain'.split()
def frame_at(seconds):return 1+round(24*seconds)
def F(n,t=0):return frame_at(show[n-1]["start"]+t)
def code(f):
    t=(f-1)//24
    return f'{t//3600:02d}:{t//60%60:02d}:{t%60:02d}'
for n,ev in enumerate(show,1):
    assert ev['id']==n and ev['start']==cursor and ev['cues'][0]['t']==0
    startframes.append(frame_at(cursor))
    sc.timeline_markers.new(f"{n:02d}  {ev['title']}",frame=F(n))
    for q in ev['cues']:
        t=F(n,q['t'])
        assert (not ticks or t>ticks[-1]) and q['t']<ev['duration']
        assert q['pattern'] in PATS and q['fx'] in TYPES
        ticks.append(t);indices.append(n);program.append(q['art']);timeline.append(q)
    cursor+=ev['duration']
ticks.append(frame_at(cursor));sc.frame_end=ticks[-1]-1
assert sc.frame_end==282672
def clock(i):return ticks[i]
def convert(s):
    nums=[int(s[k:k+2],16)/255 for k in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in nums)
def rgb(i):return convert(timeline[i]['a'])
def secondary(i):return convert(timeline[i]['b'])
def fadeframe(i):
    return min(clock(i+1)-1,clock(i)+(round(24*timeline[i]['fade']) if i else 0))
def cue(fn):
    last=None
    for i,q in enumerate(timeline):
        v=fn(i);f=clock(i);e=fadeframe(i)
        if v==last:continue
        if i:yield f-(e==f),last
        yield e,v
        last=v
def linear(block):
    a=block.animation_data.action
    for layer in a.layers:
        for st in layer.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
def cyclic(o):
    for layer in o.animation_data.action.layers:
        for st in layer.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:fc.modifiers.new('CYCLES')
# The editable mixing controls sit on an actual console at the south mix position.
def make_console():
    g=Geo()
    shell=mat('调光台 / 黑色磨砂',(.023,.027,.038),.31,.36)
    lid=mat('调光台 / 金属面板',(.068,.072,.098),.55,.331)
    aqua=mat('推子 / 青色',(0.05,.566,.744),glow=2.35)
    button=mat('推子 / 琥珀',(1,.309,.042),glow=1.98)
    g.box((0,0,.044),(1.53,.698,.088),shell)
    g.box((0,0,.087),(1.485,.662,.017),lid)
    for s in (-1,1):
        g.box((s*.754,0,.082),(.035,.703,.105),plate)
        g.box((s*.746,-.16,.127),(.012,.298,.007),metal)
    for i in range(24):
        x=(i-11.5)*.0574
        m=aqua if i%8<4 else button
        g.box((x,-.136,.098),(.006,.201,.006),rub)
        g.box((x,-.14+.084*sin(i*.68),.11),(.026,.052,.022),ivory)
        for j in range(7):g.box((x+.016,-.221+j*.028,.099),(.009,.002,.002),metal)
        g.tube((x,.054,.101),(x,.054,.138),.018,shell,10)
        g.tube((x,.054,.138),(x,.054,.14),.015,m,10)
        g.box((x,.003,.103),(.04,.027,.01),m)
        for j in range(2):g.box((x,-.268-j*.032,.103),(.04,.025,.013),m if (i+j)%6==0 else dark)
    for i in range(3):
        x=(i-1)*.462
        g.box((x,.182,.141),(.439,.157,.108),dark)
        g.box((x,.182,.196),(.418,.143,.005),night)
        for k in range(13):
            y=.028+.087*(.5+.5*cos(k*.995+i))
            g.box((x-.181+k*.03,.114+y*.5,.201),(.021,y,.003),button if k%4==0 else aqua)
    g.box((0,.289,.156),(1.43,.014,.104),shell)
    for k in range(32):g.tube(((k-15.5)*.042,.291,.157),((k-15.5)*.042,.312,.157),.01,metal,8)
    return g.finish('00 · 舞台总控  |  选中后切换到修改器',control,None,(-12,-56.32,2.36))
desk=make_console()
bus=obj('01 · 演出调度  |  自动关键帧',None,control)
bus.empty_display_size=.07;bus.hide_select=True;bus.hide_render=True
panel=D.node_groups.new('灯光 · 屏幕 · 特效 · 机械','GeometryNodeTree')
for direction in ['INPUT','OUTPUT']:panel.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
settings={}
def fader(name,label,value,lo,hi,desc):
    boolean=type(value) is bool
    a=panel.interface.new_socket(name=label,in_out='INPUT',socket_type='NodeSocketBool' if boolean else 'NodeSocketFloat')
    a.description=desc;a.default_value=value
    if not boolean:a.min_value=lo;a.max_value=hi
    settings[name]=(a.identifier,value)
fader('main','灯光总亮度',1.,0.,2.5,'控制演出灯光与灯芯，保留场馆照明')
fader('led','屏幕总亮度',1.,0.,2.5,'全部环幕、角屏、翻屏与地面画幅')
fader('beam','扫光亮度',1.,0.,3.,'光束强度倍率，零为关闭')
fader('sea','荧光点阵',1.,0.,3.,'看台及内场灯点亮度')
fader('haze','光雾浓度',1.,0.,2.5,'围绕吊架和台口的光雾扩散，零为关闭')
fader('fx','开启特效',True,0.,1.,'雪、雨、薄雾、火星和纸花')
fader('z','环幕微调 / m',0.,-2.,2.,'在节目高度上增加或减少垂直位移')
fader('angle','百叶微调 / °',0.,-84.,84.,'增加或减少机构的开合角，自动限制在 0 至 84 度')
fader('raise','强制升起中央雕塑',False,0.,1.,'勾选时覆盖升降调度，取消后自动恢复')
fader('ends','两端兽像',True,0.,1.,'显示西侧金狮和东侧青象，以及两端独立八角台')
fader('keys','常显三角钢琴',False,0.,1.,'钢琴在第 28 段自动出现，勾选则常显')
meter_source=source/'meter.bin'
if meter_source.is_file():
    fader('follow','实拍跟随',1.,0.,1.,'按测光可信度混合上下灯色、现场明暗与屏幕亮度。调到 0 切回原编排')
src=addnode(panel,'NodeGroupInput',-320,0);target=addnode(panel,'NodeGroupOutput',230,0)
panel.links.new(src.outputs[0],target.inputs[0])
mod=desk.modifiers.new('演出控制台','NODES');mod.node_group=panel;mod.show_expanded=True
for sid,value in settings.values():mod[sid]=value

def drive(host,prop,expr,args,index=-1):
    fc=host.driver_add(prop,index) if index!=-1 else host.driver_add(prop)
    d=fc.driver;d.type='SCRIPTED'
    for var,code in args.items():
        u=d.variables.new();u.name=var;u.type='SINGLE_PROP';t=u.targets[0]
        if code in settings:
            t.id=desk;t.data_path=f'modifiers["演出控制台"]["{settings[code][0]}"]'
        elif code=='power' or code.startswith('out_'):
            t.id=mixbus;t.data_path='["'+('灯光输出' if code=='power' else code[4:])+'"]'
        else:
            t.id=bus;t.data_path='["'+('power' if code=='原始强度' else code)+'"]'
    d.expression=expr
    return fc
# Custom properties require bracket assignment, since they are not RNA attributes.
def channel(name,fn):
    path='["'+name+'"]'
    for f,v in cue(fn):
        bus[name]=float(v);bus.keyframe_insert(data_path=path,frame=f)
for nm in ['power','lift','gap','yaw','lion','flip','density','rate']:
    channel(nm,lambda i:timeline[i][nm])
channel('grand',lambda i:float(indices[i]==28))
for nm in PATS:channel('灯型_'+nm,lambda i:float(timeline[i]['pattern']==nm))
for nm in TYPES[1:]:channel('特效_'+nm,lambda i:float(timeline[i]['fx']==nm)*timeline[i]['density'])
phase=0.
for i,f in enumerate(ticks):
    bus['phase']=phase;bus.keyframe_insert(data_path='["phase"]',frame=f)
    if i<len(timeline):phase+=(clock(i+1)-f)/24*(.219+timeline[i]['rate']*1.114)
run('meter.py')
def timed(n,c,power,alt=False):
    m=mat(n,c,glow=power);p=m.node_tree.nodes['Surface']
    patch_rgb(p.inputs[0],'default_value',alt)
    return m
def intensity(m,power,channel='main'):
    drive(m.node_tree.nodes['Surface'].inputs[1],'default_value',f'{power}*gain*level',{'gain':channel,'level':'power'})
edge=timed('轮廓 · 分色总线',(.08,.61,1),4.6)
fire=timed('灯芯 · 主色',(1,.21,.04),19)
pearl=timed('灯芯 · 辅色',(1,.82,.47),14,True)
line=timed('地屏 · 纹路',(.28,.71,1),1.7)
for mt,strength in [(edge,4.6),(fire,19),(pearl,14),(line,1.7)]:intensity(mt,strength)
def animate_panel(o,side,band,j):
    sign=(-1 if band else 1)*(-1 if side in (0,2) else 1)
    rot=side*pi/2
    drive(o,'rotation_euler',f'{rot}+({sign})*0.01745329251994*min(84,max(0,angle+trim))',{'angle':'yaw','trim':'angle'},2)
def flip_gate(ob):
    drive(ob,'rotation_euler','1.57079632679*(q-1)',{'q':'flip'},0)
def performance_light(l):
    drive(l,'energy',f'{float(l.energy)}*gain*level',{'gain':'main','level':'power'})
report(f'{len(show)} segments, {len(timeline)} cues')

