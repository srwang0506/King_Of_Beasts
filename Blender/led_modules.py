"""Modular LED cabinets and geared hinge mechanics. Dimensions in metres.
Shared linked geometry at every leaf. Placement is inherited from its two-axis rig.
"""
def build_cabinets(collection, pilot):
    prototypes=D.collections.new('机械库 | 快锁、压铸背箱与减速芯轴');prototypes.use_fake_user=True
    ink=mat('背箱 | 深蓝粉末漆',(.027,.037,.054),.36,.36)
    rib=mat('背箱 | 铝合金散热骨',(.073,.096,.119),.68,.317)
    anod=mat('背箱 | 氧化银铝',(.35,.402,.488),.8,.285)
    chrome=mat('背箱 | 缎面钢',(.63,.685,.714),.892,.227)
    resin=mat('背箱 | 聚合物接头',(.012,.017,.023),.03,.41)
    socket=mat('背箱 | 接缝与套管',(.0035,.004,.005),.034,.652)
    braid=mat('背箱 | 编织线',(.012,.019,.026),.026,.426)
    cable2=mat('背箱 | 信号跳线',(.012,.058,.112),.068,.418)
    latch=mat('背箱 | 琥珀快脱锁',(.84,.214,.017),.459,.276)
    blue=mat('背箱 | 蓝色防呆套',(.012,.163,.54),.24,.274)
    amber=mat('背箱 | 琥珀状态灯',(1.,.326,.009),glow=1.38)
    green=mat('背箱 | 链路状态灯',(.026,.765,.194),glow=1.17)
    label=mat('背箱 | 设备铭牌',(.429,.459,.502),.25,.45)
    for m,k in [(ink,.074),(rib,.089),(anod,.075),(chrome,.058),(resin,.096),(braid,.108),(latch,.083),(blue,.118),(cable2,.081),(label,.082)]:
        n=m.node_tree.nodes['Surface'];n.inputs['Emission Color'].default_value=m.diffuse_color
        n.inputs['Emission Strength'].default_value=k;m.cycles.emission_sampling='NONE'
    # Ribs, return flanges, the folded handle, lock cams and socket bodies have real relief.
    def box(g,p,w,h,d,m,r=.012,e=.0025):
        g.rb(p,(w,h,d),m,r,e,X,-Z,2)
    def terminal(g,p,shroud,m,side):
        g.lathe(p,Y,[(0,.041),(.007,.041),(.009,.036),(.016,.036),(.021,.029),(.036,.029),(.039,.033),(.053,.033),(.055,.026),(.093,.024),(.097,.022),(.102,.022),(.104,.017),(.139,.015),(.141,.012)],
          [chrome,anod,socket,chrome,shroud,shroud,resin,chrome,resin,resin,shroud,resin,braid,m],18,True)
        for j in range(8):
            a=j*pi*.25;v=cos(a)*X+sin(a)*Z
            g.tube(p+v*.024+Y*.059,p+v*.022+Y*.089,.0024,rib,5)
        for j in range(3):g.ring2(p,Y,.112+j*.009,.016-j*.00048,.0016,resin,12)
        g.rb(p+Y*.068+Z*.027,(.016,.046,.008),shroud,.004,.001,steps=2)
        g.wire([p+Y*.136,p+Y*.174-.007*Z,p+Y*.208+side*.036*X-Z*.096,
                p+Y*.175+side*.119*X-Z*.222,p+Y*.103+side*.223*X-Z*.297,
                p+Y*.080+side*.284*X-Z*.337,p+Y*.032+side*.317*X-Z*.446,
                p-Y*.071+side*.325*X-Z*.529],.0115 if m==braid else .0097,m,9,5)
    def lock(g,p,x):
        box(g,p,.108,.182,.044,ink,.019,.004)
        box(g,p+Y*.028,.088,.158,.018,anod,.014,.003)
        box(g,p+Y*.039,.064,.135,.013,resin)
        a=p+Z*.034+Y*.054
        g.lathe(a,Y,[(-.012,.028),(.006,.03),(.012,.024),(.019,.024),(.024,.018)],
                [chrome,anod,latch,anod],20,True)
        g.screw(a+Y*.024,Y,.012)
        box(g,p+Y*.072-Z*.026,.035,.089,.018,latch,.013,.003)
        box(g,p+Y*.082-Z*.027,.015,.045,.003,resin,.003,.0008)
        v=p+X*(x*.022)+Z*.044
        g.wire([v+Y*.029,v+X*(x*.044)+Y*.041,v+X*(x*.068)+Y*.025,
                v+X*(x*.068)+Y*.025-Z*.051,v+X*(x*.047)+Y*.041-Z*.064,v+Y*.039-Z*.061],.006,chrome,7,3)
        for s in (-1,1):g.screw(p+X*s*.029+Z*.066+Y*.037,Y,.008)
    def cooling(g,p):
        # A solid fan hub, seven pitched blades, wire guard and captive screws.
        box(g,p,.173,.173,.015,socket,.025,.002)
        g.ring2(p,Y,.011,.079,.005,rib,28)
        for j in range(7):
            a=j*tau/7;d=cos(a)*X+sin(a)*Z;t=-sin(a)*X+cos(a)*Z
            g.poly([p+d*.021+t*.004+Y*.014,p+d*.061-t*.023+Y*.012,p+d*.072-t*.013+Y*.013,
                    p+d*.062+t*.021+Y*.02,p+d*.023+t*.018+Y*.018],rib)
        g.tube(p+Y*.011,p+Y*.023,.028,ink,18)
        g.tube(p+Y*.023,p+Y*.025,.013,anod,14)
        for j in range(5):g.ring2(p,Y,.029,.021+j*.0134,.00155,anod,24)
        for j in (-1,1):
            g.wire([p-.071*X-Z*(j*.071)+Y*.013,p-.048*X-Z*(j*.048)+Y*.033,p+.048*X+Z*(j*.048)+Y*.033,p+.071*X+Z*(j*.071)+Y*.013],.00235,anod,6,3)
            for k in (-1,1):g.screw(p+.071*X*j+.071*Z*k+Y*.011,Y,.0085)
    def module():
        g=HardwareGeo()
        box(g,(0,.193,0),1.127,1.418,.065,ink,.041,.006)
        box(g,(0,.226,0),1.101,1.384,.019,resin,.032,.004)
        for s in (-1,1):
            # A pair of machined perimeter extrusions with a machined T slot.
            for x,w,y,d,m in [(.543,.072,.263,.086,rib),(.546,.015,.307,.003,ink),(.56,.009,.308,.004,anod),(.499,.023,.252,.051,rib)]:
                box(g,(x*s,y,0),w,1.399,d,m,.007,.0015)
            for z,w,h,m in [(.686,1.039,.054,rib),(.656,.978,.012,anod),(.462,.974,.039,rib),(.015,.991,.021,rib)]:
                box(g,(0,.265,s*z),w,h,.046,m,.006,.002)
            for t in (-1,1):
                q=X*s*.429+Z*t*.569
                box(g,q+Y*.262,.152,.14,.063,rib,.029,.004)
                g.tube(q+Y*.295,q+Y*.30,.049,resin,20)
                g.ring2(q,Y,.3,.036,.006,anod,16)
                g.screw(q+Y*.3,Y,.021)
                lock(g,X*(s*.512)+Z*(t*.318)+Y*.307,s)
                for j in range(4):
                    g.screw(X*(s*.541)+Y*.307+Z*t*(.067+.181*j),Y,.0096)
                c=X*(s*.325)+Z*(t*.20)
                for j in range(7):
                    box(g,c+Y*.253+Z*(j-3)*.041,.305,.017,.047,rib,.005,.001)
                # Rail stiffeners have triangular gussets.
                for end in (-1,1):
                    v=V((.477*s,.251,t*(.204+end*.144)))
                    g.poly([v,v-X*.097*s+Y*.032,v+Z*.084*t*end],rib)
            # Fold-down carry grips and their pinned pivots
            p=X*(s*.303)+Y*.294
            for t in (-1,1):
                q=p+Z*(t*.159)
                box(g,q,.074,.068,.046,anod)
                g.screw(q+Y*.023,Y,.012)
            g.wire([p+Z*.157,p+Z*.152+Y*.048,p+Z*.112+Y*.088,p-Z*.112+Y*.088,p-Z*.152+Y*.048,p-Z*.157],.014,anod,8,5)
            g.lathe(p+Y*.088,Z,[(-.109,.016),(-.098,.023),(.098,.023),(.109,.016)],resin,14,True)
            for j in range(-3,4):g.ring2(p+Y*.088,Z,j*.025,.023,.0012,ink,12)
        box(g,(0,.301,0),.424,1.114,.133,rib,.042,.006)
        box(g,(0,.372,0),.397,1.082,.028,ink,.034,.005)
        box(g,(0,.389,0),.372,1.048,.014,rib,.027,.003)
        box(g,(0,.397,0),.354,1.023,.012,ink,.026,.003)
        for s in (-1,1):
            for z in [-.492,-.234,.016,.248,.488]:g.screw((s*.183,.39,z),Y,.0093)
            cooling(g,V((s*.09,.403,.344)))
            for j in range(9):box(g,(s*.088,.405,-.325-j*.018),.13,.009,.006,socket,.003,.001)
            lid=V((s*.086,.402,-.125))
            box(g,lid,.126,.132,.015,resin,.012,.003)
            for k in (-1,1):
                for t in (-1,1):g.screw(lid+.047*X*t+Z*k*.048+Y*.008,Y,.006)
            terminal(g,lid+.009*Y,latch if s<0 else blue,braid if s<0 else cable2,s)
            # Returned leads terminate in a captive gland on the bottom tray.
            gland=V((s*.411,.286,-.654))
            box(g,gland,.133,.093,.038,ink,.009,.003)
            g.lathe(gland,Y,[(.018,.036),(.029,.037),(.034,.032),(.054,.029),(.063,.022)],
                    [anod,chrome,resin,resin],12,True)
            g.ring2(gland,Y,.048,.028,.003,latch if s<0 else blue,14)
            for ex in (-1,1):g.screw(gland+X*ex*.052+Y*.019,Y,.0075)
            box(g,lid+Z*.1+Y*.005,.114,.017,.004,latch if s<0 else blue,.002,.0005)
        box(g,(0,.404,.134),.306,.166,.015,socket,.014,.003)
        box(g,(.045,.412,.146),.172,.074,.004,label,.002,.0005)
        for j,size in enumerate([.129,.139,.074,.099]):
            g.box((.043+.5*(.13-size),.416,.168-.014*j),(size,.001,.005),ink)
        for k in range(4):
            for j in range(3):
                g.tube((-.125+.019*j,.412,.179-.023*k),(-.125+.019*j,.418,.179-.023*k),.005,[green,amber,pilot,ink][(j+k)%4],8)
        for k in range(16):
            x=-.126+.017*k;g.box((x,.414,.078),(.003+.0015*(k%4),.004,.024),anod)
        return g.finishHW('背箱 | 压铸散热骨 · 保险锁 · 风机 · 尾插',prototypes)

    def spine():
        g=HardwareGeo()
        box(g,(0,.192,0),.219,7.36,.136,ink,.016,.003)
        for s in (-1,1):
            g.tube((s*.084,.299,-3.64),(s*.084,.299,3.64),.026,anod,12)
            g.tube((s*.127,.164,-3.69),(s*.127,.164,3.69),.013,braid,9)
            for x in [1.321,1.349,1.373]:
                box(g,(s*x,.187,0),.022,7.38,.135,anod if x==1.349 else rib,.005,.001)
            for j in range(-2,3):
                z=j*1.457
                a=X*s*1.263+Z*(z-.647)+Y*.261
                for k in [-1,1]:
                    g.wire([a-X*s*.155+Y*.067+Z*.004*k,a-X*s*.077+Y*.058+Z*.073*k,a-X*s*.012+Y*.022+Z*.053*k,a+Z*.043*k,a+.029*X*s-.028*Y],.009,braid,7,4)
                box(g,a,.041,.218,.039,rib)
                for k in [-1,1]:g.screw(a+Z*(k*.079)+Y*.019,Y,.008)
        g.lathe((0,.313,0),Z,[(-3.61,.049),(3.61,.049)],rib,18)
        for j in range(-2,3):
            q=V((0,.313,1.457*j))
            g.lathe(q,Z,[(-.108,.05),(-.091,.067),(-.062,.067),(-.059,.053),(.059,.053),(.062,.067),(.091,.067),(.108,.05)],
              [anod,chrome,resin,rib,resin,chrome,anod],18)
            for x in [-1,1]:
                box(g,q+X*x*.088,.078,.193,.093,ink,.01,.002)
                for z in [-1,1]:g.screw(q+X*x*.091+Z*z*.062+Y*.047,Y,.011)
        for s in (-1,1):
            q=Z*(s*3.526);axis=Z*s
            g.lathe(q,axis,[(-.198,.126),(-.163,.147),(-.069,.147),(-.062,.164),(-.049,.164),(-.029,.212),(.009,.212),(.013,.175),(.061,.175),(.064,.189),(.088,.189),(.101,.131),(.119,.103),(.219,.103)],
              [rib,ink,chrome,latch,ink,anod,resin,rib,resin,anod,chrome,rib,anod],36,True)
            for j in range(12):
                v=X*cos(j*tau/12)+Y*sin(j*tau/12)
                g.screw(q+v*.192+axis*.009,axis,.013)
                g.tube(q+v*.145-axis*.149,q+v*.145-axis*.07,.008,rib,7)
            # Compact bevel gearbox, finned servo, encoder cap and chained safety eye.
            c=q+Y*.223-Z*s*.089
            box(g,c,.227,.282,.22,rib,.028,.006)
            g.lathe(c,Y,[(.088,.118),(.114,.134),(.128,.134),(.135,.106),(.261,.106),(.274,.109),(.298,.109),(.305,.079),(.336,.072),(.338,.052)],
              [anod,anod,resin,ink,anod,ink,rib,anod,socket],24,True)
            for j in range(16):
                v=X*cos(j*tau/16)+Z*sin(j*tau/16)
                g.tube(c+v*.107+Y*.132,c+v*.107+Y*.259,.0076,rib,6)
                if j%2==0:g.screw(c+v*.119+Y*.128,Y,.009)
            g.tube(c+Y*.338,c+Y*.341,.023,amber,18)
            g.ring2(c+X*.174,Y,.087,.048,.012,chrome,24)
            g.wire([c+X*.083+Y*.272,c+X*.162+Y*.306,c+X*.249+Y*.284-Z*s*.075,
                    c+X*.23+Y*.142-Z*s*.203,c+X*.114+Y*.067-Z*s*.267],.013,braid,10,6)
        return g.finishHW('芯轴 | 剖分套 · 减速器 · 伺服电机与编码盖',prototypes)
    unit=module();shaft=spine()
    frames=D.collections.new('叶片套件 | 十箱、双端减速与电源桥架');frames.use_fake_user=True
    obj('背架 | 芯轴总成',shaft.data,frames)
    for i in range(5):
        for k in (-1,1):
            obj('箱体 | '+str(i*2+1+int(k>0)).zfill(2),unit.data,frames,None,(k*.713,0,(i-2)*1.457))
    obs=[o for o in list(panels.all_objects) if o.get('屏组') in ('长边','短边')]
    for o in obs:
        shell=obj('驱动背舱 | '+o.name,None,collection,o)
        shell.instance_type='COLLECTION';shell.instance_collection=frames;shell.empty_display_size=.055
    sc['环幕背箱']=10*len(obs);sc['伺服减速器']=2*len(obs)
    sc['近景模块原型面数']=len(unit.data.polygons);sc['转轴原型面数']=len(shaft.data.polygons)
    report(f'LED chassis ×{10*len(obs)}, {len(unit.data.polygons)} faces per cabinet, {len(shaft.data.polygons)} per spine')

