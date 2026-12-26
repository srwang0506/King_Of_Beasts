"""Physical calibration of surfaces and house fixtures, after all practicals."""
def service_light():
    for sign in (-1,1):
        for s in (-1,1):
            ly=light('检修灯 | 叶片端子','AREA',(s*8.8,sign*11.1,24.75),(s*7.1,sign*14.9,22.7),(.78,.883,1),2020,2.3)
            performance_light(ly.data)
            rim=light('检修灯 | 轴承轮廓','AREA',(s*4.5,sign*12.82,20.62),(s*6.7,sign*14.95,23.2),(1,.57,.34),700,1.52)
            performance_light(rim.data)
service_light()


def real_surfaces():
    # Fine ground scatter and directionally brushed edges use scene metre coordinates.
    for material,lo,hi,frequency,cut,coat in [(deck,.135,.261,2.91,.0011,.284),
                (plate,.273,.42,12.6,.00066,.121),(metal,.188,.334,18.55,.000182,.137),
                (wall,.55,.82,2.21,.0091,0.),(route,.54,.85,4.5,.0044,0.),(roofmat,.36,.51,7.6,.0022,.057)]:
        nt=material.node_tree;l=nt.links.new;surf=nt.nodes['Surface']
        pos=addnode(nt,'ShaderNodeNewGeometry',-1170,0)
        scale=addnode(nt,'ShaderNodeVectorMath',-940,8);scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(1.,8.5 if material in (plate,metal) else 1.15,1.)
        l(pos.outputs['Position'],scale.inputs[0])
        noise=addnode(nt,'ShaderNodeTexNoise',-720,8)
        noise.inputs['Scale'].default_value=frequency
        noise.inputs['Detail'].default_value=2.75
        noise.inputs['Roughness'].default_value=.57
        l(scale.outputs[0],noise.inputs[0])
        remap=addnode(nt,'ShaderNodeMapRange',-441,48)
        remap.inputs[1].default_value=.245;remap.inputs[2].default_value=.755
        remap.inputs[3].default_value=lo;remap.inputs[4].default_value=hi
        l(noise.outputs[0],remap.inputs[0]);l(remap.outputs[0],surf.inputs['Roughness'])
        bump=addnode(nt,'ShaderNodeBump',-366,-297)
        bump.inputs['Distance'].default_value=cut;bump.inputs['Strength'].default_value=.41
        l(noise.outputs[0],bump.inputs['Height']);l(bump.outputs[0],surf.inputs['Normal'])
        surf.inputs['Coat Weight'].default_value=coat
        surf.inputs['Coat Roughness'].default_value=.176
real_surfaces()
def stadium_structure():
    # Stepped handrails, edge caps and recessed suite partitions in the three decks.
    jsl=group('01.3   斜坡扶手 · 看台包厢 · 检修栈道',frame)
    g=Geo();rng=random.Random(476)
    darkglass=mat('包厢 · 烟灰低反玻璃',(.019,.032,.059),.44,.28)
    inlet=mat('包厢 · 格栅铝',(.096,.105,.149),.63,.32)
    suite=[mat('包厢 · 透光玻璃 '+str(i),s,glow=.13) for i,s in enumerate([(.049,.073,.099),(.024,.043,.096),(.312,.213,.102),(.153,.208,.341)])]
    for k,(d,h,rows,step,dy) in enumerate([(0,2.25,19,.419,.86),(18.5,13.38,18,.48,.858),(36.55,25.07,16,.526,.86)]):
        outer=d+rows*dy;top=h+step*(rows-1)
        for j in range(40):
            t=j*tau/40
            n=radial(t,d);ax=Z.cross(n)
            for x in [-.638,.638]:
                a=bowl(t,d+.3,h)+x*ax
                b=bowl(t,d+(rows-1)*dy+.3,top)+x*ax
                for z,r in [(.482,.018),(.946,.027)]:
                    g.tube(a+Z*z,b+Z*z,r,metal,5)
                for u in range(0,rows,3):
                    p=a.lerp(b,u/(rows-1));g.tube(p-Z*.035,p+Z*.954,.022,inlet,5)
            # Shallow outer concourse glazing, framed in sections between the piers.
            for cut in range(12):
                t0=(j+cut/12)*tau/40;t1=(j+(cut+1)/12)*tau/40
                a=bowl(t0,outer+1.148,top);b=bowl(t1,outer+1.148,top)
                aa=a.lerp(b,.032);bb=b.lerp(a,.032)
                q=rng.random()
                m=suite[rng.randrange(0,4)] if q<.447 else darkglass
                for z,z1,col in [(.17,1.034,inlet),(1.08,2.333,m),(2.373,2.577,darkglass)]:
                    g.quad(aa+Z*z,bb+Z*z,bb+Z*z1,aa+Z*z1,col)
                g.tube(a,bowl(t0,outer+1.148,top+2.76),.044,inlet,5)
                p=bowl(t0,d-.15,h)
                g.tube(p+Z*.428,bowl(t1,d-.15,h+.428),.022,inlet,5)
                if cut%3==0:
                    for pos in (a.lerp(b,.5),):
                        ang=atan2(radial(t0).x,-radial(t0).y)
                        g.box(pos-Z*.31,(.336,.194,.517),plate,ang)
                        g.box(pos-Z*.244,(.327,.217,.065),cool if q<.3 else metal,ang)
        for z,r,offset,m in [(top+2.63,.061,outer+1.143,metal),(top+1.045,.064,outer+1.143,inlet),(h-.42,.162,d-.17,wall)]:
            contour(g,offset,z,r,m,264)
    g.finish('看台包厢 | 分段夹胶幕墙、梯道护栏与檐口',jsl)
    # Semi-recessed side fins and maintenance catwalks above the acoustic liner.
    g=Geo()
    for i in range(160):
        a=i*tau/160;b=(i+1)*tau/160
        p=roofp(a,.72)-Z*.54;q=roofp(b,.72)-Z*.54
        g.tube(p,q,.069,metal,5)
        for k in (.3,.82):
            pa=roofp(a,k)-Z*1.23;pb=roofp(b,k)-Z*1.23
            g.tube(pa,pb,.107,inlet,6);g.tube(pa,roofp(a,k),.043,metal,5)
        g.quad(roofp(a,.67)-Z*1.27,roofp(b,.67)-Z*1.27,roofp(b,.77)-Z*1.24,roofp(a,.77)-Z*1.24,plate)
        if i%2==0:
            n=radial(a,37);ax=Z.cross(n);pa=roofp(a,.855)-Z*1.84
            orientation=atan2(n.x,-n.y)
            g.box(pa,(3.37,1.16,.321),dark,orientation)
            for j in range(-3,4):
                eye=pa+ax*j*.425-Z*.2
                g.tube(eye,eye-n*.565-Z*.27,.136,plate,7)
                g.tube(eye-n*.565-Z*.27,eye-n*.607-Z*.288,.125,cool if j==0 else night,7)
            for s in (-1,1):g.tube(pa+ax*s*1.36,p+ax*s*1.36,.062,metal,5)
    g.finish('屋檐 | 内检修栈道与 80 组体育场照明',jsl)
stadium_structure()
def led_spill():
    # The central RGB observation drives low-power bounce light on nearby metal.
    for side in range(4):
        a=side*pi/2;ax=V((cos(a),sin(a),0));n=ax.cross(Z)
        dep=34. if side%2 else 15.5
        for pos in ((-8.,8.) if side%2 else (-22.,0.,22.)):
            pt=n*dep+ax*pos
            q=light('屏下反色 · 中央测光','AREA',pt+n*.42+Z*11.86,pt+n*3.+Z*2.93,(1.,.84,.68),5230,7.2)
            l=q.data;l.shape='RECTANGLE';l.size=10.8;l.size_y=2.11
            drive(q,'location','11.86+height+trim-.5*gap',{'height':'lift','trim':'z','gap':'gap'},2)
            for i,k in enumerate(MEASURED_KEYS[9:]):drive(l,'color','v',{'v':'out_'+k},i)
            drive(l,'energy',f'{l.energy}*level*screen*led*gain',{'level':'power','gain':'main','screen':'out_屏幕输出','led':'led'})
    # Regional audience pools fall on the seating bowl. The fader changes the source
    # tint as well as intensity, and the optical axes pivot with the score.
    for j in range(16):
        az=(j+.5)*tau/16;d=V((cos(az),sin(az),0))
        p=V((44.39*cos(az),24.35*sin(az),34.57))
        spot=light('远射 · 看台分区','SPOT',p,bowl(az,16,10),(.71,.88,1),66400,.24,13,timedcolor=secondary if j%3==1 else rgb)
        l=spot.data
        if field_names:
            drive(l,'energy',f'{l.energy}*level*gain*zone*(1.-quiet*.96)',{'level':'power','gain':'main','zone':'out_'+field_names[(j*3)%12],'quiet':'灯型_hush'})
        else:performance_light(l)
        drive(spot,'rotation_euler',f'{spot.rotation_euler.z}+.179*sin(.69*phi+{j*.328})',{'phi':'phase'},2)
led_spill()
report('Surface roughness, suite glazing, handrails, stadium catwalks and reflected colour')

