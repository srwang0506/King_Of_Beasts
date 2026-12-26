# Physical floor, gantry and segmented lift.
g=Geo();slab(g,46.5,26.5,8,.05,2.55,dark)
slab(g,46.24,26.24,7.74,2.55,2.8,plate)
for h in (.31,1.85,2.37):trim(g,46.51,26.51,8,h,.035,metal)
trim(g,46.53,26.53,8,2.38,.035,line)
for p,t,n in path(46.5,26.5,8,144):
    ang=atan2(t.y,t.x);g.box(p+1.04*Z,(.085,.16,2),plate,ang)
for p,t,n in path(46.6,26.6,8,24):
    ang=atan2(t.y,t.x);g.box(p+1.36*Z,(1.83,.2,.95),rub,ang)
    g.box(p+.11*n+1.36*Z,(1.68,.02,.055),line,ang)
g.finish('裙台 · 支座 · 环形踢脚灯',floor)
g=Geo();slab(g,45.85,25.85,7.36,2.78,2.9,deck)
# Directional inlay, radial dial, panel seams and spring lines of the four lanes
for i in range(-22,23):
    l=25.5-max(0,abs(i)-19)*1.15
    g.box((2*i,0,2.905),(.035,l*2,.009),plate)
for i in range(-12,13):
    l=45.5-max(0,abs(i)-9)*1
    g.box((0,2*i,2.905),(l*2,.035,.009),plate)
for d in (.9,3.8,4.1,7.1):
    trim(g,45.85-d,25.85-d,max(.8,7.36-d*.72),2.925,.035,line if d!=3.8 else metal)
for r in (7.2,8.5,8.75,11.5,14.8,15.2,17.3):
    g.circle(0,0,2.925,r,.042,line if r!=11.5 else metal,128)
for i in range(120):
    a=i*tau/120;v=V((cos(a),sin(a),0))
    g.tube(v*15.28+Z*2.935,v*(16.95 if i%5==0 else 15.77)+Z*2.935,.038,line,5)
    if i%5==0:g.tube(v*9+Z*2.93,v*14.7+Z*2.93,.042,bronze)
for s in (-1,1):
    for y in (-4.1,4.1):
        for j in range(11):
            x=s*(17.5+2.28*j)
            g.box((x,y,2.933),(1.79,.085,.037),line)
    for x in [-40,40]:
        for i in range(7):g.box((x,s*(6.1+i*.48),2.94),(4,.16,.035),plate)
g.finish('地屏 · 拼缝 · 环道 · 放射刻度',floor)
g=Geo()
for sign in [-1,1]:
    for i in range(16):
        h=2.9/16*(16-i)
        g.box((sign*(46.66+i*.34),0,h/2),(.35,5.2,h),plate)
        g.box((sign*(46.8+i*.34),0,h),(.05,5.1,.021),line)
    for y in (-2.63,2.63):
        g.tube((sign*46.5,y,3.9),(sign*52,y,1.1),.046,metal)
        for i in range(5):
            a=V((sign*(46.5+i*1.37),y,3.9-.7*i));g.tube(a,a-Z*1.15,.043,metal)
g.finish('侧阶 · 扶手',floor)
g=Geo()
for x in [-38,-30,-22,-14,-7,0,7,14,22,30,38]:
    truss(g,(x,-21,34.88),(x,21,34.88),1.04,1.5,2.2,.089)
for y in [-21,-16,-11.7,-6,0,6,11.7,16,21]:
    a=38 if abs(y)>18 else 42
    truss(g,(-a,y,34.91),(a,y,34.91),1,1.74,2.43,.078)
for z in [34.03,34.21,35.74,35.95]:
    trim(g,44,24,7.85,z,.101,plate)
slab(g,43.7,23.7,7.55,35.68,35.78,dark)
for p,t,n in path(44,24,7.85,186):
    g.tube(p+Z*34.06,p+Z*35.95,.046,metal)
    g.tube(p-.65*t+Z*34.06,p+.65*t+Z*35.95,.039,metal)
for x in range(-36,37,4):
    g.box((x,0,35.84),(.14,46,.14),plate)
for z in (33.47,33.79):
    g.circle(0,0,z,13,.15,metal,128)
    g.circle(0,0,z,12.7,.046,edge,128)
for j in range(84):
    t=j*tau/84
    p=V((cos(t)*13,sin(t)*13,33.22))
    g.tube(p,p+.32*Z,.175,dark,10)
    g.tube(p-.04*Z,p,.142,pearl,10)
g.finish('圆角顶架 · 双向桁架与穹环',rig)
# Segmented LED walls. Hinge parents share animation across opposite leaves.
upper=obj('A | 上幕吊点组',None,panels)
lower=obj('B | 下幕吊点组',None,panels)

for ctrl,sense in [(upper,1),(lower,-1)]:
    drive(ctrl,'location',f'height+trim+({sense})*split*0.5',{'height':'lift','split':'gap','trim':'z'},2)
for band,par in enumerate([lower,upper]):
    for side,(length,depth,num,fac,direction) in enumerate([(68,15.5,24,1,'南'),(31,34,11,.454,'东'),(68,15.5,24,1,'北'),(31,34,11,.454,'西')]):
        rot=side*pi/2
        ax=V((cos(rot),sin(rot),0));normal=ax.cross(Z)
        bank=group('0%d  %s · %s'%(1+side,direction,'上层' if band else '下层'),panels)
        w=length/num
        h=7.5
        for j in range(num):
            pos=normal*depth+ax*((j+.5)*w-length*.5)+Z*(12.05+(band+.5)*h)
            side_name='长边' if num==24 else '短边'
            o=canvas('%s %s幕 | %02d'%(direction,'上' if band else '下',j+1),bank,par,pos,w-.018,7.48,-.144,mainm[(side_name,band)],j/num,(j+1)/num,band*.5,(band+1)*.5,3,6,band)
            animate_panel(o,side,band,j%4)
            g=Geo()
            g.box((0,.009,0),(w-.055,.29,7.49),rub)
            for xx in (-w/2+.11,0,w/2-.11):
                g.box((xx,.19,0),(.065,.12,7.4),metal)
            for zz in [-3.61,-1.84,0,1.84,3.61]:
                g.box((0,.247,zz),(w-.04,.104,.09),plate)
            g.tube((0,0,-3.85),(0,0,3.85),.116,plate,8)
            g.finish('转轴与背架 | '+o.name,bank,o)
report('rigging')
# Kinetic sculpture. All blade profiles and facial planes are meshes.
g=Geo()
for j,(r,z,h,m) in enumerate([(7.1,2.91,.21,dark),(6.78,3.12,.19,metal),(6.48,3.31,.2,plate),(6.14,3.51,.2,deck)]):
    g.tube((0,0,z),(0,0,z+h),r,m,96)
    g.circle(0,0,z+h-.045,r,.04,edge if j%2==0 else ivory,96)
for i in range(48):
    a=tau*i/48
    p=V((5.93*cos(a),5.93*sin(a),3.77))
    g.box(p,(.24,.13,.14),pearl,a)
g.finish('同心四级台阶 · 直径 14.2 m',lift)
lion=obj('LIFT | 中央雕塑总升降',None,lift)

drive(lion,'location','11.55*(max(reveal,pin)-1)',{'reveal':'lion','pin':'raise'},2)
head=obj('卧狐 | 雕塑原点',None,lift,lion,(0,0,8.22))
# Four freestanding relay towers, detailed support frames and illuminated lettering.
for sx in [-1,1]:
    for sy in [-1,1]:
        center=V((55.5*sx,32.5*sy,0))
        normal=V((sx*.71,sy*.71,0)).normalized()
        angle=atan2(normal.x,-normal.y)
        tr=obj('副屏 | '+('南' if sy<0 else '北')+('东' if sx>0 else '西'),None,banners,None,center)
        tr.rotation_euler[2]=angle
        g=Geo()
        g.box((0,0,.44),(13.5,6.8,.88),plate)
        g.box((0,0,10.8),(11.44,1.18,20.25),dark)
        for sign in [-1,1]:
            truss(g,(5.4*sign,1.08,.76),(5.4*sign,1.08,21.16),.76,.76,1.23,.07)
            g.tube((sign*5.4,3.1,.78),(sign*5.4,1.15,13),.137,metal)
            g.box((sign*5.61,-.72,11.14),(.113,.108,19.35),edge)
        for z in [1.15,7.78,13.82,20.42]:truss(g,(-5.18,1.08,z),(5.18,1.08,z),.78,.8,1.57,.059)
        for zz in (1.22,20.72):g.box((0,-.69,zz),(10.78,.08,.05),line)
        g.finish('竖屏机柜 · 后支撑',banners,tr)
        front=canvas("竖屏 | 独立近景",banners,tr,(0,0,10.97),10.87,19.31,-.687,sidepanel,nx=24,ny=32)
        back=obj('竖屏背面 | 内场回传',front.data,banners,tr,(0,1.67,10.97));back.rotation_euler[2]=pi
report('lion and relay screens')
# Stadium. Two semi-axes and three tiers keep the floor plan editable.
def bowl(a,d=0,h=0):return V(((96+d)*cos(a),(64+d)*sin(a),h))
def radial(a,d=0):return V((cos(a)/(96+d),sin(a)/(64+d),0)).normalized()
def skirt(g,rad,z,rad2,z2,m,n=200):
    for i in range(n):
        a=i*tau/n;b=(i+1)*tau/n
        g.quad(bowl(a,rad,z),bowl(b,rad,z),bowl(b,rad2,z2),bowl(a,rad2,z2),m)
def contour(g,d,z,r,m,n=200):g.ring([bowl(i*tau/n,d,z) for i in range(n)],r,m,5)
g=Geo();g.tube((0,0,-.55),(0,0,-.075),182,wall,180)
for h in [.32,1.02,1.09]:contour(g,-.7,h,.055,metal)
for i in range(332):
    p=bowl(i*tau/332,-.7);g.tube(p,p+Z*1.11,.042,metal)
skirt(g,-.08,-.1,-.08,2.26,wall)
g.finish('内场地坪与围栏',tier)
spots=[]
def place(p,n,seat=True):
    a=atan2(n.x,-n.y)
    spots.append((tuple(p),a+U(-.19,.19),U(.88,1.08),int(R()*10),seat))
NSEC=40
for level,(d,h,rows,step,dy) in enumerate([(0,2.25,19,.419,.86),(18.5,13.38,18,.48,.858),(36.55,25.07,16,.526,.86)]):
    g=Geo()
    for row in range(rows):
        d0=d+row*dy;zz=h+step*row
        skirt(g,d0,zz-step,d0,zz,wall,240)
        skirt(g,d0,zz,d0+dy,zz,route,240)
        for i in range(NSEC):
            a=tau*(i+.5)/NSEC;span=tau/NSEC
            length=span*V((-(96+d0)*sin(a),(64+d0)*cos(a))).length
            count=int((length-1.75)/.573)
            for j in range(count):
                if 3<=row<=6 and abs(j-(count-1)*.5)<3.7:continue
                t=a+(j-(count-1)*.5)*span*.567/length
                n=-radial(t,d0);place(bowl(t,d0+.47,zz)+V((U(-.05,.05),U(-.04,.04),0)),n)
            aa=i*tau/NSEC
            p=bowl(aa,d0+.12,zz+.019)
            n=radial(aa,d0)
            g.box(p,(1.28,.11,.041),warm if row%4==0 else wall,atan2(n.x,-n.y))
    outer=d+rows*dy;top=h+step*(rows-1)
    skirt(g,outer,top,outer+2.17,top,wall)
    skirt(g,outer+2.13,top,outer+2.13,top+3.08,night)
    skirt(g,outer+.15,top+2.8,outer+2.25,top+2.8,wall)
    for z,r,m in [(h-.12,.062,cool),(h+.79,.043,metal),(top+2.72,.092,warm),(top+2.89,.14,wall)]:
        contour(g,d-.16 if z<=h+1 else outer+.19,z,r,m)
    for i in range(NSEC):
        a=(i+.5)*tau/NSEC;pos=bowl(a,d+2.7,h+3*step)
        n=radial(a,d);theta=atan2(n.x,-n.y)+pi;ax=V((cos(theta),sin(theta),0))
        g.box(pos+n*.91+1.18*Z,(4.19,2.34,2.38),wall,theta)
        g.box(pos-n*.28+1.03*Z,(3.49,.063,2.08),rub,theta)
        g.box(pos-n*.31+Z*2.18,(.66,.11,.19),safety,theta)
        for q in [-1,1]:
            g.box(pos-n*.341+ax*1.57*q+1*Z,(.086,.11,1.93),warm,theta)
        for j in range(6):
            b=(i+j/6)*tau/NSEC
            g.box(bowl(b,outer+.33,top+1.36),(.25,.6,2.72),wall,theta)
            g.tube(bowl(b,d-.15,h-.1),bowl(b,d-.15,h+.86),.045,metal)
            if j%2==0:g.box(bowl(b,outer+2,top+1.65),(2.21,.19,.16),cool,theta)
    g.finish(['一层 · 19 排','二层 · 18 排','三层 · 16 排'][level]+' | 40 区',tier)
g=Geo()
def roofp(t,k):
    return bowl(t,53-22*k,38.3+3.2*k+2.4*sin(pi*k)+2.2*cos(2*t)+.32*cos(80*t))
for i in range(320):
    a=i*tau/320;b=(i+1)*tau/320
    for j in range(5):
        g.quad(roofp(a,j/5),roofp(b,j/5),roofp(b,(j+1)/5),roofp(a,(j+1)/5),roofmat if i%4<3 else wall)
    if i%4==0:
        p=roofp(a,0);q=roofp(a,1)
        g.tube(bowl(a,53,0),p,.39,wall,9)
        g.tube(p,q,.245,metal,7)
        g.tube(p-3.55*Z,q,.19,metal,7)
        for j in range(5):
            g.tube(roofp(a,j/5),roofp(a,(j+1)/5),.175,metal,6)
            g.tube(roofp(a,j/5),p.lerp(q,j/5),.12,metal)
        g.box(q-Z*.34,(1.19,.6,.19),cool,a+pi/2)
    g.tube(roofp(a,1),roofp(b,1),.185,metal,7)
    g.tube(roofp(a,1)-.15*Z,roofp(b,1)-.15*Z,.052,cool,5)
skirt(g,53.2,-.4,53.2,35.83,plate)
for h in [2,12,24,34.9]:contour(g,53.4,h,.16,metal)
g.finish('环形挑篷 · 80 榀拱肋与外墙',tier)
# Inner block seating, sight lines and security lanes
g=Geo()
def rail(a,b):
    a=V(a);b=V(b)
    for z in [.22,1.08]:g.tube(a+Z*z,b+Z*z,.037,metal)
    n=max(1,round((a-b).length/2.1))
    for j in range(n+1):p=a.lerp(b,j/n);g.tube(p,p+Z*1.1,.04,metal)
for sy in [-1,1]:
    for sx in [-1,1]:
        for blk in range(2):
            x0=2.5+blk*23.5;x1=x0+21.8
            y0=31.35;y1=52.25-blk*2.2
            for k in range(3):
                rail((sx*x0,sy*(y0 if k<2 else y1),0),(sx*(x0 if k==0 else x1),sy*(y1 if k==0 or k==2 else y0),0))
            rail((sx*x1,sy*y0,0),(sx*x1,sy*y1,0))
            for row in range(int((y1-y0-1)/.89)):
                y=(y0+.66+row*.89)*sy
                if row==12:continue
                for j in range(36):
                    x=(x0+.72+.58*j)*sx
                    if (x/92)**2+(y/62.4)**2>.98:continue
                    place(V((x+U(-.04,.04),y,0)),V((-x*.46,-y,0)).normalized())
        for row in range(30):
            x=sx*(55+row*.907)
            if row in (12,13):continue
            for j in range(37):
                y=sy*(2.68+j*.59)
                if abs(x)>78 and abs(y)<9.9:continue
                place(V((x,y+U(-.05,.05),0)),V((-x,-y,0)).normalized())
        for yy in (2.1,24.7):rail((54*sx,yy*sy,0),(82.9*sx,yy*sy,0))
        for xx in (54,82.9):rail((xx*sx,2.1*sy,0),(xx*sx,24.7*sy,0))
for sy in [-1,1]:
    for x in [-12,12]:
        g.box((x,sy*56.6,.64),(8.6,5.26,1.28),dark)
        g.box((x,sy*56.35,2.24),(7.3,1.68,.23),plate)
        for j in range(-3,4):
            g.box((x+j,sy*56.73,2.69),(.85,.13,.55),cool)
            g.box((x+j,sy*56.81,2.69),(.86,.12,.59),dark)
        for dx in [-3.87,3.87]:
            for y in [-2.32,2.32]:g.tube((x+dx,sy*56.6+y,1.27),(x+dx,sy*56.6+y,4.63),.086,metal)
        g.box((x,sy*56.6,4.62),(8.48,5.08,.19),plate)
g.finish('内场分区 · 隔离栏与 FOH 控制台',tier)

report(f'{len(spots)} empty seats')
library=D.collections.new('场馆构件 · 座椅与点灯');library.use_fake_user=True
seatmat=mat('座椅 · 玄青喷塑',(.018,.032,.075),.247,.475)
for j in range(10):
    g=Geo()
    g.box((0,.002,.421),(.428,.402,.07),seatmat)
    g.box((0,.201,.671),(.423,.083,.538),seatmat)
    g.box((0,.181,.899),(.438,.101,.077),plate)
    for s in [-1,1]:
        g.tube((s*.148,.058,0),(s*.148,.048,.424),.035,metal,5)
        g.box((s*.148,.058,.029),(.11,.142,.034),plate)
    if j<9:
        bulb=timed(f'看台 · 微光 {j+1:02d}',(.23,.48,1),1,j in (1,5,7))
        drive(bulb.node_tree.nodes['Surface'].inputs[1],'default_value',f'gain*(0.17+amp)*({1.2+j*.13:.2f}+0.92*sin(phase*2.1+{j*2.22:.3f}))',{'gain':'sea','amp':'power','phase':'phase'})
        xx=sin(j*1.78)*.15;z=.96+.17*(.5+.5*sin(j*2.59))
        g.tube((xx,.159,.92),(xx,.159,z),.018,plate,5)
        g.tube((xx,.159,z),(xx+.029*sin(j),.159,z+.086+.044*cos(j*1.59)),.026 if j%3 else .034,bulb,6)
    template=g.finish('空座与座灯 %02d'%j,library)
    xyz=[];angle=[];scale=[]
    for pos,a,s,kind,seated in spots:
        if kind==j:xyz.append(pos);angle.extend([0.,0.,a]);scale.extend([s,s,s*U(.88,1.12)])
    me=D.meshes.new('席位 %02d'%j);me.from_pydata(xyz,[],[])
    for attr,vals in [('朝向',angle),('比例',scale)]:
        me.attributes.new(attr,'FLOAT_VECTOR','POINT').data.foreach_set('vector',vals)
    o=obj('看台与内场 %02d  /  %d 席'%(j+1,len(xyz)),me,crowd)
    ng=D.node_groups.new('席位实例 %02d'%j,'GeometryNodeTree')
    for side in ['INPUT','OUTPUT']:ng.interface.new_socket(name='Geometry',in_out=side,socket_type='NodeSocketGeometry')
    inp=addnode(ng,'NodeGroupInput',-540,300);res=addnode(ng,'NodeGroupOutput',240,200)
    use=addnode(ng,'GeometryNodeInstanceOnPoints',-36,200)
    ref=addnode(ng,'GeometryNodeObjectInfo',-530,60);ref.inputs['Object'].default_value=template
    ng.links.new(inp.outputs[0],use.inputs['Points']);ng.links.new(ref.outputs['Geometry'],use.inputs['Instance'])
    for q,(attr,k) in enumerate([('朝向','Rotation'),('比例','Scale')]):
        a=addnode(ng,'GeometryNodeInputNamedAttribute',-333,-170-q*168);a.data_type='FLOAT_VECTOR';a.inputs['Name'].default_value=attr
        ng.links.new(a.outputs[0],use.inputs[k])
    ng.links.new(use.outputs[0],res.inputs[0]);o.modifiers.new('座灯分布','NODES').node_group=ng
# Dark, windowed skyline outside the stadium
g=Geo()
wins=[mat('天际线 窗 %d'%i,v,glow=.097) for i,v in enumerate([(.73,.69,.58),(.23,.48,.78),(.28,.34,.44)])]
for i in range(84):
    a=tau*i/84;d=U(217,324);h=U(23,78)*(1.3 if i%11==0 else 1)
    p=V((d*cos(a),d*sin(a),0));ax=V((sin(a),-cos(a),0));normal=V((-cos(a),-sin(a),0))
    w=U(11,23);theta=a+pi/2
    g.box(p+Z*h/2,(w,15,h),night,theta)
    g.box(p+Z*h,(w*.63,11,3.72),plate,theta)
    if i%3==0:
        g.box(p+Z*(h+1.98),(.55,.55,.65),red)
        g.box(p+Z*(h-.38)+normal*7.57,(w,.08,.37),cool,theta)
    for l in range(8,int(h/3.35)):
        for x in range(6):
            if R()<.39:g.box(p+normal*7.56+ax*((x-2.5)*w/6)+Z*(l*3.35),(w/13.8,.09,.68),random.choice(wins),theta)
g.finish('远景 · 城市楼群与航空灯',city)
report('bowl')
# A long articulated strip pitches out of the floor. Duplicate rails are modeled in the deck.
hinge=obj('64 × 5 m | 翻转轴',None,floor,None,(0,-16.55,3.05))
fl=canvas('64 × 5 m | 地屏播出面',floor,hinge,(0,0,2.5),64,5,-.013,flipmat,nx=96,ny=10)
g=Geo()
for j in range(32):
    g.box((2*j-31,.09,2.5),(1.985,.176,4.99),dark)
    for dx in [-.9,.9]:g.box((2*j-31+dx,.211,2.5),(.065,.08,4.86),metal)
    for z in [.13,2.48,4.87]:g.box((2*j-31,.211,z),(1.96,.083,.061),plate)
g.finish('翻屏 | 32 联动单元',floor,hinge)

flip_gate(hinge)
for h,name in [(1,'东'),(2,'北'),(3,'西')]:
    parent=obj(name+' 翻屏总轴',None,floor,None,((34.82,0,3.05),(0,16.55,3.05),(-34.82,0,3.05))[h-1])
    parent.rotation_euler[2]=h*pi/2
    if h%2:parent.scale.x=24.9/64
    for ref in list(hinge.children):
        other=obj(name+' | '+ref.name,ref.data,floor,parent,ref.location)
    flip_gate(parent)
# Wild grass belt around the matte stage skirt
grass=[mat('野草 %d'%j,v,0,.78) for j,v in enumerate([(.043,.084,.022),(.12,.163,.041),(.231,.195,.075)])]
g=Geo()
for p,t,n in path(47.18,27.18,8.7,1350):
    if abs(p.y)<3.1:continue
    g.box(p,(.25,1.28,.26),grass[0],atan2(t.y,t.x))
    for j in range(23):
        c=p+t*U(-.13,.13)+n*U(-.61,.61)+Z*.1
        tip=c+n*U(-.21,.21)+t*U(-.16,.16)+Z*U(.16,.62)
        g.poly((c-.027*t,c+.027*t,tip),random.choice(grass))
g.finish('台缘 · 自然草带',floor)
def light(n,typ,loc,aim,c,power,radius,angle=50,timedcolor=None):
    l=D.lights.new(n,typ);l.energy=power*.137;l.color=c
    o=obj(n,l,wash,None,loc)
    if aim:o.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler()
    if typ=='AREA':l.shape='DISK';l.size=radius
    elif typ=='SUN':l.angle=.25
    else:
        l.shadow_soft_size=radius
        if typ=='SPOT':l.spot_size=radians(angle);l.spot_blend=.7
    if timedcolor:
        patch_rgb(l,'color',timedcolor==secondary)
    return o
light('天光 · 冷月','SUN',(34,-49,100),(0,0,0),(.55,.66,1),.43,.15)
for sx in (-1,1):
    for sy in (-1,1):
        light('顶侧染色','AREA',(sx*32,sy*18,32.8),(sx*24,sy*21,1),(.16,.3,1),16900,9,timedcolor=rgb)
        light('交叉主光','SPOT',(sx*17,sy*18,31.5),(0,0,5),(1,.82,.57),47000,.51,27)
        light('反打 · 穹顶','AREA',(sx*19,sy*22,4.6),(sx*21,sy*19,35),(.2,.6,1),15000,7,timedcolor=rgb)
        light('短边洗墙','AREA',(sx*44,sy*12,13),(sx*85,sy*39,2),(.21,.6,1),25500,10,timedcolor=rgb)
        light('金属轮廓','AREA',(sx*9,sy*7,11),(0,0,7),(1,.7,.38),2500,3.2)
for i in range(12):
    a=tau*i/12;p=bowl(a,27,34)
    light('看台 · 氛围排灯','AREA',p,bowl(a,6,2),(.22,.3,.9),7900,10,timedcolor=rgb)
for sy in [-1,1]:
    for x in [-36,-18,0,18,36]:
        light('内场 · 侧光','AREA',(x,sy*24.61,5.4),(x*1.36,sy*54,2),(.6,.5,1),5800,6,timedcolor=rgb)
        light('镜面反射','AREA',(x,sy*14,11.65),(x*.84,sy*14,0),(.23,.66,1),4200,6,timedcolor=secondary)
# Gradient night sky
w=D.worlds.new('夜场 · 蓝调');w.use_nodes=True;sc.world=w
bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.012,.019,.043,1);bg.inputs[1].default_value=.25
report('fixtures')
# Soft edge analytic shafts with animated swept profiles, no external caches.
run('atmosphere.py')
# Cameras and compositor. Two-to-one master.
def camera(n,location,aim,lens):
    d=D.cameras.new(n);d.lens=lens;d.clip_start=.2;d.clip_end=1200
    o=obj(n,d,cams,None,location);o.rotation_euler=(V(aim)-V(location)).to_track_quat('-Z','Y').to_euler()
    return o
angles=[
camera('01 · 南看台 / 正面',(0,-88.5,17.5),(0,0,17.8),26.7),
camera('02 · 西南 / 斜看台',(-48,-72,14.4),(-2,-2,16.75),20.6),
camera('03 · 俯瞰全场',(65,-114,126),(0,0,8),18.6),
camera('04 · 内场 / 近台视角',(-2,-43,2.7),(0,0,16.9),17),
camera('05 · 东台 / 短边',(107,-9,16.7),(0,0,18.5),29),
camera('06 · 中央雕塑 / 近景',(4.75,-14.38,7.1),(0,0,8.26),23),
camera('07 · 北面 / 全景',(13,93,33),(0,0,12),26),
camera('08 · 吊点 / 平面图',(0,0,235),(0,0,0),30),
camera('09 · 四角屏 / 西南侧',(-75,-68,17),(-22,-12,14),21.35),
camera('10 · 前区 / 仰望',(0,-74,9.8),(0,0,18.2),18.9)]
angles[0].data.clip_start=15
angles[1].data.clip_start=18
angles[6].data.clip_start=8
angles[8].data.clip_start=14
sc.camera=angles[1]
sc.render.use_compositing=True
nt=D.node_groups.new('后期 | 低照度灯晕','CompositorNodeTree')
sc.compositing_node_group=nt
nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=addnode(nt,'CompositorNodeRLayers',-310,0)
gl=addnode(nt,'CompositorNodeGlare',0,0)
gl.inputs['Type'].default_value='Fog Glow';gl.inputs['Quality'].default_value='High'
gl.inputs['Threshold'].default_value=.96;gl.inputs['Strength'].default_value=1.16;gl.inputs['Size'].default_value=.72
final=addnode(nt,'NodeGroupOutput',320,0)
nt.links.new(rl.outputs['Image'],gl.inputs['Image']);nt.links.new(gl.outputs['Image'],final.inputs[0])
# Roof service spine, inspection gantries, crane races and diagonal bracing above the deck
g=Geo()
for y in (-21,-15.5,-11.7,0,11.7,15.5,21):
    a=37 if abs(y)>16 else 41.75
    g.box((0,y,36.01),(2*a,1.1,.135),plate)
    for ds in (-.52,.52):
        g.tube((-a,y+ds,36.28),(a,y+ds,36.28),.053,metal,6)
        for j in range(-36,37,6):
            g.box((j,y+ds,36.19),(.19,.13,.38),metal)
            if ds>0:g.box((j,y,36.22),(.22,.12,.12),warm if j%12 else red)
for i in range(-4,5):
    for y in range(-2,2):
        a=i*8.6;d=y*10.5
        for ex in (-1,1):
            g.tube((a-4.25,d+5.25+ex*5.2,36),(a+4.25,d+5.25-ex*5.2,36),.099,metal)
        g.box((a,d+5.25,35.95),(.31,10.5,.16),metal)
for sx in (-1,1):
    for sy in (-1,1):
        x=29.4*sx;y=11.7*sy
        g.box((x,y,36.28),(3.6,3.6,.46),plate)
        for n in range(5):
            g.box((x+n*.52-1.04,y,36.68),(.39,2.29,.54),dark)
            g.tube((x+n*.52-1.04,y-1.1,36.95),(x+n*.52-1.04,y+1.1,36.95),.081,metal)
        g.box((x,y,36.99),(.16,.16,.14),red)
g.finish('维护步道 · 卷扬机组 · 水平斜撑',rig)
band=group('02.1   乐队 · 乐器与话筒',floor)
light('台口追光','SPOT',(-3,-23,32),(0,-21.36,3.1),(.95,.93,.91),202000,.21,8)

for j,m in enumerate([ray1,ray2]):
    nt=m.node_tree;surf=nt.nodes['Surface']
    start=surf.inputs[1].links[0].from_socket
    mul=addnode(nt,'ShaderNodeMath',-128,-139);mul.operation='MULTIPLY';nt.links.new(start,mul.inputs[0]);nt.links.new(mul.outputs[0],surf.inputs[1])
    drive(mul.inputs[1],'default_value',f'gain*amp*level*({.84 if j==0 else .614}+0.124*sin(phi*2.7+{j*2.2}))*(1.-quiet*.94)',{'gain':'main','amp':'beam','level':'power','phi':'phase','quiet':'灯型_hush'})
for ss in [-1,1]:light('检修步道 · 轮廓光','AREA',(ss*23,-8,49),(ss*21,0,36),(.41,.54,.75),3500,14)
report('cameras')
