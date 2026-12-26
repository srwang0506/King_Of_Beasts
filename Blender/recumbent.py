"""卧狐. Custom lofts, orbital relief, layered coat locks and muzzle geometry.
The cloth sculpture is a visual reconstruction from the live wide shot and
three-quarter view, with the underside and rear inferred. No mesh imports.
"""
import random,math
from mathutils import Matrix,Vector
from math import sin,cos,exp,sqrt,pi,tau,radians
def smooth_value(t):return min(1.,max(0.,t))**2*(3.-2.*min(1.,max(0.,t)))
def profile_at(table,q):
    # Nonuniform cubic Hermite interpolation through measured silhouettes.
    j=0
    while j<len(table)-2 and table[j+1][0]<q:j+=1
    a,b=table[j],table[j+1]
    p,n=table[max(0,j-1)],table[min(len(table)-1,j+2)]
    d=b[0]-a[0];t=min(1.,max(0.,(q-a[0])/d));u=1.-t
    return tuple((1.+2.*t)*u*u*a[k]+(1.+2.*u)*t*t*b[k]+d*(t*u*u*(b[k]-p[k])/(b[0]-p[0])-t*t*u*(n[k]-a[k])/(n[0]-a[0])) for k in range(1,len(a)))
class Silk(Geo):
    def __init__(self):
        super().__init__();self.flow=[]
    def patch(self,fn,mat,cols,rows,closed=False,flip=False):
        k=len(self.v);w=cols if closed else cols+1
        for j in range(rows+1):
            b=j/rows
            for i in range(w):self.v.append(tuple(fn(i/cols,b)))
        for j in range(rows):
            for i in range(cols):
                a=k+j*w+i;b=k+j*w+(i+1)%w
                ids=(a,b,b+w,a+w)
                m=mat((i+.5)/cols,(j+.5)/rows) if callable(mat) else mat
                self.face(ids[::-1] if flip else ids,m)
    def cord(self,rows,m,hint=Z,side=10,samples=0,spiral=0,flute=0):
        # A generalized elliptical sweep with parallel-transported frames.
        steps=samples or (len(rows)-1)*4
        table=[(k,*q) for k,q in enumerate(rows)]
        profile=[profile_at(table,i*(len(table)-1)/steps) for i in range(steps+1)]
        centers=[V(q[:3]) for q in profile];k=len(self.v);normal=V(hint)
        for j,(vals,p) in enumerate(zip(profile,centers)):
            u=j/steps
            d=(centers[min(j+1,steps)]-centers[max(j-1,0)]).normalized()
            normal=normal-d*normal.dot(d)
            if normal.length<.01:normal=d.cross(Y if abs(d.y)<.8 else X)
            normal.normalize();lateral=d.cross(normal)
            x=max(.0008,vals[3]);y=max(.0008,vals[4]) if len(vals)>4 else x
            for i in range(side):
                a=tau*i/side
                factor=1+flute*(sin(a*11+u*4)+.6*cos(a*19+u*5))
                self.v.append(tuple(p+(normal*(x*cos(a+u*spiral))+lateral*(y*sin(a+u*spiral)))*factor))
            if j:
                for i in range(side):
                    a=k+(j-1)*side+i;b=k+(j-1)*side+(i+1)%side
                    self.face((a,b,b+side,a+side),m)
        self.face(tuple(reversed(range(k,k+side))),m);a=k+steps*side;self.face(tuple(range(a,a+side)),m)
    def skin(self,name,c,parent,pos=(0,0,0)):
        ob=self.finish(name,c,parent,pos)
        ob.data.polygons.foreach_set('use_smooth',np.ones(len(ob.data.polygons),dtype=bool))
        assert len(ob.data.vertices)<65535,(name,len(ob.data.vertices))
        return ob
def velour(name,col,shade=.39,coat=.18):
    m=mat(name,col,.008,.735)
    nt=m.node_tree;ln=nt.links.new;s=nt.nodes['Surface']
    s.inputs['Sheen Weight'].default_value=coat;s.inputs['Sheen Roughness'].default_value=.646
    s.inputs['Subsurface Weight'].default_value=.026
    s.inputs['Subsurface Scale'].default_value=.016
    s.inputs['Specular IOR Level'].default_value=.238
    tc=addnode(nt,'ShaderNodeTexCoord',-1220,0)
    scale=addnode(nt,'ShaderNodeVectorMath',-980,-32);scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(3.27,2.16,.733);ln(tc.outputs['Object'],scale.inputs[0])
    noise=addnode(nt,'ShaderNodeTexNoise',-740,-116)
    ln(scale.outputs[0],noise.inputs[0]);noise.inputs['Scale'].default_value=76.1
    noise.inputs['Roughness'].default_value=.61;noise.inputs['Detail'].default_value=2.61
    bump=addnode(nt,'ShaderNodeBump',-277,-316)
    bump.inputs['Strength'].default_value=shade;bump.inputs['Distance'].default_value=.00292
    ln(noise.outputs[0],bump.inputs['Height']);ln(bump.outputs[0],s.inputs['Normal'])
    tint=addnode(nt,'ShaderNodeValToRGB',-490,78)
    tint.color_ramp.elements[0].color=(*[v*.763 for v in col],1.)
    tint.color_ramp.elements[1].color=(*[v*1.107 for v in col],1.)
    ln(noise.outputs[0],tint.inputs[0]);ln(tint.outputs[0],s.inputs[0])
    return m

def build_recumbent(c,pivot,liftbase):
    pivot.name='卧狐 | 雕塑原点';pivot.location=(0,0,4.067)
    rng=random.Random(12484)
    U=rng.uniform
    snow=velour('白狐 | 珍珠白短绒',(.856,.823,.769),.351,.28)
    silk=velour('白狐 | 霜白长绒',(.892,.868,.834),.454,.23)
    ivory=velour('白狐 | 象牙色软绒',(.794,.726,.664))
    pearl=velour('白狐 | 薄银鼠毛',(.684,.676,.681))
    bls=velour('白狐 | 玫瑰耳廓',(.411,.171,.121))
    inner=velour('白狐 | 暖色耳褶',(.117,.045,.031))
    lash=velour('白狐 | 黑貂眼线',(.014,.007,.006),.113,.074)
    black=mat('白狐 | 玻璃瞳孔',(.003,.001,.002),.059,.17)
    nose=mat('白狐 | 锻纹黑鼻',(.014,.011,.011),.085,.41)
    lip=mat('白狐 | 口缘',(.083,.026,.014),.106,.55)
    iris=mat('白狐 | 红色镜片',(1.,.013,.017),glow=1.12)
    glint=mat('白狐 | 眼灯高光',(1.,.355,.108),glow=3.26)
    # Flared cushion of the curled body. Front and rear coverage continue
    # behind the tilted head so the four grandstands see a complete volume.
    rump=[(0,.39,.34),(.046,2.35,1.83),(.21,3.38,2.12),(.69,3.865,2.677),(1.23,4.041,2.86),
      (1.76,3.929,2.876),(2.34,3.711,2.602),(2.94,3.334,2.257),(3.383,2.8,1.93),(3.75,1.942,1.435),
      (3.929,1.116,.866),(4.023,.013,.012)]
    def body_at(a,t):
        z=4.023*t;rx,ry=profile_at(rump,z)
        bend=.081*sin(2.6*t+.5)+.318*t
        a=a+(.142*cos(pi*t)+.062*sin(t*tau))*(1.-t)
        f=1.+.0126*sin(6*a+1.2*t)+.0065*sin(13*a-2.29*t)+.0039*sin(28*a+2.94*t)+.0022*sin(76*a+t*3)
        return V((.056+bend+sin(a)*rx*f,.26+.38*t-cos(a)*ry*f,z+.068*cos(a*3+.39)*sin(pi*t)))
    skin=Silk();skin.patch(lambda u,v:body_at(u*tau,v),silk,216,98,True)
    skin.skin('白狐 | 绒面 · 拱背与蜷身',c,pivot)
    # Only individual larger clumps and fly-aways extend over the cloth seams.
    wisps=Silk()
    for j in range(185):
        a=tau*j/185+U(-.021,.021)
        top=U(.47,.964);bot=max(.037,top-U(.276,.69));w=U(.021,.079)
        curve=[];d=U(.016,.091)
        for s,x0 in enumerate((.05,.76,1.,.72,.02)):
            v=s/4;t=top+v*(bot-top)
            aa=a+d*sin(pi*v)+.11*v
            q=body_at(aa,t);n=V((sin(aa),-cos(aa),(.55*t-.21))).normalized()
            q+=n*(sin(v*pi)*w*.183-.009)
            curve.append((*q,w*.64*x0,w*1.294*x0))
        wisps.cord(curve,rng.choice([silk,silk,snow,ivory]),V((sin(a),-cos(a),0)),side=7,samples=10)
    wisps.skin('白狐 | 毛束 · 顺背垂绺',c,pivot)
    tail=Silk()
    tail.cord([(2.65,1.33,1.65,.65,.625),(3.53,.39,1.23,.84,.57),
        (3.38,-.79,.989,.953,.691),(2.98,-1.665,.83,.785,.762),
        (2.143,-2.263,.76,.705,.73),(1.08,-2.49,.523,.49,.733),
        (-.184,-2.47,.456,.418,.689),(-1.207,-2.49,.64,.614,.743),
        (-2.221,-2.346,.794,.748,.637),(-2.917,-2.102,1.018,.602,.577),
        (-3.391,-1.824,1.365,.114,.122),(-3.502,-1.692,1.401,.004,.004)],snow,Z,128,142,0,.011)
    tail.skin('白狐 | 绒面 · 绕腹长尾',c,pivot)
    # Loose coat tips gathered at the left paw.
    g=Silk()
    for j in range(24):
        f=j/23.;x=U(-.06,.07)
        g.cord([(-1.439+x,-2.576-.29*f,.563+.45*f,.104,.207),
             (-2.1+x,-2.78+.34*f,.45+.92*f,.124,.177),(-2.91+x,-2.565+.38*f,.71+.77*f,.077,.133),
             (-3.452+x,-2.009+.19*f,1.034+.36*f,.004,.004)],silk if j%3 else ivory,Y,7,13)
    g.skin('白狐 | 毛束 · 尾梢',c,pivot)
    head=obj('白狐 | 低首侧倾',None,c,pivot,(-.633,-1.747,2.15))
    head.rotation_euler.y=radians(-23.48)
    # Long bridge, high cheek bones and a pointed muzzle. Eyelid and brow
    # relief are part of the substrate, with fitted almond-shaped lenses.
    shape=[(-1.486,.002,-.384,-.34),(-1.4,.552,-1.016,.166),(-1.22,.893,-1.218,.39),
        (-1.03,1.313,-1.279,.74),(-.78,1.765,-1.22,.95),(-.44,2.102,-1.15,1.22),
        (-.17,2.19,-1.184,1.38),(.29,2.06,-1.11,1.417),(.68,1.885,-.957,1.27),
        (1.07,1.419,-.765,1.11),(1.331,1.,-.516,.87),(1.486,.652,-.264,.642),(1.59,.024,.153,.182)]
    def depth(x,z,ct):
        k=abs(x)
        w,fr,bk=profile_at(shape,z)
        base=(fr+bk)*.5+(fr-bk)*.5*ct
        if ct<=0:return base
        # The cheek and orbital relief subtly pinch the outer silhouette.
        mid=z-((k-.846)*.156+.011)
        pinch=.113*exp(-((k-.818)/.424)**2-(mid/.192)**2)
        brow=.11*exp(-((k-.806)/.492)**2-((mid-.185)/.153)**2)
        arch=.136*exp(-((k-1.177)/.84)**2-((mid+.413)/.326)**2)
        snout=.786*exp(-(x/.578)**2-((z+1.004)/.504)**2)
        bridge=.189*exp(-(x/.41)**2-((z+.433)/.731)**2)
        muzzle=.125*exp(-((k-.244)/.256)**2-((z+1.05)/.269)**2)
        return base+ct*(pinch-brow-arch-snout*smooth_value((z+1.486)*5.3)-bridge-muzzle)
    def point(x,z,y=0):
        w=profile_at(shape,z)[0]
        return V((x,depth(x,z,sqrt(max(0.,1-(x/max(w,.001))**2)))+y,z))
    def shape_at(u,v):
        w=profile_at(shape,v)[0];x=w*sin(u)
        return (x,depth(x,v,cos(u)),v)
    g=Silk()
    g.patch(lambda u,t:shape_at(u*tau,-1.486+3.076*(.5-.5*cos(pi*t))),snow,248,152,True)
    g.skin('白狐 | 绒面 · 额骨、双颊与吻部',c,head)
    # Torn tufts at the sides of the face, topping the outer seam of each ear.
    g=Silk()
    for side in [-1,1]:
        for i in range(45):
            t=i/44;z=-.897+1.614*t;x=1.15+.14*sin(pi*t)
            a=point(side*x,z,.092)
            q=point(side*1.597,z-.056,.005)
            length=1.55+.635*sin(pi*t)+U(-.109,.113)
            if t<.39:length+=.21
            tip=V((side*length,U(-.359,.14),z-U(.128,.399)))
            p=q.lerp(tip,.46);p.y-=.135
            g.cord([(*a,.092,.157),(*q,.112,.137),(*p,.092,.094),(*tip,.001,.002)],snow if i%4 else silk,Y,9,12)
    g.skin('白狐 | 毛束 · 面颊侧缘',c,head)

    # Open concha and folded dark inner rim. The outer tips lean away from
    # the centre line, with localized pale locks along their anterior edge.
    for side in (-1,1):
        ear=Silk()
        def ep(u,t):
            a=u*tau
            w=.761*(1.-t)**.627+.011
            x=side*(1.29+.707*t+.16*sin(pi*t)+w*sin(a))
            z=.617+1.247*t-.164*sin(a)*(1.-t)
            y=.063-.423*cos(a)*(1.-t)**.462-.154*t
            if cos(a)>0:
                y+=.303*exp(-((sin(a)+.068)/.573)**2)*sin(pi*t)**.516
            return V((x,y,z))
        def epm(u,t):
            sn=abs(sin(tau*u)+.062)
            if cos(tau*u)>0 and t>.197 and t<.82:
                if sn<.54:return inner if t>.4 else bls
                if sn<.676:return lash if t>.31 else inner
                if sn<.804:return ivory
            return snow
        ear.patch(ep,epm,116,47,True,side<0)
        for j in range(22):
            t=.108+j*.017;f=U(.06,.43)
            a=ep(side*.058,t)
            b=a+V((side*U(.077,.226),-.147,f*.61))
            d=b+V((side*.063,-.08,f*.33))
            ear.cord([(*a,.075,.046),(*b,.036,.034),(*d,.001,.001)],ivory if j%3 else snow,Y,7,6)
        ear.skin('白狐 | 绒面 · 三角耳廓 '+('L' if side<0 else 'R'),c,head)
    lashes=Silk();eyes=Silk();pupils=Silk();edges=Silk()
    for side in [-1,1]:
        def lens(u,v,mode):
            x=.49+.76*u
            z=.006+.126*(u-.48)+.035*sin(1.21*pi*u)
            shape0=sin(pi*u)**.77
            if mode==0:
                z+=(-.106+.186*v)*shape0
                delta=.023+.062*sin(pi*v)*shape0
            elif mode==1:
                x=.538+.628*u
                z+=(-.053+.089*v)*shape0
                delta=.093+.026*sin(pi*v)*shape0
            else:
                x=.843+.066*u;z+=(-.035+.103*v)*shape0
                delta=.128
            return point(x*side,z,-delta)
        for i,node in enumerate((lashes,eyes,pupils)):
            node.patch(lambda u,v:lens(u,v,i),(lash,iris,black)[i],42,15,False,side<0)
        for type_ in [0,1]:
            rows=[]
            for x,z,w in [(.313,-.164,.001),(.456,-.082,.019),(.571,.001,.023),(.815,.123,.043),(1.08,.134,.029),(1.318,.169,.021),(1.441,.236,.001)]:
                if type_==1:z+=.043;w*=.57
                q=point(x*side,z,-(.044 if not type_ else .021))
                rows.append((*q,w,.71*w))
            lashes.cord(rows,lash if not type_ else ivory,Y,9,22)
        for k in range(6):
            x=1.04+.047*k
            z=.076+.021*k
            a=point(x*side,z,-.023)
            b=point((x+.098)*side,z+.083,-.022)
            d=point((x+.16)*side,z+.126,-.006)
            lashes.cord([(*a,.009),(*b,.005),(*d,.001)],lash,Y,5,5)
        q=point(side*.778,.052,-.141)
        pupils.orb(q,(.022,.021,.021),glint,12,7)
        for j in range(8):
            t=j/7;u=U(.23,.38)
            q=point(side*(.242+.18*t),-1.043+.137*t,-.015)
            b=q+V((side*u,-.026,.04+.072*t))
            d=b+V((side*U(.174,.483),U(-.044,.11),U(-.06,.22)))
            edges.cord([(*q,.0054),(*b,.0031),(*d,.00064)],ivory,Z,5,6)
    lashes.skin('白狐 | 眼线 · 狭长上挑眼角',c,head)
    eyes.skin('白狐 | 虹膜 · 朱红玻璃',c,head)
    pupils.skin('白狐 | 瞳孔 · 细瞳与眼灯',c,head)
    edges.skin('白狐 | 毛束 · 触须',c,head)
    g=Silk()
    snout=point(0,-1.027,-.028)
    def nose_shape(u,t):
        angle=tau*u;z=-cos(pi*t)
        return snout+V((sin(angle)*sin(pi*t)*(.197+.043*z),-cos(angle)*sin(pi*t)*.154,.163*z))
    g.patch(nose_shape,nose,64,28,True)
    for s in (-1,1):
        g.orb(snout+V((s*.089,-.133,.009)),(.047,.023,.027),black,18,10)
        q=snout+V((s*.128,-.075,.068))
        g.cord([(*q,.028),(*(q-X*s*.067-Y*.069),.018),(*(q-X*s*.11-Y*.074-Z*.052),.003)],nose,Z,8,11)
        runs=[]
        for x,z,w in [(0,-1.222,.016),(.12,-1.278,.014),(.285,-1.254,.019),(.437,-1.176,.017),(.661,-1.034,.006),(.76,-.999,.002)]:
            p=point(x*s,z,-.014);runs.append((*p,w))
        g.cord(runs,lip,Z,7)
    g.cord([(*(snout-Z*.151),.019),(*point(0,-1.14,-.012),.014),(*point(0,-1.229,-.011),.012)],lip,X,6)
    g.skin('白狐 | 鼻吻 · 鼻翼与唇弧',c,head)
    # A shallow eccentric platter beneath the lowered muzzle. Warm practical
    # glow follows the cue level. Its exact surface pattern is interpretive.
    dish=Silk()
    copper=mat('食盘 | 熟铜',(.383,.149,.033),.51,.32)
    gilt=mat('食盘 | 朱漆',(.508,.059,.007),.23,.27)
    fruit=mat('食盘 | 橙红面层',(.47,.043,.011),.08,.19)
    rind=mat('食盘 | 玻璃光带',(1.,.286,.029),glow=2.31)
    drive(rind.node_tree.nodes['Surface'].inputs[1],'default_value','2.9*main*amp',{'main':'main','amp':'power'})
    for i,(z0,z1,r0,r1,m) in enumerate([(.004,.052,.909,.964,copper),(.052,.174,.963,1.306,gilt),(.174,.242,1.306,1.337,rind),(.242,.265,1.337,1.315,copper),(.265,.343,1.295,1.322,rind),(.343,.37,1.322,1.298,gilt)]):
        dish.tube((0,0,z0),(0,0,z1),r0,m,112,r1)
    def treat(u,t):
        a=u*tau;rr=cos(t*pi*.5)*(1+.055*sin(7*a+1.2*t)+.024*sin(19*a-3*t))
        return (rr*1.13*cos(a),rr*1.018*sin(a),.342+.633*sin(t*pi*.5)+.074*sin(13*a+7*t)*t*(1.-t))
    dish.patch(treat,fruit,110,31,True,True)
    for j in range(12):
        a=j*tau/12
        for r0,r1 in [(.849,.984),(.994,1.034)]:
            q=V((cos(a),sin(a),.402))
            dish.tube(q-X*.014,q+Z*.019,.039,copper,8)
    stand=dish.skin('白狐 | 朱红发光食盘',c,pivot,(.383,-3.71,.057))
    stand.scale=(1.186,.681,1.);stand.rotation_euler.x=radians(6);stand.rotation_euler.z=radians(-11)
    # Torus-free, low-profile turntable under the form.
    g=Geo()
    darkalloy=mat('卧狐台 | 煤黑冲压板',(.017,.023,.031),.67,.387)
    foil=mat('卧狐台 | 抛光镍',(.284,.247,.221),.84,.212)
    for lo,hi,r0,r1,m in [(3.708,3.799,4.98,4.983,darkalloy),(3.799,3.837,4.998,5.003,foil),
                           (3.837,4.004,4.941,4.937,darkalloy),(4.004,4.057,4.989,4.974,foil),
                           (4.057,4.07,4.975,4.973,rub)]:
        g.tube((0,0,lo),(0,0,hi),r0,m,156,r1)
    for k in range(72):
        a=k*tau/72;n=V((cos(a),sin(a),0));v=Z.cross(n)
        p=n*4.947+3.934*Z
        g.tube(p,p+n*.024,.029,foil,7)
        if k%3==0:g.tube(p-v*.227+Z*.026,p+v*.227+Z*.026,.016,foil,6)
    g.finish('升降台 | 低台面与边条',c,liftbase)
    for j,(pos,target,col,ampl,radius) in enumerate([
        ((-3.4,-4.41,5.128),(-.85,-1.924,2.36),(1.,.849,.696),196.,3.4),
        ((2.5,-4.03,4.23),(0,-2.27,2.31),(.776,.896,1.),144.,3.2),
        ((.98,2.93,6.44),(.95,1.22,2.56),(.85,.909,1.),219.,3.1),
        ((.572,-4.11,1.19),(-.3,-2.28,1.68),(1.,.117,.026),63.,1.1)]):
        d=D.lights.new('卧狐 · 柔光 '+str(j),'AREA');d.energy=ampl;d.color=col;d.shape='DISK';d.size=radius
        unit=obj('卧狐 · 柔光 '+str(j),d,c,pivot,pos)
        unit.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
    for cam in list(sc.objects):
        if cam.type=='CAMERA' and cam.name.startswith('06 ·'):
            cam.name='06 · 动物世界 / 卧狐'
            cam.location=(2.2,-13.5,7.8)
            cam.rotation_euler=(V((0,-.2,6.11))-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.lens=38.
    sc['卧狐说明']='曲目《动物世界》中央蜷卧白狐。参考洛阳和杭州现场视角，背部、下方和灯具位置按比例推定。'
    report('Fox / '+str(sum(len(x.data.polygons) for x in c.objects if x.type=='MESH'))+' faces')

