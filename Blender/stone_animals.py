"""Stage-end animal studies. Real reference shows two distant full bodies.
Repose the licensed quadrupeds per vertex while retaining their skin and UVs.
"""
def read_positions(ob):
    v=np.empty((len(ob.data.vertices),3),'f');ob.data.vertices.foreach_get('co',v.ravel())
    return v
def update_positions(ob,v):
    me=ob.data;me.vertices.foreach_set('co',v.astype('f').ravel());me.update()
    if me.has_custom_normals:me.normals_split_custom_set_from_vertices([(0,0,0)]*len(v))
def eased(x):
    t=np.clip(x,0,1)
    return t*t*(3.-2*t)
def lift_trunk(ox):
    p=read_positions(ox);x,y,z=p.T.copy()
    def bend(mask,old,target,factor,rxy):
        ix=np.flatnonzero(mask)
        vals=p[ix,1:3].astype('d')
        def table(a):
            x=np.arange(len(a))
            s=np.linspace(0.,len(a)-1,(len(a)-1)*24+1)
            return np.asarray([profile_at([(i,*r) for i,r in enumerate(a)],v) for v in s])
        old=table(old);target=table(target)
        def axes(q):
            a=np.gradient(q,axis=0);a/=np.maximum(np.linalg.norm(a,axis=1),1e-8)[:,None]
            return a,np.stack((a[:,1],-a[:,0]),1)
        ta,na=axes(old);tb,nb=axes(target)
        # Closest centreline sample, followed by a continuous segment projection.
        index=np.zeros(len(ix),dtype='i')
        for j in range(0,len(ix),1500):
            sl=slice(j,min(j+1500,len(ix)))
            a=vals[sl,None,:]-old[None,:,:]
            index[sl]=np.argmin(np.einsum('ijk,ijk->ij',a,a),axis=1)
        offset=vals-old[index];dn=np.sum(offset*na[index],axis=1)
        dt=np.sum(offset*ta[index],axis=1)
        scale=factor[ix]
        front=target[index]+(dn*rxy)[:,None]*nb[index]+dt[:,None]*tb[index]
        p[ix,1:3]=vals*(1.-scale[:,None])+front*scale[:,None]
        p[ix,0]*=1.+(rxy-1.)*scale
    trunk=(np.abs(x)<.279)&(y< -1.731)&(z<2.111)
    # The original trunk hangs down and curls back under the chin. Re-route the
    # centreline through an upturned hook, leaving the attachment near the brow.
    old=[(-2.198,2.091),(-2.207,1.932),(-2.256,1.777),(-2.308,1.56),(-2.345,1.329),
         (-2.354,1.113),(-2.349,.904),(-2.321,.731),(-2.259,.592),(-2.162,.498),
         (-2.037,.471),(-1.954,.51),(-1.947,.586),(-1.981,.651)]
    new=[(-2.198,2.091),(-2.218,1.939),(-2.36,1.858),(-2.586,1.846),(-2.849,1.929),
         (-3.047,2.085),(-3.137,2.317),(-3.119,2.549),(-2.988,2.729),(-2.807,2.787),
         (-2.66,2.736),(-2.601,2.622),(-2.624,2.518),(-2.704,2.458)]
    fade=eased((2.083-z)/.341)*(1.-eased((y+2.123)/.186)*eased((z-.92)/.41))
    bend(trunk,old,new,fade,1.146)
    tusk=(np.abs(x)>.269)&(y< -1.936)&(z<1.927)
    bend(tusk,[(-2.157,1.925),(-2.156,1.79),(-2.224,1.646),(-2.305,1.533),(-2.429,1.441),(-2.574,1.388),(-2.75,1.365)],
              [(-2.157,1.925),(-2.19,1.799),(-2.367,1.695),(-2.576,1.651),(-2.816,1.673),(-3.071,1.777),(-3.32,1.964)],
              eased((1.917-z)/.266),1.13)
    # Ear fan opening at each side of the head.
    f=eased((np.abs(x)-.551)/.638)*eased((z-1.756)/.761)*eased((-y+.105)/.645)
    p[:,0]*=1.+.172*f;p[:,1]-=.225*f;p[:,2]-=.071*f
    update_positions(ox,p)
    iv=mat('立象 | 象牙',(.949,.879,.619),.296,.31)
    ox.data.materials.append(iv)
    ids=np.empty((len(ox.data.polygons),3),'i');ox.data.loops.foreach_get('vertex_index',ids.ravel())
    subset=(tusk&(y< -2.084)&(z<1.73))[ids].all(1)
    ox.data.polygons.foreach_set('material_index',subset.astype(np.int32));ox.data.update()
    # Separate web-compatible ivory sheath around the upturned ivory tips.
    g=Silk()
    for sign in (-1,1):
        g.cord([(sign*.353,-2.201,1.763,.082),
                (sign*.396,-2.387,1.69,.096),(sign*.432,-2.584,1.641,.084),
                (sign*.451,-2.844,1.668,.073),(sign*.459,-3.084,1.776,.052),
                (sign*.455,-3.252,1.891,.029),(sign*.449,-3.349,1.993,.001)],iv,X,29,34)
    g.skin('立象 | 象牙双弧',ox.users_collection[0],ox)
    ox['网页底色']=[.37,.651,.594]
def lift_lion(ob):
    p=read_positions(ob);x,y,z=p.T.copy()
    # Raise the muzzle slightly and turn it towards centre stage. Tail tuft
    # is raised clear of the ledge; keeping UVs retains fine mane relief.
    a=eased((-y-.475)/.664)*eased((z-.594)/.454)
    yy=(y+.766)*np.cos(.206*a)+(z-1.17)*np.sin(.206*a)
    zz=-(y+.766)*np.sin(.206*a)+(z-1.17)*np.cos(.206*a)
    p[:,1]=yy*np.cos(-.321*a)+(x+.404)*np.sin(-.321*a)-.766
    p[:,0]=(x+.404)*np.cos(-.321*a)-yy*np.sin(-.321*a)-.404
    p[:,2]=zz+1.17
    k=eased((y-.829)/.563)
    p[:,2]+=.259*k;p[:,0]-=.169*k;p[:,1]+=.061*k
    update_positions(ob,p)
    ob['网页底色']=[.877,.624,.244]
def outer_plinths(rows):
    graphite=mat('侧台 | 哑黑折板',(.018,.021,.024),.17,.694)
    cap=mat('侧台 | 磨砂金属',(.073,.09,.112),.76,.279)
    trim=mat('侧台 | 压铸铝',(.29,.321,.325),.68,.336)
    lightmat=mat('侧台 | 近白色点灯',(1.,.922,.747),glow=7.4)
    drive(lightmat.node_tree.nodes['Surface'].inputs[1],'default_value','13.4*level*gain',{'level':'power','gain':'main'})
    rng=random.Random(735)
    stone=[mat('岩台 | 石英岩 %d'%i,v,.146,.724) for i,v in enumerate([(.204,.177,.136),(.262,.239,.187),(.127,.124,.111),(.148,.136,.111),(.189,.158,.137)])]
    def boulder(g,loc,length,width,height,seed):
        cx,cy,cz=loc;n=21;offset=len(g.v)
        origin=[rng.uniform(.846,1.127) for i in range(n)]
        for j,(f,r) in enumerate([(0,.89),(.349,1.),(.713,.933),(.954,.77),(1.,.342)]):
            for i in range(n):
                a=tau*(i+.13*(j%2))/n+seed
                q=origin[i]*rng.uniform(.93,1.068)
                h=f+rng.uniform(-.042,.044)
                g.v.append((cx+r*length*q*cos(a),cy+r*width*q*sin(a),cz+h*height))
            if j:
                for i in range(n):
                    a=offset+(j-1)*n+i;b=offset+(j-1)*n+(i+1)%n
                    g.face((a,b,b+n),rng.choice(stone));g.face((a,b+n,a+n),rng.choice(stone))
        g.face(tuple(range(offset+4*n,offset+5*n)),stone[0])
    for k,(c,par) in enumerate(rows):
        g=Geo()
        for low,high,r0,r1,m in [(.02,.124,7.426,7.493,graphite),(.124,.194,7.509,7.509,cap),
            (.194,1.826,7.361,7.361,graphite),(1.826,2.067,7.531,7.514,cap),
            (2.067,2.142,7.554,7.571,graphite),(2.142,2.2,7.575,7.574,cap)]:
            g.tube((0,0,low),(0,0,high),r0,m,8,r1)
        for i in range(8):
            a=(i+.5)*tau/8;v=V((cos(a),sin(a),0));t=Z.cross(v)
            for r,height,m in [(6.988,2.076,trim),(6.815,.35,cap),(6.815,1.762,cap)]:
                g.tube(r*v+Z*height-t*2.844,r*v+Z*height+t*2.844,.025,m,7)
            for j in range(9):
                q=6.813*v+t*(j-4)*.606
                g.tube(q+Z*.244,q+Z*1.81,.027,cap,5)
            for x0 in [-2.06,-.63,.63,2.06]:
                q=6.94*v+t*x0+Z*2.136
                g.tube(q-.026*Z,q+.034*Z,.163,graphite,14)
                g.tube(q+.034*Z,q+.074*Z,.141,trim,14)
                g.tube(q+.074*Z,q+.096*Z,.109,lightmat,14)
                g.tube(q+v*.013-.157*Z,q+v*.038-.157*Z,.112,graphite,12)
                g.tube(q+v*.038-.157*Z,q+v*.052-.157*Z,.087,lightmat,12)
        g.finish('侧台 | 八角板台、装甲与边缘点灯',c,par)
        if k==0:
            g=Geo()
            boulder(g,(0,-.112,2.141),5.923,3.244,.577,.21)
            for j in range(11):
                a=tau*j/11
                boulder(g,(4.251*cos(a),2.572*sin(a),2.137),rng.uniform(.88,1.73),rng.uniform(.612,1.24),rng.uniform(.277,.598),a)
            g.finish('金狮 | 岩石基座',c,par)
        for s in (-1,1):
            d=D.lights.new('两翼雕塑 · 侧逆光','AREA')
            d.energy=1210 if not k else 920;d.size=4.7;d.shape='DISK'
            d.color=(1.,.862,.579) if not k else (.612,.972,1.)
            p=V((s*4,-5.47 if s<0 else 5.12,8.21))
            ob=obj('两翼雕塑 · 侧逆光',d,c,par,p)
            ob.rotation_euler=(V((0,0,5.767))-p).to_track_quat('-Z','Y').to_euler()

