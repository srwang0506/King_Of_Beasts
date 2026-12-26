"""Live band stage props. All shapes are generated in metres, no extra files.
Run after base, stage, cast & extras. Show 28 holds all parts of the grand.
The visual details are a scenic interpretation, not a manufacturer specification.
"""
def build_bandplus():
    from math import sin,cos,pi,tau,atan2,sqrt,radians,exp
    from mathutils import Vector as V, Matrix as M
    import bpy, random
    D=bpy.data
    sc=bpy.context.scene
    X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
    rng=random.Random(8049)
    # Materials
    def newmat(name,clr,m=0,r=.4,coat=0,tex=None,power=0):
        ma=mat('乐器 / '+name,clr,m,r,power)
        if power:return ma
        t=ma.node_tree;b=t.nodes['Surface'];b.inputs['Coat Weight'].default_value=coat
        b.inputs['Coat Roughness'].default_value=.103
        if tex:
            scale,depth,mult=tex
            c=addnode(t,'ShaderNodeTexCoord',-1200,0)
            tr=addnode(t,'ShaderNodeVectorMath',-990,0);tr.operation='MULTIPLY';tr.inputs[1].default_value=scale
            n=addnode(t,'ShaderNodeTexNoise',-760,0);n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=3
            rc=addnode(t,'ShaderNodeValToRGB',-491,120)
            rc.color_ramp.elements[0].position=.31;rc.color_ramp.elements[1].position=.69
            rc.color_ramp.elements[0].color=(*(x*mult for x in clr),1);rc.color_ramp.elements[1].color=(*clr,1)
            bump=addnode(t,'ShaderNodeBump',-405,-211);bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=depth
            for f,tt in [(c.outputs['Object'],tr.inputs[0]),(tr.outputs[0],n.inputs[0]),(n.outputs['Fac'],rc.inputs['Fac']),(n.outputs['Fac'],bump.inputs['Height']),(bump.outputs[0],b.inputs['Normal']),(rc.outputs[0],b.inputs[0])]:t.links.new(f,tt)
        return ma
    black=newmat('黑钢',(.025,.031,.043),.55,.261)
    anod=newmat('阳极铝',(.126,.146,.171),.71,.241)
    gloss=newmat('钢琴漆 · 七层乌木',(.007,.008,.011),.18,.163,.69)
    gold=newmat('亮黄铜',(.85,.46,.122),.86,.188,.16)
    brass=newmat('琴架 · 砂金',(.79,.381,.092),.598,.347,.09,((960,960,960),.00021,.66))
    copper=newmat('低音弦 · 铜',(.607,.229,.081),.81,.24)
    chrome=newmat('镀铬',(.635,.666,.731),.91,.183,.16)
    iron=newmat('拉丝钢',(.29,.318,.34),.78,.29)
    white=newmat('白键 · 合成象牙',(.862,.827,.715),0,.258,.2)
    kbblack=newmat('黑键 · 乌木',(.009,.008,.01),.17,.28,.23)
    maple=newmat('云杉音板',(.62,.297,.091),.04,.357,.15,((208,5,144),.00025,.47))
    burl=newmat('弯板 · 胡桃',(.195,.049,.017),.084,.251,.4,((6,6,166),.00017,.29))
    felt=newmat('毡条 · 绛红',(.411,.004,.008),0,.74)
    leather=newmat('亚光皮革',(.034,.029,.029),.09,.433,.15,((930,930,930),.00092,.5))
    cab=newmat('箱体 · 颗粒漆',(.024,.029,.038),.21,.55,0,((484,484,484),.0018,.42))
    rubber=newmat('包胶',(.008,.011,.014),.05,.637)
    shell=newmat('鼓腔 · 虎纹枫木',(.505,.062,.018),.23,.232,.51,((22,22,96),.00041,.11))
    foil=newmat('镲片 · 锻打黄铜',(.862,.497,.125),.79,.317,.09,((167,167,167),.001,.68))
    film=newmat('鼓皮 · 磨砂',(.626,.608,.574),.19,.47)
    blue=newmat('曲线屏',(.051,.485,.874),power=1.54)
    amber=newmat('电平 · 琥珀',(1,.322,.057),power=1.52)
    green=newmat('电平 · 冰绿',(.057,.957,.54),power=1.36)
    led=newmat('待机 · 赤红',(.95,.012,.024),power=1.89)
    screen=newmat('液晶屏',(.003,.018,.049),power=.88)
    # Connected profile mesh helpers. Configurable bevel on selected parts only.
    class G(Geo):
        def loft(self,rings,m,cap=True):
            k=len(self.v);n=len(rings[0])
            for j,ring in enumerate(rings):
                self.v.extend(ring)
                if j==0:continue
                l=k+n*(j-1)
                for i in range(n):
                    a=l+i;b=l+(i+1)%n;self.face((a,b,b+n,a+n),m)
            if cap:
                self.face(tuple(reversed(range(k,k+n))),m);self.face(tuple(range(len(self.v)-n,len(self.v))),m)
        def circ(self,p,axis,height,rs,m,n=24):
            d=V(axis).normalized();xx=d.cross(Z if abs(d.z)<.9 else Y).normalized();yy=d.cross(xx)
            ring=[xx*cos(tau*i/n)+yy*sin(tau*i/n) for i in range(n)]
            self.loft([[V(p)+d*h+t*r for t in ring] for h,r in zip(height,rs)],m)
        def rim(self,p,axis,r,w,m,n=40,k=7):
            a=V(axis).normalized();xx=a.cross(Z if abs(a.z)<.9 else Y).normalized();yy=a.cross(xx)
            ring=[xx*cos(tau*i/n)+yy*sin(tau*i/n) for i in range(n)]
            self.loft([[V(p)+a*(w*sin(tau*i/k))+t*(r+w*cos(tau*i/k)) for t in ring]for i in range(k+1)],m,False)
        def flat(self,xy,low,high,m):
            self.loft([[(x,y,z) for x,y in xy] for z in [low,high]],m)
        def rbox(self,p,dim,r,m,n=4):
            x,y,z=p;a,b,c=[t*.5 for t in dim]
            self.flat([(x+i,y+j) for i,j in rect(a,b,min(a*.998,b*.998,r),n)],z-c,z+c,m)
        def strand(self,pts,w,m,n=8,samples=5):
            # Smooth paths with a continuous set of parallel-transported rings
            v=list(map(V,pts));arr=[]
            for i in range(len(v)-1):
                a,b,c,d=v[max(0,i-1)],v[i],v[i+1],v[min(len(v)-1,i+2)]
                for j in range(samples):
                    t=j/samples
                    arr.append(b+.5*((c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
            arr.append(v[-1]);rings=[]
            for i,p in enumerate(arr):
                a=(arr[min(i+1,len(arr)-1)]-arr[max(i-1,0)]).normalized()
                if i==0:xx=a.cross(Z if abs(a.z)<.9 else Y).normalized()
                else:xx=(xx-a*xx.dot(a)).normalized()
                yy=a.cross(xx)
                rings.append([p+w*(xx*cos(tau*j/n)+yy*sin(tau*j/n)) for j in range(n)])
            self.loft(rings,m)
        def rigid(self,start,p,rot):
            for i in range(start,len(self.v)):self.v[i]=rot@V(self.v[i])+V(p)
        def parts(self,name,cl,par,rounding=0,smooth=True):
            o=self.finish(name,cl,par)
            if smooth:
                o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),dtype=bool))
            if rounding:
                md=o.modifiers.new('高光边','BEVEL');md.width=rounding;md.segments=3;md.limit_method='ANGLE';md.angle_limit=.52;md.harden_normals=True;md.use_clamp_overlap=False
            if smooth or rounding:
                md=o.modifiers.new('切面法线','WEIGHTED_NORMAL');md.keep_sharp=True;md.weight=57
            return o
    def parent(name,cl,p=(0,0,0),a=0):
        e=obj(name,None,cl,None,p);e.rotation_euler.z=a;e.empty_display_size=.12
        return e
    def duplicate(ob,cl,par,name=None):
        copy=ob.copy()
        if name:copy.name=name
        cl.objects.link(copy);copy.parent=par
        return copy
    def reflector(cl,par,name,p,aim,clr,pwr,sx,sy):
        l=D.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.color=clr;l.energy=pwr
        o=obj(name,l,cl,par,p);o.rotation_euler=(V(aim)-V(p)).to_track_quat('-Z','Y').to_euler()
        return o
    def stamp(cl,par,label,pos,size,color,rot=(pi/2,0,0),spacing=1.35):
        t=D.curves.new('铭牌 / '+label,'FONT');t.body=label;t.align_x='CENTER';t.align_y='CENTER';t.size=size;t.space_character=spacing;t.extrude=.00036;t.bevel_depth=.00013;t.materials.append(color)
        o=obj('铭牌 / '+label,t,cl,par,pos);o.rotation_euler=rot;return o
    def black_after(i):return i<51 and i%7 not in (1,4)
    def keys(cl,par,y,z):
        # 52 shaped natural key levers and 36 separate accidental key caps.
        natural=G();acc=G();span=.02351
        for i in range(52):
            x=(i-25.5)*span;w=span*.5-.00045;l=x-w;r=x+w
            ll=l+(.00642 if i>0 and black_after(i-1) else 0);rr=r-(.00642 if black_after(i) else 0)
            pts=[(l,y),(r,y),(r,y+.049)]
            if rr<r:pts.append((rr,y+.049))
            pts.extend([(rr,y+.156),(ll,y+.156)])
            if l<ll:pts.extend([(ll,y+.049),(l,y+.049)])
            natural.flat(pts,z-.021,z,white)
            if black_after(i):
                cx=x+span*.5
                acc.loft([[(cx+a,y+.104+b,h) for a,b in rect(w0,.051,.0015,2)] for w0,h in [(.00629,z-.002),(.0052,z+.0126)]],kbblack)
        a=natural.parts('琴键 / 52 白键',cl,par,.00064);b=acc.parts('琴键 / 36 黑键',cl,par,.00064)
        return (a,b)
    def outline():
        pts=[(-.762,.007),(.762,.007),(.762,.61)]
        def arc(b,c,d,n):
            a=pts[-1]
            for i in range(1,n+1):
                t=i/n;u=1-t
                pts.append(tuple(a[j]*u**3+3*b[j]*t*u*u+3*c[j]*t*t*u+d[j]*t**3 for j in range(2)))
        arc((.762,1.41),(.133,1.14),(.019,1.966),23)
        arc((-.034,2.36),(-.136,2.50),(-.385,2.50),17)
        arc((-.658,2.50),(-.762,2.328),(-.762,2.151),15)
        return pts
    def inner(pts,d):
        pp=[]
        for i,p in enumerate(pts):
            l=(V(p)-V(pts[i-1])).normalized();r=(V(pts[(i+1)%len(pts)])-V(p)).normalized()
            n=(l+r)/(1+l.dot(r));pp.append((p[0]-n.y*d,p[1]+n.x*d))
        return pp
    def planked(geo,pts,d,h1,h2,ma):
        inside=inner(pts,d)
        geo.loft([[(x,y,z) for x,y in p] for p,z in [(pts,h1),(pts,h2),(inside,h2),(inside,h1),(pts,h1)]],ma,False)
    def piano_build():
        cl=group('12.1   钢琴 / 琴体 · 弦架 · 五金',instruments)
        par=parent('钢琴段总控 · 第 28 段',cl,(-1.28,-21.16,2.919),-.962)
        # Outer shell, inner lining, soundboard, bent rim
        g=G();pts=outline()
        g.flat(pts,.624,.688,gloss)
        planked(g,pts,.053,.683,1.005,gloss)
        planked(g,inner(pts,.052),.011,.689,1.004,burl)
        planked(g,inner(pts,-.002),.056,.643,.665,gloss)
        planked(g,inner(pts,-.003),.071,.999,1.011,gloss)
        g.flat(inner(pts,.06),.686,.753,maple)
        g.rbox((0,-.092,.65),(1.525,.324,.067),.018,gloss)
        for s in [-1,1]:
            x=.69*s
            g.rbox((x,-.115,.731),(.144,.269,.102),.015,gloss)
            g.rbox((x,-.213,.754),(.145,.061,.055),.013,gloss)
        g.rbox((0,-.236,.691),(1.271,.027,.021),.006,gloss)
        g.rbox((0,-.045,.798),(1.237,.050,.146),.012,gloss)
        g.rbox((0,-.04,.871),(1.262,.078,.018),.009,gloss)
        g.rbox((0,-.081,.718),(1.244,.017,.039),.005,gloss)
        g.parts('三角钢琴 · 88 键与踏板',cl,par,.0028)
        g=G();g.box((0,-.078,.749),(1.22,.013,.018),felt)
        g.box((0,-.247,.688),(1.38,.005,.0045),gold)
        g.box((0,-.0736,.856),(1.213,.002,.0017),gold)
        g.box((0,-.071,.786),(1.212,.003,.0022),gold)
        for x in [-.675,.675]:
            g.box((x,-.244,.765),(.055,.013,.003),brass)
            for j in (-1,1):g.tube((x+j*.02,-.245,.767),(x+j*.02,-.245,.769),.0027,gold,10)
        g.parts('键床 / 红毡 · 黄铜收边',cl,par)
        stamp(cl,par,'A U R E A',(0,-.0709,.818),.0268,gold,spacing=1.28)
        keys(cl,par,-.230,.742)
        # Open lid rotates about the left long edge with a separate folded flap.
        g=G();lid=inner(pts,-.015)
        def flap(geo,shape,z,w,material):
            n=len(geo.v);geo.flat(shape,z,z+w,material)
            for i in range(n,len(geo.v)):
                x,y,h=geo.v[i];geo.v[i]=(-.778+(x+.778)*cos(.529)-(h-1.021)*sin(.529),y,1.021+(x+.778)*sin(.529)+(h-1.021)*cos(.529))
        flap(g,lid,1.024,.024,gloss)
        flap(g,inner(lid,.011),1.019,.007,burl)
        flap(g,[(-.775,.013),(.773,.013),(.773,.299),(-.775,.299)],1.05,.024,gloss)
        g.parts('琴盖 / 弧面与折页',cl,par,.0021)
        g=G()
        for y in [.164,.887,1.783,2.071]:
            g.box((-.766,y,.993),(.009,.074,.031),gold)
            g.tube((-.775,y-.041,1.019),(-.775,y+.041,1.019),.0087,gold,24)
            for t in [-.027,0,.027]:
                g.tube((-.775,y+t-.0013,1.019),(-.775,y+t+.0013,1.019),.0089,bronze,16)
            for t in [-.023,.023]:g.tube((-.77,y+t,.991),(-.772,y+t,.991),.0038,brass,8)
        g.box((.666,.531,1.01),(.059,.069,.008),gold)
        a=V((.672,.532,1.014));b=V((.326,.642,1.666))
        g.tube(a,b,.018,gloss,28,.0135)
        for k in [0,.84,.96]:
            g.tube(a.lerp(b,k),a.lerp(b,k+.038),.0194 if not k else .0148,gold,24)
        g.orb(b,(.026,.024,.02),gold,20)
        g.parts('琴盖 / 五金 · 支杆',cl,par)
        # Gold plate, ebony dampers, bass string crossover, agraffes and bridge pins
        g=G();planked(g,inner(pts,.064),.044,.781,.849,brass)
        g.box((0,.194,.831),(1.38,.155,.038),brass)
        for x,y in [(-.61,2.12),(-.46,2.30),(-.17,1.79),(.218,1.21),(.631,.938)]:
            start=V((x,.265,.899));end=V((x*.97-.011,y,.899))
            g.tube(start,end,.014,brass,18,.017)
            for t in [start,end]:g.tube((t.x,t.y,.739),t,.022,gold,16)
        for i in range(9):
            x=(i-4)*.145
            g.tube((x,.19,.848),(x,.19,.861),.042,black,30)
            g.rim((x,.19,.861),Z,.042,.004,gold,36)
        g.parts('铁板 / 九处音孔 · 加强筋',cl,par)
        g=G()
        for i in range(88):
            q=i/87;x0=-.574+1.147*q
            length=2.034-1.49*q**.78
            x1=x0+.159*(1-q) if i<25 else x0-.123*(1-q)
            z=.884 if i<25 else .865
            n=1 if i<12 else 2 if i<25 else 3
            for j in range(n):
                dd=(j-(n-1)*.5)*.00367
                p=V((x0+dd,.091+.011*j,z));pp=V((x1+dd,.277+length,z))
                g.tube(p,pp,.00103 if i<25 else .00052,copper if i<25 else chrome,5)
                for pin in (p,pp):
                    g.tube((pin.x,pin.y,pin.z-.027),(pin.x,pin.y,pin.z+.012),.0026,iron,6)
                    g.tube((pin.x,pin.y,pin.z+.011),(pin.x,pin.y,pin.z+.014),.00274,gold,4)
            if i<73:
                g.box((x0,.388,z+.008),(.011,.081,.018),kbblack)
                g.box((x0,.388,z+.017),(.0095,.076,.003),felt)
        g.parts('音板 / 227 根琴弦 · 弦轴和制音器',cl,par,0,False)
        # Adjustable slotted sheet desk
        g=G()
        for x in [-.54,.54]:
            g.box((x,.11,1.005),(.029,.163,.028),gloss)
            g.tube((x-.019,.088,1.019),(x+.019,.088,1.019),.009,gold,20)
        g.box((0,.06,1.031),(1.119,.088,.026),gloss)
        g.box((0,.025,1.044),(1.093,.006,.003),gold)
        k=len(g.v)
        g.box((0,0,.207),(1.098,.019,.042),gloss)
        g.box((0,0,.034),(1.098,.021,.064),gloss)
        for x in [-.534,-.369,-.206,-.052,.052,.206,.369,.534]:
            g.box((x,0,.123),(.031,.018,.153),gloss)
        g.rigid(k,(0,.088,1.025),M.Rotation(-.265,3,'X'))
        g.parts('琴谱架 / 八档透空',cl,par,.0035)

        g=G()
        for x,y in [(-.649,-.012),(.649,-.012),(-.362,2.25)]:
            g.loft([[(x+i,y+j,h) for i,j in rect(r,r,.009,4)] for h,r in [(.096,.036),(.16,.032),(.52,.055),(.579,.066),(.624,.076)]],gloss)
            for z,r in [(.123,.039),(.54,.062),(.589,.072)]:g.rbox((x,y,z),(2*r,2*r,.008),.01,gold)
            g.box((x,y,.088),(.081,.078,.027),gold)
            for side in [-1,1]:
                w=x+.033*side
                g.tube((w-.012,y,.04),(w+.012,y,.04),.039,gold,32)
                g.rim((w,y,.04),X,.036,.005,rubber,24)
                g.tube((w-.014,y,.04),(w+.014,y,.04),.015,bronze,20)
        for s in (-1,1):
            g.box((s*.091,.099,.372),(.043,.065,.551),gloss)
            g.tube((s*.079,.099,.122),(s*.173,.631,.635),.01,gold,12)
        g.rbox((0,.094,.132),(.256,.111,.094),.023,gloss)
        for s in (-1,0,1):
            x=s*.052
            g.tube((x,.09,.122),(x,.09,.651),.0086,gold,16)
            g.tube((x,.07,.109),(x,-.102,.082),.011,gold,18)
            g.orb((x,-.118,.08),(.022,.051,.011),gold,22,10)
        g.parts('琴腿 / 三踏板与双联轮',cl,par,.00091)
        g=G()
        for s in (-1,1):
            for d in (-1,1):
                x=s*.317;y=-.71+.158*d
                g.box((x,y,.205),(.045,.045,.41),gloss)
                g.box((x,y,.019),(.049,.049,.029),gold)
            g.tube((s*.34,-.71,.397),(s*.391,-.71,.397),.032,black,22)
        g.rbox((0,-.71,.402),(.725,.408,.076),.022,gloss)
        g.rbox((0,-.71,.457),(.742,.414,.075),.043,leather)
        g.parts('琴凳 / 皮垫与调节轮',cl,par,.009)
        g=G()
        for j in range(4):
            for i in range(7):
                x=(i-3)*.093;y=-.71+(j-1.5)*.09
                g.orb((x,y,.4947),(.0075,.0075,.002),rubber)
        g.ring([(x,y-.71,.464) for x,y in rect(.372,.208,.043)],.0019,leather,6)
        g.parts('琴凳 / 缝边与皮扣',cl,par)
        reflector(cl,par,'钢琴 / 柔光',(-2,-1,3),(0,0,.9),(.62,.76,1),38,2.2,.36)
        reflector(cl,par,'钢琴 / 琴弦',(1.72,1.6,2.1),(0,1,.8),(1,.76,.42),43,.21,2.1)
        drive(par,'location','2.919 - 14*(1-max(is_on,manual))',{'is_on':'grand','manual':'keys'},2)
    piano_build()
    bcl=next((c for c in D.collections if c.name.startswith('02.1   ')),sc.collection)
    drumcl=group('02.11   鼓组 / 悬挂鼓 · 镲架 · 收音',bcl)
    def stand(g,x,y,z,r=.31):
        p=V((x,y,0))
        g.circ(p,Z,[.066,.345,.35,z],[.012,.012,.009,.009],chrome,16)
        for h in [.103,.253,.322,z-.049]:
            g.tube(p+Z*h,p+Z*(h+.024),.017,anod,14)
            g.tube(p+Z*(h+.013),p+Z*(h+.013)+X*.027,.004,chrome,10)
            g.box(p+Z*(h+.013)+X*.027,(.005,.026,.01),chrome)
        for i in range(3):
            a=tau*i/3+.21;t=V((cos(a),sin(a),0));f=p+t*r+Z*.015
            g.tube(p+Z*.25,f,.008,chrome,10)
            g.tube(p+Z*.105,p+Z*.118+t*r*.56,.0055,iron,8)
            g.tube(f-t*.019,f+t*.019,.016,rubber,10)
    def drums():
        par=parent('架子鼓 / 总控',drumcl,(18,5.43,2.91))
        g=G();g.rbox((0,.1,.008),(2.43,1.97,.016),.07,cab)
        g.ring([(x,y+.1,.016) for x,y in rect(1.195,.966,.056)],.0026,anod,5)
        g.parts('鼓毯 / 防滑边',drumcl,par,0,False)
        def drum(name,pos,r,h,slope=0,kick=False):
            g=G();b=h/2
            g.tube(-Z*b,Z*b,r,shell,56)
            for side in [-1,1]:
                p=Z*b*side
                g.tube(p,p+Z*side*.004,r-.004,rubber if kick else film,56)
                g.rim(p,Z,r,.009,chrome,64)
                g.rim(p-Z*side*.012,Z,r+.001,.005,anod,64)
                g.rim(p+Z*side*.009,Z,r,.005,chrome,64)
                for i in range(10 if kick else 8):
                    a=tau*i/(10 if kick else 8)+.17;t=V((cos(a),sin(a),0))
                    q=p+t*(r+.011)
                    g.tube(q+Z*(side*.013),q-Z*side*h*.36,.003,chrome,8)
                    g.tube(q+Z*(side*.005),q+Z*(side*.014),.0057,iron,6)
                    g.tube(q-Z*(side*h*.21),q-Z*side*h*.37,.009,chrome,10)
                    g.tube(q-Z*(side*h*.29),q-Z*side*h*.29-t*.016,.012,anod,12)
                if kick:
                    g.rim(p+Z*side*.004,Z,r-.013,.0026,brass,56)
            g.box((0,-r-.002,0),(.048,.005,.031),gold)
            g.box((0,-r-.006,0),(.042,.004,.024),black)
            if kick:
                g.tube((.138,-.09,b+.005),(.138,-.09,b+.008),.052,black,32)
                g.rim((.138,-.09,b+.008),Z,.052,.004,iron,40)
                g.rim((0,.132,b+.009),Z,.061,.0019,white,44)
                for i in range(7):
                    t=(i-3)*.01
                    g.box((t,.132,b+.009),(.004,.066-.01*abs(i-3),.002),white)
            o=g.parts(name,drumcl,par);o.location=pos;o.rotation_euler.x=radians(slope)
        drum('01 / 22 英寸底鼓',(0,-.175,.322),.2794,.451,90,True)
        drum('02 / 10 英寸通鼓',(-.152,-.086,.811),.127,.19,19)
        drum('03 / 12 英寸通鼓',(.164,-.087,.792),.1524,.218,19)
        drum('04 / 14 英寸军鼓',(.308,.292,.664),.1778,.133,7)
        drum('05 / 16 英寸落地鼓',(-.51,.194,.531),.203,.369)
        g=G();g.tube((0,-.031,.566),(0,-.031,.765),.018,chrome,18)
        for s in (-1,1):
            g.tube((0,-.031,.721),(s*.155,-.054,.739),.016,chrome,20)
            g.tube((s*.265,-.277,.286),(s*.395,-.348,.03),.01,chrome,12)
            g.orb((s*.395,-.348,.029),(.022,.023,.014),black)
        for i in range(3):
            a=tau*i/3;q=V((-.51,.194,0))+V((cos(a),sin(a),0))*.223
            g.tube(q+.023*Z,q+.531*Z,.008,chrome,12)
            g.tube(q+.018*Z,q+.041*Z,.013,rubber,10)
        stand(g,.308,.292,.59,.163)
        g.rbox((0,.186,.047),(.079,.237,.018),.031,anod)
        g.tube((0,.108,.054),(0,.075,.26),.005,chrome,12)
        g.orb((0,.075,.27),(.031,.027,.031),felt,14)
        for i in range(2):
            g.tube((-.08+i*.049,.354,.158),(.155+i*.035,.24,.37),.0057,maple,10)
        g.parts('鼓架 / 连接臂 · 底鼓踏板',drumcl,par)
        for n,(x,y,z,r,ax,ay) in enumerate([(-.75,-.19,1.033,.251,11,-9),(-.51,-.54,1.29,.217,17,-13),(.55,-.448,1.271,.224,14,14),(.697,.093,.978,.178,3,0),(-.14,-.517,1.11,.126,10,2)]):
            g=G();stand(g,x,y,z,.236);p=V((x,y,z));k=len(g.v)
            for delta in ([0,-.026] if n==3 else [0]):
                g.circ((0,0,delta),Z,[0,.007,.022,.049,.058,.061],[r,r*.88,r*.34,r*.198,.017,.007],foil,64)
                for i in range(3):
                    g.rim((0,0,delta+.006+i*.0042),Z,r*(.895-i*.156),.00092,brass,64,4)
            g.tube((0,0,.054),(0,0,.091),.006,iron,12)
            g.tube((0,0,.061),(0,0,.077),.016,rubber,14)
            g.box((0,0,.086),(.042,.009,.009),chrome)
            g.rigid(k,p,M.Rotation(radians(ay),3,'Y')@M.Rotation(radians(ax),3,'X'))
            g.parts(['叮叮镲','碎音镲 1','碎音镲 2','双层踩镲','水镲'][n],drumcl,par)
        g=G()
        for s in (-1,1):
            p=V((.94*s,-.54,1.391));q=p+V((-.47*s,.271,.241))
            stand(g,p.x,p.y,p.z,.259)
            g.tube(p.lerp(q,-.32),q,.008,iron,12)
            g.tube(p.lerp(q,-.37),p.lerp(q,-.17),.022,rubber,12)
            g.tube(q,q-Z*.119,.012,black,16);g.tube(q-Z*.103,q-Z*.129,.013,chrome,16)
            g.strand([q-Z*.01,q+Z*.056,p+Z*.03,p-Z*.24,p-Z*1.23,(s*1.14,-.456,.032),(s*1.23,.212,.024),(s*1.226,1.1,.013)],.0037,rubber)
        g.parts('鼓组 / 左右吊麦 · 走线',drumcl,par)
        reflector(drumcl,par,'鼓组 / 后缘',(-.95,.976,2.495),(0,0,.78),(.32,.59,1),28,1.9,.136)
        reflector(drumcl,par,'鼓组 / 前缘',(1.32,-1.06,2.3),(0,0,.68),(1,.715,.481),28,1.6,.234)
    drums()
    keycl=group('02.12   键盘与话筒架',bcl)
    def keyboards():
        orig=None
        for x in [-26.2,-23,23,26.2]:
            # Key bed faces the player standing at y=6.65.
            par=parent('键盘 / '+str(x),keycl,(x,6.13,2.909),pi)
            if orig:
                for piece in orig:duplicate(piece,keycl,par)
                continue
            g=G()
            for d in [-1,1]:
                x=.465*d
                for z in [.026,.909]:
                    g.tube((x,-.239,z),(x,.238,z),.023,black,16)
                    for s in [-1,1]:g.tube((x,.186*s,z),(x,.246*s,z),.026,rubber,18)
                for s in [-1,1]:
                    g.tube((x,.144*s,.024),(-x,.144*s,.911),.015,black,14)
                    g.tube((x,.144*s,.024),(x,.144*s,.111),.008,chrome,12)
                    g.tube((0,.126*s,.465),(0,.181*s,.465),.053,anod,16)
                    g.tube((0,.18*s,.465),(0,.197*s,.465),.024,black,8)
            g.rbox((0,0,.958),(1.459,.377,.055),.03,black)
            g.rbox((0,.082,1.009),(1.458,.21,.079),.018,cab)
            for s in [-1,1]:
                g.rbox((.675*s,-.038,1.001),(.122,.291,.059),.01,black)
                g.rbox((.723*s,-.017,1),(.021,.353,.088),.007,shell)
            g.parts('电钢 / 框体与双叉架',keycl,par,.0025)
            keys(keycl,par,-.176,1.009)
            g=G()
            for s in [-1,1]:
                for j in range(12):
                    x=s*(.192+j*.041)
                    g.box((x,.046,1.049),(.004,.063,.001),anod)
                    g.box((x,.046+.021*sin(3*j+s),1.056),(.014,.013,.013),iron)
                    g.tube((x,.13,1.048),(x,.13,1.069),.008,black,12)
                    g.box((x,.118,1.067),(.003,.009,.004),white)
                    g.box((x,.098,1.051),(.011,.008,.004),[blue,green,led,amber][j%4])
            g.rbox((0,.074,1.052),(.271,.141,.009),.011,anod)
            g.box((0,.074,1.057),(.241,.118,.003),screen)
            for k in range(29):
                f=.013+.063*abs(sin(k))
                g.box((-.111+k*.0079,.032+f*.5,1.059),(.0049,f,.001),[green,blue,amber][k%3])
            for i in range(7):
                g.tube((.276+i*.031,.183,1.01),(.276+i*.031,.196,1.01),.009,iron,14)
                g.tube((.276+i*.031,.196,1.01),(.276+i*.031,.197,1.01),.006,rubber,12)
            for i in range(2):
                g.strand([(.276+i*.031,.193,1.01),(.26,.245,.991),(.213,.217,.604),(.47,.239,.04),(.67,.31,.012),(.792,-.212,.015),(.862,-.99,.011)],.0043,black)
            g.parts('电钢 / 旋钮 · 推子 · 音频接口',keycl,par)
            stamp(keycl,par,'STAGE 88',(-.337,.188,1.015),.033,white,(pi/2,0,pi))
            orig=list(par.children)
    keyboards()
    def microphones():
        src=None
        for sx in [-1,1]:
            for i in range(3):
                x=sx*(19.5+4*i);par=parent('话筒 / '+str(x),keycl,(x,9.43,2.913),pi)
                if src:
                    for o in src:duplicate(o,keycl,par)
                    continue
                g=G();stand(g,0,0,1.385,.289)
                g.tube((-.027,0,1.385),(.027,0,1.385),.039,black,20)
                g.box((-.033,0,1.385),(.021,.068,.02),anod)
                p=V((0,0,1.385));q=V((0,-.394,1.502))
                g.tube(p.lerp(q,-.69),q,.008,black,14)
                g.tube(p.lerp(q,-.712),p.lerp(q,-.551),.023,rubber,18)
                g.tube(q,q+Z*.057,.009,anod,12)
                a=q+V((0,.107,.037));b=q+V((0,-.133,.09));t=(b-a).normalized()
                g.tube(a,b,.015,black,24,.021);g.tube(q+Z*.062,q+Z*.062-t*.035,.023,anod,20)
                g.orb(b,(.028,.033,.028),iron,22,15)
                g.rim(b,t,.0286,.002,chrome,30)
                g.tube(b-.041*t,b-.033*t,.022,chrome,24)
                g.strand([a,a-t*.072,p+Z*.047,p-Z*.19,(.014,.014,.26),(.1,.01,.022),(.38,.052,.005),(.664,-.21,.009)],.0037,rubber)
                o=g.parts('吊臂 / 配重 · 麦夹 · 网罩',keycl,par);src=[o]
    microphones()
    # Perimeter foldback. One shared wedge design with two planes of protective grille,
    # recessed transducers, side handles and a cable loom. Local -Y points at stage.
    front=group('02.13   台口返听 / 双向 22 组',bcl)
    def monitor():
        original=None
        for row in (-1,1):
            for j in range(-5,6):
                par=parent('返听箱 / '+('南' if row<0 else '北')+' %02d'%(j+6),front,(j*6.8,row*23.83,2.911),pi if row<0 else 0)
                if original:
                    for elem in original:duplicate(elem,front,par)
                    continue
                g=G()
                yz=[(-.26,.018),(.206,.018),(.253,.084),(.253,.254),(.153,.349),(.09,.349),(-.26,.055)]
                g.loft([[(x,y,z) for y,z in yz] for x in (-.375,.375)],cab)
                for s in [-1,1]:
                    for t in [-1,1]:g.rbox((s*.323,t*.141,.014),(.069,.069,.028),.014,rubber)
                    g.box((s*.375,.091,.166),(.009,.164,.088),black)
                    g.box((s*.38,.091,.166),(.008,.134,.067),rubber)
                    g.tube((s*.386,.026,.166),(s*.386,.154,.166),.012,black,20)
                    g.box((s*.26,.254,.161),(.143,.012,.062),anod)
                    g.box((s*.26,.261,.161),(.139,.009,.057),rubber)
                    for dx in [-.032,.032]:
                        x=s*.26+dx
                        g.tube((x,.264,.161),(x,.269,.161),.017,iron,12)
                        g.tube((x,.269,.161),(x,.271,.161),.012,black,12)
                g.parts('箱体 / 双侧提手 · 连接板',front,par,.00244)
                g=G();g.box((0,0,.004),(.706,.435,.009),rubber)
                for x in [-.178,.178]:
                    g.circ((x,0,.011),Z,[0,.003,.013,.017],[.157,.149,.084,.045],black,48)
                    g.rim((x,0,.013),Z,.143,.0085,anod,40)
                    g.rim((x,0,.014),Z,.153,.0031,iron,40)
                    g.orb((x,0,.013),(.049,.049,.015),rubber,22,8)
                for i in range(82):
                    x=(i-40.5)*.0084
                    g.tube((x,-.195,.032),(x,.195,.032),.0016,black,6)
                for i in range(48):
                    y=(i-23.5)*.008
                    g.tube((-.343,y,.033),(.343,y,.033),.00145,black,6)
                for s in [-1,1]:
                    g.box((.348*s,0,.026),(.021,.436,.027),cab)
                    g.box((0,.206*s,.026),(.691,.024,.027),cab)
                    for j in range(-2,3):
                        q=V((s*.348,j*.09,.039))
                        g.tube(q,q+Z*.0018,.0039,anod,8)
                g.box((0,-.164,.036),(.065,.029,.005),black)
                for i in range(7):
                    g.box(((i-3)*.005,-.164,.039),(.0024,.019-abs(3-i)*.003,.001),iron)
                g.rigid(0,(0,-.085,.202),M.Rotation(atan2(.294,.35),3,'X'))
                g.box((0,.257,.143),(.108,.009,.036),black)
                for i in range(3):
                    g.tube((.021*(i-1),.261,.143),(.021*(i-1),.266,.143),.0027,[green,anod,anod][i],8)
                g.strand([(.292,.264,.161),(.302,.333,.148),(.409,.351,.028),(.542,.302,.011),(.613,.147,.01),(.908,.041,.011)],.0052,rubber,8)
                g.tube((.292,.269,.161),(.292,.326,.161),.0112,black,12)
                g.parts('返听 / 双振膜 · 金属护网 · 接线',front,par)
                original=list(par.children)
    monitor()
    print('BANDPLUS | 1 grand · 5 drums · 5 cymbal stands · 4 keyboards · 6 mics · 22 wedges',flush=True)
