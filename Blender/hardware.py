"""Finishing details. Machinery and light fields follow the same timecode."""
def fit_hardware():
    liftparts=group('04.3   卷扬机、轴套与升降索',rig)
    ribs=group('05.1   模组锁扣与背舱',panels)
    under=group('02.2   四周台唇 · 网罩与信号桩',floor)
    helper=group('02.3   检修盖板与地面导光',floor)
    grey=mat('升降 | 钛灰铝',(.123,.139,.172),.79,.253)
    yellow=mat('升降 | 警戒色',(.761,.32,.036),.284,.294)
    cable=mat('线路 | 软胶黑',(.008,.011,.012),.156,.446)
    enamel=mat('电机 | 磨砂外壳',(.037,.042,.062),.456,.389)
    ringlight=timed('升降 | 接驳灯',(.4,.73,1.),3.1,True)
    intensity(ringlight,3.9)
    run('led_modules.py')
    build_cabinets(ribs,ringlight)
    # One dual-drum winch per vertical pair, pinned to the upper chord.
    drums=Geo();hoist=Geo();bridge=Geo()
    for side,(depth,length,count) in enumerate([(15.5,68,24),(34,31,11),(15.5,68,24),(34,31,11)]):
        a=side*pi/2;axis=V((cos(a),sin(a),0));normal=axis.cross(Z)
        for j in range(count):
            p=normal*depth+axis*((j+.5)*length/count-length*.5)
            b=p+Z*33.638
            drums.box(b+Z*.285,(1.701,.739,.161),enamel,a)
            drums.box(b+Z*.337,(1.77,.784,.099),metal,a)
            drums.tube(b-axis*.752,b+axis*.752,.11,grey,12)
            for s in [-1,1]:
                q=b+axis*(s*.46)
                drums.tube(q-axis*.221,q+axis*.221,.254,dark,16)
                for t in [-1,1]:
                    drums.tube(q+axis*.182*t,q+axis*.217*t,.309,metal,16)
                    drums.tube(q+axis*.218*t,q+axis*.226*t,.225,yellow,16)
                for t in range(6):
                    u=q+axis*(t-2.5)*.054
                    drums.tube(u-axis*.012,u+axis*.012,.267,grey,14)
                top=p+axis*s*.46+normal*.241
                # A single vertex group transform stretches both wire ropes together.
                hoist.tube(top,top-Z,.028,metal,6)
                hoist.tube(top-axis*.078,top-axis*.078-Z,.014,enamel,5)
                tp=top+Z*27.271
                bridge.tube(tp-Z*.105,tp+Z*.163,.061,grey,9)
                bridge.tube(tp+Z*.124,tp+Z*.162,.085,yellow,9)
                bridge.tube(tp-Z*.081,tp+Z*.08,.072,metal,10)
                bridge.tube(tp-Z*.047,p+Z*27.166,.044,grey,8)
                for x in [-.721,.721]:
                    drums.box(b+axis*x,(.046,.53,.624),plate,a)
                drums.box(b+axis*s*.92,(.184,.453,.438),dark,a)
                drums.box(b+axis*s*.92+normal*.236,(.115,.018,.046),ringlight,a)
            bridge.tube(p+Z*27.085,p+Z*27.253,.175,plate,16)
            bridge.tube(p+Z*27.212,p+Z*27.247,.189,metal,16)
            bridge.box(p+Z*27.118,(length/count-.014,.32,.093),dark,a)
            for x in [-1,1]:
                bridge.box(p+normal*.17+axis*x*1.18+Z*27.117,(.27,.028,.055),edge,a)
    drums.finish('70 组吊点 | 双卷筒绞车',liftparts)
    cable_object=hoist.finish('140 对钢索 | 随上幕缩放',liftparts,None,(0,0,33.61))
    drive(cable_object,'scale','max(.3,6.18-height-trim-split*.5)',{'height':'lift','trim':'z','split':'gap'},2)
    bridge.finish('环幕上沿 | 转动芯轴与平衡梁',liftparts,upper)
    # Telescoping splined shafts span the variable opening between the tiers.
    g=Geo()
    for o in list(panels.objects) + [p for p in panels.all_objects if p.parent==lower]:
        if o.parent!=lower:continue
        p=V((o.location.x,o.location.y,0))
        g.tube(p,p+Z,.067,metal,9)
    coupler=g.finish('70 根联接轴 | 跟随上下层间距',liftparts,lower,(0,0,19.49))
    drive(coupler,'scale','0.12+split',{'split':'gap'},2)
    # Louvered service grilles, replaceable LED strips and floor hatch fasteners.
    g=Geo()
    for i,(p,t,n) in enumerate(path(46.63,26.63,8.13,96)):
        theta=atan2(t.y,t.x)
        b=p+Z*.813
        g.box(b,(2.31,.177,.628),dark,theta)
        for k in range(7):
            g.box(b+n*.102+Z*(k-3)*.072,(2.146,.067,.019),grey if k in (0,6) else plate,theta)
        for s in (-1,1):
            g.box(b+n*.153+t*s*1.135,(.075,.113,.641),metal,theta)
            g.box(b+n*.114+t*s*.943+Z*.379,(.316,.034,.052),ringlight,theta)
            for h in [-.258,.255]:
                q=b+n*.199+t*s*1.135+Z*h;g.tube(q,q+n*.043,.031,ivory,6)
        g.box(p+Z*2.11,(2.615,.035,.087),line,theta)
        g.box(p+Z*2.188,(2.44,.033,.039),plate,theta)
    g.finish('散热百叶 · 锁紧螺母 · 台裙灯槽',under)
    g=Geo()
    for i,(p,t,n) in enumerate(path(43.55,23.55,7.4,112)):
        theta=atan2(t.y,t.x)
        b=p+Z*2.918
        g.box(b,(1.233,.542,.033),dark,theta)
        g.box(b+Z*.019,(1.158,.492,.018),plate,theta)
        for side in (-1,1):
            g.box(b+t*.329*side+Z*.029,(.216,.086,.006),rub,theta)
            g.box(b+t*.329*side+Z*.034,(.214,.023,.007),metal,theta)
            for h in (-.171,.171):
                q=b+t*.519*side+n*h+Z*.026
                g.tube(q,q+Z*.008,.029,grey,6)
    g.finish('112 组可开检修盖板',helper)
    # Fine concentric moiré under the suspended lion, including oppositely rotating
    # brass inlays. Rotation follows the score's integrated movement channel.
    for k,(r,count) in enumerate([(7.53,48),(8.115,48),(11.19,66),(13.68,96)]):
        g=Geo()
        for j in range(count):
            a=j*tau/count;u=V((cos(a),sin(a),0));v=Z.cross(u)
            for rad,ht in [(-.109,.041),(0,.086),(.117,.029)]:
                c=u*(r+rad)+Z*(2.924+k*.0011)
                g.box(c,(ht,tau*r/count*(.68 if j%4!=1 else .41),.039),[bronze,line,ringlight][1 if rad==0 else 0 if rad<0 else 2],a)
            if j%6==0:
                center=u*(r-.243)+Z*2.943
                g.poly([center-u*.089+v*.089,center-u*.089-v*.089,center+u*.109],ivory)
        ring=g.finish('地面动效 · 铜色分度刻环 %02d'%(k+1),helper)
        drive(ring,'rotation_euler',f'phase*{(-1)**k*(.031+.004*k)}',{'phase':'phase'},2)
    report('kinetic cables, service hatches, deck accents')
fit_hardware()

