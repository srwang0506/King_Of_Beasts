# -*- coding:utf-8 -*-
# Concert hardware in meters. Uses the scene's animated driver materials.
# Call after stage.py, once per new scene. No images or external handlers.
def build_fixtures():
    from mathutils import Vector as V, Matrix as M
    import bpy
    import numpy as np
    from math import atan2, sin, cos, pi, tau, radians
    D=bpy.data; sc=bpy.context.scene
    ux=V((1,0,0)); uy=V((0,1,0)); uz=V((0,0,1)); origin=V((0,0,0))
    if D.collections.get('07.4  精密灯具 · 透镜与机架'):raise ValueError('灯具已经构建')
    lights=group('07.4  精密灯具 · 透镜与机架',lamps)
    arrays=group('04.1  线阵列 · 吊点与插销',rig)
    tower=group('04.2  井架 · 节点与爬梯',rig)
    prototypes=D.collections.new('灯光设备原型 · 实例源')
    powder=mat('柜体 | 细砂石墨',(.019,.023,.032),.27,.44)
    graphite=mat('整流罩 | 炭灰',(.035,.043,.052),.62,.315)
    gun=mat('阳极氧化 | 铅蓝',(.089,.11,.139),.78,.29)
    satin=mat('涂装 | 绸面炭黑',(.026,.033,.045),.56,.228)
    steel=mat('滚花银铝',(.46,.51,.57),.87,.26)
    cable=mat('橡胶 | 信号线',(.008,.01,.015),.09,.34)
    blank=mat('风孔 | 炭',(.002,.0027,.004),.12,.8)
    redcoat=mat('锁扣 | 朱红',(.565,.028,.014),.43,.29)
    blue=mat('数据接口 | 蓝',(.009,.115,.34),.32,.32)
    lens=mat('冷光介质 | 蓝宝石',(.011,.057,.114),.49,.12)
    lens.node_tree.nodes['Surface'].inputs['Coat Weight'].default_value=.71
    lens.node_tree.nodes['Surface'].inputs['Coat Roughness'].default_value=.082
    dust=powder.node_tree
    nc=addnode(dust,'ShaderNodeTexCoord',-1100,0);noi=addnode(dust,'ShaderNodeTexNoise',-870,20)
    noi.inputs['Scale'].default_value=692.;noi.inputs['Detail'].default_value=1.5
    dust.links.new(nc.outputs['Object'],noi.inputs[0]);bump=addnode(dust,'ShaderNodeBump',-385,10)
    bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.00034
    dust.links.new(noi.outputs[0],bump.inputs['Height']);dust.links.new(bump.outputs[0],dust.nodes['Surface'].inputs['Normal'])
    holes=mat('线阵 | 冲孔钢网',(.046,.051,.063),.54,.42)
    nt=holes.node_tree;L=nt.links.new
    attr=addnode(nt,'ShaderNodeAttribute',-1340,80);attr.attribute_name='网格投影'
    cells=addnode(nt,'ShaderNodeTexVoronoi',-1040,85);cells.voronoi_dimensions='2D'
    cells.inputs['Scale'].default_value=108.;cells.inputs['Randomness'].default_value=0.
    L(attr.outputs['Vector'],cells.inputs['Vector'])
    ramp=addnode(nt,'ShaderNodeValToRGB',-782,88)
    for p,col,el in [(.342,(.0015,.002,.003),ramp.color_ramp.elements[0]),(.424,(.081,.098,.111),ramp.color_ramp.elements[1])]:
        el.position=p;el.color=(*col,1.)
    L(cells.outputs['Distance'],ramp.inputs[0]);L(ramp.outputs[0],nt.nodes['Surface'].inputs[0])
    bump=addnode(nt,'ShaderNodeBump',-330,-140)
    bump.inputs['Strength'].default_value=.55;bump.inputs['Distance'].default_value=.003
    L(ramp.outputs[0],bump.inputs['Height']);L(bump.outputs[0],nt.nodes['Surface'].inputs['Normal'])
    # The production file has no diffuse bounces. Approximate scattered house light
    # on local dark hardware only. Never sample these as scene lights.
    for m,u in [(holes,.216),(graphite,.108),(gun,.087),(steel,.069),(redcoat,.077),(powder,.132),(satin,.094),(blue,.091),(lens,.087)]:
        surf=m.node_tree.nodes['Surface']
        if m==holes:L(ramp.outputs[0],surf.inputs['Emission Color'])
        else:surf.inputs['Emission Color'].default_value=(*[c*s for c,s in zip(m.diffuse_color,(.73,.84,1.))],1)
        surf.inputs['Emission Strength'].default_value=u
        m.cycles.emission_sampling='NONE'
    class HW(Geo):
        def __init__(self):
            super().__init__();self.smooth=set()
        def lathe(self,P,v,pairs,m,n=28,caps=False):
            # ordered profile (axis coordinate, radius)
            P=V(P);v=V(v).normalized();a=(uy if abs(v.z)>.951 else uz).cross(v).normalized();b=v.cross(a)
            vecs=[a*cos(tau*j/n)+b*sin(tau*j/n) for j in range(n)]
            k=len(self.v)
            for z,r in pairs:self.v.extend(tuple(P+v*z+q*r) for q in vecs)
            for j in range(1,len(pairs)):
                p=k+(j-1)*n
                for i in range(n):
                    q=(i+1)%n
                    if n>8 and abs(pairs[j][0]-pairs[j-1][0])>.0001:self.smooth.add(len(self.f))
                    self.face((p+i,p+q,p+q+n,p+i+n),m[j-1] if isinstance(m,list) else m)
            if caps:
                self.face(tuple(range(k+n-1,k-1,-1)),m[0] if isinstance(m,list) else m)
                i=len(self.v);self.face(tuple(range(i-n,i)),m[-1] if isinstance(m,list) else m)
        def ring2(self,p,v,z,r,w,m,n=32):
            self.lathe(p,v,[(z-w,r),(z-w*.55,r+w*.9),(z+w*.5,r+w*.9),(z+w,r),(z+w*.5,r-w*.8),(z-w*.5,r-w*.8),(z-w,r)],m,n)
        def profile(self,P,x,y,rows,MAT,points=3):
            # rounded loft, local cross section per row z, x offset, y offset, half width, half depth, corner radius
            p=V(P);x=V(x).normalized();y=V(y).normalized();a=x.cross(y);k=len(self.v);n=4*(points+1)
            for j,(z,u,v,w,d,r) in enumerate(rows):
                for cx,cy in rect(w,d,r,points):self.v.append(tuple(p+a*z+x*(cx+u)+y*(cy+v)))
                if j:
                    offset=k+(j-1)*n
                    for i in range(n):
                        p0=offset+i;q=offset+(i+1)%n
                        if i%(points+1)<points:self.smooth.add(len(self.f))
                        self.face((p0,q,q+n,p0+n),MAT[j-1] if isinstance(MAT,list) else MAT)
            self.face(tuple(reversed(range(k,k+n))),MAT[0] if isinstance(MAT,list) else MAT)
            self.face(tuple(range(len(self.v)-n,len(self.v))),MAT[-1] if isinstance(MAT,list) else MAT)
        def rb(self,p,d,m,r=.018,e=.004,x=None,y=None,steps=3):
            a,b,c=(i*.5 for i in d);e=min(e,a*.38,b*.38,c*.5,r*.56);r=min(a*.95,b*.95,r)
            self.profile(p,x if x!=None else ux,y if y!=None else uy,[(-c,0,0,a-e,b-e,max(.0001,r-e)),(-c+e,0,0,a,b,r),(c-e,0,0,a,b,r),(c,0,0,a-e,b-e,max(.0001,r-e))],m,steps)
        def screw(self,p,v,r=.012):
            p=V(p);v=V(v).normalized()
            self.tube(p,p+v*(r*.25),r,gun,10)
            self.tube(p+v*(r*.25),p+v*(r*.78),r*.773,steel,6)
            self.tube(p+v*(r*.78),p+v*(r*.79),r*.4,blank,6)
        def wire(self,points,r,m,n=7,steps=6):
            ps=[V(pt) for pt in points];path=[]
            for j in range(len(ps)-1):
                a,b=ps[j],ps[j+1];p=ps[max(0,j-1)];q=ps[min(len(ps)-1,j+2)]
                for h in range(steps):
                    t=h/steps
                    path.append((a*2+(b-p)*t+(p*2-a*5+b*4-q)*t*t+(-p+a*3-b*3+q)*(t**3))*.5)
            path.append(ps[-1]);k=len(self.v);normal=None
            for j,pt in enumerate(path):
                d=(path[min(len(path)-1,j+1)]-path[max(0,j-1)]).normalized()
                if normal is None:normal=(uz if abs(d.z)<.85 else uy).cross(d).normalized()
                else:normal=(normal-d*normal.dot(d)).normalized()
                y=d.cross(normal)
                for i in range(n):self.v.append(tuple(pt+r*(normal*cos(i*tau/n)+y*sin(i*tau/n))))
                if j:
                    for i in range(n):
                        a=k+(j-1)*n+i;b=k+(j-1)*n+(i+1)%n
                        self.smooth.add(len(self.f));self.face((a,b,b+n,a+n),m)
        def finishHW(self,name,c,pos=origin):
            o=self.finish(name,c,None,pos)
            if self.smooth:
                flags=np.zeros(len(o.data.polygons),dtype=bool)
                flags[list(self.smooth)]=True
                o.data.polygons.foreach_set('use_smooth',flags)
            if holes in self.mats:
                xyz=np.array(self.v,dtype='f')[:,[0,2,1]]
                xyz[:,2]=0.;o.data.attributes.new('网格投影','FLOAT_VECTOR','POINT').data.foreach_set('vector',xyz.ravel())
            return o
    def arrayed(name,collection,template,locations,rotations):
        # One editable prototype and a named direction vector for each placement.
        me=D.meshes.new(name);me.from_pydata(locations,[],[])
        me.attributes.new('姿态','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(rotations,dtype='f').ravel())
        o=obj(name,me,collection)
        ng=D.node_groups.new(name,'GeometryNodeTree')
        for s in ['INPUT','OUTPUT']:ng.interface.new_socket(name='Geometry',in_out=s,socket_type='NodeSocketGeometry')
        inp=addnode(ng,'NodeGroupInput',-660,380);out=addnode(ng,'NodeGroupOutput',245,250)
        op=addnode(ng,'GeometryNodeInstanceOnPoints',-26,290)
        src=addnode(ng,'GeometryNodeObjectInfo',-615,192);src.inputs['Object'].default_value=template
        rot=addnode(ng,'GeometryNodeInputNamedAttribute',-319,-120);rot.data_type='FLOAT_VECTOR';rot.inputs['Name'].default_value='姿态'
        ng.links.new(inp.outputs[0],op.inputs['Points']);ng.links.new(src.outputs['Geometry'],op.inputs['Instance'])
        ng.links.new(rot.outputs[0],op.inputs['Rotation']);ng.links.new(op.outputs[0],out.inputs[0])
        o.modifiers.new('共享阵列原型','NODES').node_group=ng
        o['数量']=len(locations);o['原型']=template.name
        return o
    # Do not alter the existing camera, lighting animation, or the beam groups.
    for o in list(sc.objects):
        if o.name.startswith(('弧形吊挂 · 16 箱 |','176 组摇头灯 · U 型架','地面 · 280 × 5','顶环下沿 · 280 × 5','顶环上沿 · 280 × 5','塔柱 -','塔柱 1 ')):
            D.objects.remove(o,do_unlink=True)
    # Moving head, local +Z up and -Y forward.
    g=HW();P=V((0,0,.692));d=V((0,-1,.72)).normalized();vv=d.cross(ux)
    for s in (-1,1):
        for ex in (-1,1):
            g.lathe((s*.213,ex*.149,0),uz,[(-.028,.037),(-.023,.04),(-.01,.04),(-.009,.032),(.013,.032),(.014,.037),(.047,.037)],[cable,cable,cable,gun,cable,cable],14,True)
        g.wire([(s*.259,-.111,.085),(s*.316,-.112,.107),(s*.333,-.085,.135),(s*.333,.086,.135),(s*.316,.112,.107),(s*.259,.111,.085)],.013,gun)
    g.rb((0,0,.113),(.573,.406,.158),powder,.048,.014,steps=5)
    g.rb((0,0,.175),(.577,.406,.024),gun,.055,.009,steps=5)
    g.lathe((0,0,0),uz,[(.181,.165),(.194,.19),(.211,.19),(.213,.171),(.231,.174),(.249,.178),(.262,.161)],[gun,powder,gun,blank,powder,satin],44,True)
    g.ring2(origin,uz,.218,.174,.0033,steel,40)
    g.rb((0,0,.261),(.595,.255,.089),graphite,.063,.017,steps=5)
    for s in (-1,1):
        # side fork sculpted from the base to the rotary bearing
        u=ux*s
        g.profile(origin,ux,uy,[(.218,s*.249,0,.031,.078,.018),(.242,s*.25,0,.063,.116,.032),(.32,s*.266,.003,.064,.119,.036),(.415,s*.282,.008,.052,.089,.028),(.548,s*.283,.006,.047,.083,.024),(.665,s*.284,.001,.051,.094,.022),(.713,s*.285,0,.045,.085,.018),(.765,s*.284,0,.028,.041,.012)],powder,5)
        g.rb((s*.331,.007,.438),(.127,.225,.014),satin,.042,.004,uy*s,uz)
        g.rb((s*.339,.004,.436),(.097,.183,.007),gun,.027,.002,uy*s,uz)
        for j in range(7):g.box((s*.344,.003,.394+j*.016),(.004,.079,.007),blank)
        g.lathe(P,u,[(.202,.066),(.229,.067),(.23,.081),(.305,.084),(.338,.086),(.348,.078),(.353,.065),(.357,.063)],[gun,steel,powder,graphite,satin,steel,gun],30,True)
        g.lathe(P,u,[(.356,.047),(.363,.047),(.367,.042)],satin,26,True)
        for j in range(5):
            t=j*tau/5;g.screw(P+u*.357+uy*.055*cos(t)+uz*.055*sin(t),u,.0055)
        g.screw((s*.324,.068,.311),u,.012)
        g.screw((s*.324,-.068,.311),u,.012)
        for i in range(7):g.rb((s*(.142+.015*i),-.2038,.11),(.008,.05,.004),blank,.003,.001,ux,uz,1)
        for j in [-1,1]:g.screw((s*.239,-.201,j*.043+.108),-uy,.008)
    g.rb((0,-.205,.109),(.244,.081,.016),gun,.011,.003,ux,uz)
    g.rb((-.042,-.216,.109),(.135,.049,.011),lens,.005,.002,ux,uz)
    # LCD status and four buttons
    for j in range(3):
        dx=-.081+j*.028
        for i in ([0,1,2,3,4,5],[1,2],[0,1,2,5,6])[j]:
            x=dx+[0,.009,.009,0,-.009,-.009,0][i];z=.109+[.015,.0075,-.0075,-.015,-.0075,.0075,0][i]
            g.box((x,-.222,z),(.014 if i in [0,3,6] else .0025,.001,.0025 if i in [0,3,6] else .012),cool)
    for j in range(4):g.tube((.049+(j%2)*.029,-.21,.092+(j//2)*.032),(.049+(j%2)*.029,-.226,.092+(j//2)*.032),.0114,satin,12)
    # Plugs and coiled power tails
    for i in (-1,1):
        p=V((i*.134,.202,.119))
        g.tube(p,p+uy*.037,.032,blue if i>0 else gun,14)
        g.tube(p+uy*.037,p+uy*.085,.019,cable,14,.012)
        g.wire([p+uy*.081,p+uy*.164-.048*uz,p+uy*.202-.116*uz,p+uy*.177-.136*uz+ux*i*.124,p+uy*.14-.136*uz+ux*i*.31,p+uy*.14-.149*uz+ux*i*.327],.009,cable)
        g.rb((i*.461,.343,-.021),(.073,.046,.014),gun,.017,.003)
        g.tube((i*.461,.343,-.018),(i*.461,.343,-.009),.018,cable,12)
    # Projector back, rotary cooling fins, compression ring, baffle and optical stack
    g.lathe(P,d,[(-.298,.144),(-.293,.178),(-.27,.196),(-.226,.219),(-.155,.223),(-.083,.218),(.018,.206),(.105,.199),(.126,.186),(.168,.182),(.188,.196),(.255,.196),(.264,.191),(.278,.187),(.284,.179),(.284,.166),(.257,.156)],
            [satin,powder,graphite,powder,powder,powder,graphite,gun,cable,satin,powder,gun,steel,gun,satin,blank],52)
    for j in range(31):
        a=j*tau/31;q=ux*cos(a)+vv*sin(a);t=d.cross(q)
        g.rb(P+q*.219-d*.179,(.017,.105,.014),graphite,.006,.0025,t,d,2)
    for t,r,w,m in [(-.245,.21,.005,gun),(-.12,.219,.004,cable),(.094,.202,.003,gun),(.16,.183,.004,steel),(.195,.197,.003,gun),(.244,.197,.004,gun)]:
        g.ring2(P,d,t,r,w,m,42)
    g.lathe(P,d,[(-.301,.148),(-.297,.152)],blank,36,True)
    for j in range(1,8):g.ring2(P,d,-.303,j*.018,.002,gun,36)
    for j in range(6):
        a=j*tau/6;q=ux*cos(a)+vv*sin(a)
        g.tube(P-d*.304,P-d*.304+q*.143,.0027,gun)
        g.screw(P+d*.284+q*.171,d,.005)
    # Same color bus and emitting aperture as the original.
    g.lathe(P,d,[(.253,.157),(.26,.151),(.272,.132),(.285,.097),(.29,.055),(.292,.001)],pearl,52)
    for r,z in [(.153,.258),(.143,.266),(.13,.274),(.109,.281),(.092,.287)]:
        g.ring2(P,d,z,r,.00086,lens,44)
    prototype=g.finishHW('灯具原型 | 双轴摇头光束灯',prototypes)
    for level in range(2):
        locations=[];rotations=[]
        for p,t,n in path(42.9 if level else 44.88,22.9 if level else 24.86,7,88):
            locations.append(tuple(p+uz*(33.988 if level else 2.926)))
            rotations.append((0,pi if level else 0,atan2(t.y,t.x)))
        arrayed(('顶挂' if level else '台沿')+' | 双轴光束灯 × 88',lights,prototype,locations,rotations)
    # Outriggers connect the 88 inverted bases to the outer chord. The radius 
    # difference narrows at each corner, so solve the reach per mounting point.
    g=HW()
    for p,t,n in path(42.9,22.9,7,88):
        q=p+uz*34.032
        # Normal projection onto the outer round-corner rail.
        aim=V((max(-36.15,min(36.15,p.x)),max(-16.15,min(16.15,p.y)),0))
        d2=p-aim
        tip=aim+d2.normalized()*7.85+uz*34.052
        g.rb(q,(.61,.403,.042),gun,.034,.006,t,-n,2)
        for side in (-1,1):
            off=t*side*.212
            g.tube(q+off,tip+off,.049,metal,10)
            g.tube(q+off+.16*n,tip+off+uz*.163,.034,gun,9)
            g.tube(tip+off-.076*t,tip+off+.076*t,.132,gun,12)
            g.tube(q+off-.06*n,q+off+.06*n,.054,metal,10)
            g.screw(q+off-.093*n+uz*.018,uz,.019)
        g.wire([q+uz*.014,q+uz*.092,q+n*.374+uz*.093,tip+uz*.19],.017,cable,6,3)
    g.finishHW('光束灯 | 顶架悬臂及吊夹',lights)

    # Box truss, section length 3.18 m, four chords, flange connections, cable ladder.
    g=HW()
    g.rb((0,0,1.59),(1.08,1.08,3.18),powder,.08,.023)
    g.rb((0,0,.24),(2.12,2.12,.147),gun,.094,.017)
    g.rb((0,0,.34),(1.99,1.99,.055),line,.068,.008)
    g.rb((0,0,.389),(2.02,2.02,.05),graphite,.069,.008)
    for ix in [-1,1]:
        for iy in [-1,1]:
            p=V((.88*ix,.88*iy,0))
            g.lathe(p,uz,[(0,.119),(.04,.117),(.081,.109),(3.052,.109),(3.093,.117),(3.18,.119)],metal,20)
            g.lathe(p,uz,[(.003,.14),(.051,.14),(.06,.133),(.11,.126),(.152,.129),(.163,.149),(.165,.158)],gun,20)
            g.lathe(p,uz,[(.409,.154),(.438,.154),(.444,.14),(.503,.119),(.537,.119),(.544,.112)],steel,20)
            g.lathe(p,uz,[(1.701,.11),(1.71,.127),(1.779,.127),(1.785,.11),(3.08,.11),(3.1,.132),(3.173,.139)],gun,20)
            for j in range(6):
                t=j*tau/6
                g.screw(p+V((cos(t)*.169,sin(t)*.169,.416)),uz,.022)
            for v in (ux*ix,uy*iy):
                g.screw(p+v*.122+uz*1.745,v,.024)
                g.tube(p+v*.125+uz*.09,p+v*.158+uz*.09,.032,steel,8)
                g.tube(p+v*.157+uz*.09,p+v*.162+uz*.09,.023,redcoat,8)
        g.rb((ix*.98,-.996,1.59),(.066,.06,3.18),line,.01,.002)
        g.rb((ix*.98,-.95,1.59),(.072,.043,3.18),gun,.007,.002)
    for j in range(4):
        a=j*pi/2;v=V((cos(a),sin(a),0));u=uz.cross(v)
        for z in [.51,1.746,3.095]:
            g.tube(v*.88-u*.801+uz*z,v*.88+u*.801+uz*z,.049,gun,12)
        for z0,z1,s in [(.532,1.716,1),(1.76,3.102,-1)]:
            p=v*.88-u*.815*s+uz*z0;q=v*.88+u*.815*s+uz*z1
            L=(q-p).length
            g.lathe(p,q-p,[(0,.071),(.097,.066),(.104,.054),(L-.104,.054),(L-.097,.066),(L,.071)],[gun,steel,metal,steel,gun],14)
        for sign in (-1,1):
            g.tube(v*.536+u*.439*sign,v*.536+u*.439*sign+uz*3.18,.036,gun,8)
        for z in [.64,1.573,3.032]:
            g.box(v*.544+uz*z,(.02,.818,.061),gun,a)
            for k in (-1,1):
                g.screw(v*.555+uz*z+u*k*.367,v,.017)
    for j in range(11):g.tube((-.24,-.67,.512+j*.25),(.24,-.67,.512+j*.25),.019,metal,9)
    for i in (-1,1):
        g.box((.232*i,-.66,1.59),(.045,.056,3.18),gun)
        for z in [.527,1.638,2.894]:g.box((.232*i,-.607,z),(.043,.15,.035),gun)
        for j in range(5):
            x=.398+j*.061
            g.tube((x*i,-.597,0),(x*i,-.597,3.18),.028,cable if j!=1 else graphite,9)
        for z in [.55,1.84,2.977]:g.box((.529*i,-.63,z),(.34,.025,.047),gun)
    prototype=g.finishHW('塔架原型 | 3.18 m 节段',prototypes)
    locations=[];rotations=[]
    for sx in [-1,1]:
        for sy in [-1,1]:
            for j in range(10):
                locations.append((sx*29.4,sy*11.7,2.91+j*3.18));rotations.append((0,0,0 if sy==-1 else pi))
    arrayed('塔柱 | 四弦杆井架 × 40',tower,prototype,locations,rotations)
    # Line-array loudspeakers. Cabinet depth tapers toward the connection panel.
    g=HW()
    g.profile(origin,ux,uz,[(-.485,0,0,.815,.187,.021),(-.463,0,0,.853,.196,.031),(-.228,0,0,.863,.205,.032),(.424,0,0,.867,.232,.034),(.48,0,0,.864,.23,.031),(.497,0,0,.851,.217,.019)],powder,5)
    g.rb((0,-.502,0),(1.694,.408,.024),satin,.028,.006,ux,uz)
    g.rb((0,-.515,0),(1.655,.373,.018),holes,.025,.006,ux,uz)
    for s in (-1,1):
        i=ux*s
        # corner guards, recessed side handles, safety latch pins
        g.rb((s*.872,-.007,0),(.953,.411,.034),gun,.038,.007,uy*s,uz)
        for y in (-.373,.363):
            g.rb((s*.892,y,0),(.126,.438,.026),graphite,.031,.005,uy*s,uz)
            for z in (-.155,.177):
                g.lathe((s*.902,y,z),i,[(0,.041),(.025,.041),(.04,.029),(.064,.028)],[steel,gun,gun],14,True)
                g.tube((s*.964,y,z),(s*.971,y,z),.016,redcoat,10)
            g.wire([(s*.939,y,.163),(s*.959,y+.035,.042),(s*.96,y-.006,-.063),(s*.939,y,-.143)],.004,steel,6,4)
        g.rb((s*.892,0,0),(.486,.258,.015),graphite,.045,.005,uy*s,uz)
        g.rb((s*.9,0,0),(.423,.203,.012),blank,.039,.005,uy*s,uz)
        g.wire([(s*.891,-.203,0),(s*.93,-.176,0),(s*.947,-.117,0),(s*.947,.117,0),(s*.93,.176,0),(s*.891,.203,0)],.024,gun,10,4)
        for y in (-.228,.228):
            for z in (-.11,.11):g.screw((s*.901,y,z),i,.012)
        # Lip and folded grille edges
        g.rb((s*.835,-.52,0),(.029,.385,.033),graphite,.014,.004,ux,uz)
        g.rb((s*.18,-.525,0),(.015,.374,.013),powder,.005,.002,ux,uz)
        g.rb((0,-.522,s*.198),(1.681,.023,.031),gun,.008,.003,ux,uz)
        for h in (-1,1):
            for x in (.793,.478,.18):g.screw((s*x,-.53,h*.197),-uy,.009)
        # Rear terminals
        g.rb((s*.373,.494,0),(.263,.242,.023),gun,.014,.004,-ux,uz)
        for dx in [-.054,.054]:
            g.tube((s*.373+dx,.498,0),(s*.373+dx,.55,0),.044,blue if dx>0 else satin,12)
            g.tube((s*.373+dx,.548,0),(s*.373+dx,.614,0),.035,cable,10,.02)
    g.rb((0,-.529,-.144),(.163,.061,.012),blank,.009,.003,ux,uz)
    for j in range(-2,3):
        g.box((j*.016,-.538,-.144),(.009,.004,.035-abs(j)*.009),steel if j else redcoat)
    cabinet=g.finishHW('线阵原型 | 冲孔网罩与楔形箱体',prototypes)
    poses=[];p=V((0,0,25.6))
    for k in range(16):
        a=radians(max(0,k-5)**1.3*1.45)
        poses.append((p.copy(),a,M.Rotation(a,3,'X')))
        next_a=radians(max(0,k-4)**1.3*1.45)
        p+=V((0,.494*sin((a+next_a)*.5),-.494*cos((a+next_a)*.5)))
    g=HW()
    # Each lead and clevis joins two successive cabinets at their actual angles.
    for (p,a,r0),(q,b,r1) in zip(poses,poses[1:]):
        for s in (-1,1):
            u=p+r0@V((s*.373-.054,.606,0));v=q+r1@V((s*.373+.054,.606,0))
            g.wire([u,u+r0@V((0,.13,-.044)),(u+v)*.5+(r0@uy+r1@uy)*.091,v+r1@V((0,.136,.061)),v],.014,cable,7,4)
            for y in (-.373,.363):
                u=p+r0@V((s*.907,y,-.155));v=q+r1@V((s*.907,y,.177))
                d=(u-v).normalized()
                g.rb((u+v)*.5,(.068,(u-v).length+.058,.014),gun,.027,.004,d.cross(ux*s),d,2)
    # Flying frame and sling hardware
    for s in (-1,1):
        for y in (-.367,.367):
            g.rb((s*.88,y,25.933),(.072,.091,.37),gun,.013,.003)
            g.screw((s*.911,y,26.018),s*ux,.032)
        for z in [25.896,26.078]:
            g.rb((s*.84,0,z),(.178,1.035,.035),gun,.013,.005)
            g.rb((0,s*.413,z),(1.673,.18,.035),gun,.013,.005)
        g.rb((s*.84,0,25.99),(.058,1.011,.174),graphite,.015,.004)
        g.rb((0,s*.413,25.99),(1.685,.043,.174),graphite,.015,.004)
        g.rb((s*.536,0,26.071),(.139,1.011,.08),gun,.016,.004)
        g.rb((s*.536,0,26.158),(.065,.211,.15),metal,.013,.004)
        g.tube((s*.458,0,26.183),(s*.62,0,26.183),.038,steel,12)
        g.wire([(s*.467,0,26.183),(s*.476,0,26.281),(s*.536,0,26.324),(s*.596,0,26.281),(s*.605,0,26.183)],.024,metal,9)
        g.tube((s*.536,0,26.318),(s*.536,0,34.48),.033,metal,12)
        g.lathe((s*.536,0,26.31),uz,[(0,.065),(.09,.062),(.124,.051),(.215,.051),(.227,.039)],[steel,gun,metal,gun],16,True)
        g.wire([(s*.373+.054,.606,25.6),(s*.373+.054,.715,25.637),(s*.363,.683,25.84),(s*.36,.652,26.37),(s*.434,.126,26.68),(s*.475,.056,27.14),(s*.482,.04,34.5)],.022,cable)
    sling=g.finishHW('线阵原型 | 吊梁与钢索',prototypes)
    pStack=[];rStack=[];locations=[];rotations=[]
    for sx in (-1,1):
        for sy in (-1,1):
            for j in range(2):
                x,y,angle=(sx*36.75,sy*14.3,atan2(sy*.48,sx)) if j else (sx*31.8,sy*18.15,atan2(sy,.36*sx))
                yaw=angle+pi*.5
                pStack.append((x,y,0));rStack.append((0,0,yaw))
                R=M.Rotation(yaw,3,'Z')
                for local,a,_ in poses:
                    locations.append(tuple(V((x,y,0))+R@local));rotations.append((a,0,yaw))
    arrayed('线阵吊挂 | 八套独立吊架',arrays,sling,pStack,rStack)
    arrayed('线阵柜体 | 8 列 × 16 只',arrays,cabinet,locations,rotations)
    # 840 five-lens bars. Keep all three original rails, emitter dimensions and bus assignment.
    for white in (False,True):
        g=HW();lamp=pearl if white else fire
        g.rb((0,.055,0),(.83,.234,.211),powder,.029,.009,ux,uz)
        g.rb((0,-.05,0),(.83,.215,.042),graphite,.025,.006,ux,uz)
        for side in (-1,1):
            g.rb((side*.406,.024,0),(.241,.219,.021),gun,.021,.003,uy*side,uz,2)
            g.tube((side*.416,.078,0),(side*.422,.078,0),.051,metal,12)
            g.screw((side*.419,.078,0),ux*side,.024)
            for z in (-.088,.088):g.screw((side*.393,-.074,z),-uy,.009)
            for h in range(4):
                g.box((0,.016+h*.039,side*.106),(.799,.018,.023),gun)
            g.rb((side*.273,.164,-.065),(.058,.187,.064),graphite,.016,.004)
            g.screw((side*.273,.22,-.033),uz,.012)
        for j in range(-2,3):
            p=V((j*.159,0,0));axis=-uy
            g.lathe(p,axis,[(.066,.073),(.084,.077),(.124,.077),(.132,.074),(.142,.074),(.146,.071),(.146,.064),(.126,.062)],[gun,powder,gun,graphite,metal,satin,blank],24)
            g.lathe(p,axis,[(.123,.0625),(.132,.058),(.14,.042),(.145,.021),(.146,.001)],lamp,24)
            g.lathe(p,axis,[(.125,.0629),(.136,.063),(.138,.059)],lens,24)
        proto=g.finishHW('灯条原型 | '+('白光' if white else '染色'),prototypes)
        for i,(a,b,r,z) in enumerate([(46.42,26.42,7.98,2.82),(44.08,24.08,7.93,34.03),(44.08,24.08,7.93,35.92)]):
            locations=[];rotations=[]
            for k,(p,t,n) in enumerate(path(a,b,r,280)):
                if (k%6==0)!=white:continue
                locations.append(tuple(p+n*.123+uz*z))
                rotations.append((-atan2([.38,-.52,.65][i],1),0,atan2(t.y,t.x)))
            arrayed(['台口','顶架下沿','顶架上沿'][i]+' | 五头模组 · '+('冷白' if white else '染色'),lights,proto,locations,rotations)
    # A clip rail behind the floor lamps spans the gap to the recessed deck wall.
    g=HW()
    for s in (-1,1):
        g.rb((s*.275,.277,-.072),(.058,.327,.053),gun,.011,.003,steps=2)
        g.rb((s*.275,.299,-.092),(.089,.136,.024),graphite,.013,.003,ux,uz,2)
        g.screw((s*.275,.286,-.128),-uy,.012)
    g.tube((-.507,.245,-.094),(.507,.245,-.094),.021,cable,7)
    p=g.finishHW('条灯原型 | 台口挂件',prototypes)
    ps=list(path(46.42,26.42,7.98,280))
    arrayed('台口灯 | 挂件和接线',lights,p,[tuple(p+n*.123+uz*2.82) for p,t,n in ps],[(0,0,atan2(t.y,t.x)) for p,t,n in ps])
    prototypes.use_fake_user=True
    report('灯具 | %s 原型，%s 面 / 176 摇头、840 灯条、128 线阵、40 塔节'%(len(prototypes.objects),sum(len(o.data.polygons) for o in prototypes.objects)))
    globals()['HardwareGeo']=HW
    return lights,arrays,tower
