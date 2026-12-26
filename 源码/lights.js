function lighting(scene,lampRows){
 // The console's per-bank state is resolved once in makeVenue.update and shared
 // by the emitter shaders, motor transforms, moving shafts and local washes.
 const channels=lampRows.desk||{haze:1,field:[]},unit={gain:1,color:null,pan:0,tilt:0,width:1};
 const rad=PI/180,up=V(0,1,0),bank=q=>channels.field[q.lane]||unit;
 let hemi=new T.HemisphereLight(0xd6e9ff,0x303954,.8),fill=new T.DirectionalLight(0x90adf9,1.4),key=new T.DirectionalLight(0xfff3e2,2.15)
 fill.position.set(-20,26,-37);key.position.set(19,41,26)
 scene.add(hemi,fill,key)
 let washes=[]
 for(let i=0;i<8;i++){
   let l=new T.PointLight(0xffffff,0,51);l.position.set(...[[0,11,19],[0,11,-19],[37,12,0],[-37,12,0],[28,26,19],[-28,26,-19],[27,26,-19],[-27,26,19]][i])
   washes.push(l);scene.add(l)
 }
 let seed=128723;const r=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
 let stars=new T.BufferGeometry(),sp=[]
 for(let i=0;i<3450;i++){let t=r()*TAU;sp.push(499*cos(t),r()**2*215+28,499*sin(t))}
 stars.setAttribute('position',new T.Float32BufferAttribute(sp,3))
 scene.add(new T.Points(stars,new T.PointsMaterial({size:.79,color:0x9ab8db,opacity:.45,transparent:true,depthWrite:false,fog:false})))
 let list=[]
 for(let row of [0,1,2]){
   const lamps=lampRows[row]
   for(let i=0;i<lamps.length;i+=4){
      let q=lamps[i],j=i/4
      list.push({...q,i:j,row,alt:(Math.floor(j/4)+row)%3===1,k:(j%7-3)/3,ring:i/lamps.length*TAU,id:r()})
   }
 }
 for(const q of lampRows.inner||[]){
   const j=list.length-210
   list.push({...q,i:j,row:1,alt:true,k:0,ring:Math.atan2(q.nz,q.nx),id:.42+.17*sin(j*3.17)})
 }
 // A moving cartridge is recessed into each driven centre aperture. The
 // other four emitters in each batten stay fixed. The cartridge and its shaft
 // share the same transform; no cone hangs in space after a pan/tilt edit.
 const motorCount=list.length,pose=new T.Object3D(),radiance=new T.Color()
 const profile=[[0,-.61,1],[.68,-.58,1],[.89,-.39,0],[.97,-.25,1],
   [.97,-.18,2],[.928,-.16,0],[.928,.19,1],[1,.23,1],[1,.28,2],
   [.953,.33,0],[.96,.449,1],[.93,.5,2],[0,.5,0]]
 const rotor=new T.LatheGeometry(profile.map(([x,y])=>new T.Vector2(x,y)),14)
 const coats=[0x111623,0x374150,0x8797a8].map(c=>new T.Color(c)),alloy=[]
 for(let i=0;i<rotor.attributes.position.count;i++)alloy.push(...coats[profile[i%profile.length][2]].toArray())
 rotor.setAttribute('color',new T.Float32BufferAttribute(alloy,3))
 const motors=new T.InstancedMesh(rotor,
  new T.MeshPhongMaterial({vertexColors:true,specular:0x6a7c92,shininess:62}),motorCount)
 const optics=new T.InstancedMesh(new T.CircleGeometry(1,18).rotateX(-PI/2),
  new T.MeshBasicMaterial({color:0xffffff}),motorCount)
 for(const o of [motors,optics]){
   o.frustumCulled=false;o.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(o)
 }
 motors.name='变焦光筒 · 同轴电机';optics.name='变焦光筒 · 发光口'
 for(const q of lampRows.spots||[]){
   const j=list.length-motorCount
   list.push({...q,i:j,row:q.inverted?1:0,alt:true,k:0,ring:Math.atan2(q.nz,q.nx),id:.35+.21*cos(j*2.23)})
 }
 let count=list.length
 let g=new T.BufferGeometry()
 let pos=new Float32Array(count*4*3),uv=new Float32Array(count*4*2),color=new Float32Array(count*4*3),index=[]
 const axis=new Float32Array(count*4*3)
 g.setAttribute('rayAxis',new T.BufferAttribute(axis,3).setUsage(T.DynamicDrawUsage))
 for(let i=0;i<count;i++){let h=i*4;index.push(h,h+1,h+2,h+2,h+1,h+3);uv.set([-1,0,1,0,-1,1,1,1],i*8)}
 g.setIndex(index);g.setAttribute('position',new T.BufferAttribute(pos,3).setUsage(T.DynamicDrawUsage));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setAttribute('rayColor',new T.BufferAttribute(color,3).setUsage(T.DynamicDrawUsage))
 const add={depthWrite:false,transparent:true,blending:T.AdditiveBlending}
 const m=new T.ShaderMaterial({...add,side:T.DoubleSide,uniforms:{tick:{value:0}},vertexShader:`
  varying vec2 v; varying vec3 world; varying float hw; attribute vec3 rayColor;varying vec3 c;
  attribute vec3 rayAxis;varying vec3 toLight;
  void main(){v=uv;world=position;hw=abs(uv.x);c=rayColor;toLight=rayAxis;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
 `,fragmentShader:`
  varying vec2 v; varying vec3 world; varying float hw; varying vec3 c;
  varying vec3 toLight;
  uniform float tick;
  float hash21(vec2 p){
    vec3 p3=fract(p.xyx*.1031);p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
  }
  float fogNoise(vec2 p){
    vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(hash21(i),hash21(i+vec2(1.,0.)),f.x),mix(hash21(i+vec2(0.,1.)),hash21(i+1.),f.x),f.y);
  }
  void main(){
    float x=v.x/max(hw,.0001);
    float d=x*x;
    vec2 at=(world.xy+world.zy*vec2(.44,.42))*.127+vec2(tick*.062,-tick*.033);
    float op=.68+.62*fogNoise(at)+.23*fogNoise(at*2.74+tick*.078);
    float k=.29*exp(-4.*d)+.71*exp(-16.8*d)+.72*exp(-118.*d);
    float a=(1.-smoothstep(.43,1.,v.y))*(.052+.27*exp(-4.8*v.y)+.75*exp(-48.*v.y));
    float distanceCam=distance(cameraPosition,world);
    float scatter=.83+.73*pow(max(0.,dot(normalize(cameraPosition-world),toLight)),8.);
    gl_FragColor=vec4(c*k*a*op*scatter*smoothstep(.56,3.7,distanceCam),1.);
  }
 `})
 m.forceSinglePass=true
 let beams=new T.Mesh(g,m);beams.frustumCulled=false;beams.renderOrder=5;scene.add(beams)
 beams.name='体积光束 · 同轴出光'
 let halo=new T.BufferGeometry(),hp=new Float32Array(count*3),hc=new Float32Array(count*3)
 halo.setAttribute('position',new T.BufferAttribute(hp,3));halo.setAttribute('col',new T.BufferAttribute(hc,3))
 let glow=new T.Points(halo,new T.ShaderMaterial({...add,uniforms:{height:{value:900}},vertexShader:`
 attribute vec3 col;varying vec3 c;uniform float height;
 void main(){c=col;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=clamp(4.8*height/max(-p.z,1.),4.,136.);}
 `, fragmentShader:`
 varying vec3 c;
 void main(){vec2 q=gl_PointCoord*2.-1.;float d=length(q);gl_FragColor=vec4(c*(.12*exp(-4.9*d*d)+.84*exp(-17.*d)+3.6*exp(-206.*d*d)+.32*exp(-45.*abs(q.y)-6.*abs(q.x))),1.);}
 `}))
 glow.frustumCulled=false;glow.renderOrder=6;scene.add(glow)
 glow.name='体积光束 · 镜片衍射'
 function target(q,k,t){
   const {row,i,ring:a,nx,nz,k:f,id}=q
   let u=sin(t*.85+a*3),h=cos(t*.69+a*4),w=i%2?1:-1
   if(q.kind==='ring'){
     const radius=k==='column'?-.38:k==='cross'?-15.5:-8.7-3.8*u
     const tangent=k==='column'?.25:k==='rain'?1.22:k==='sweep'?11.3*h:3.6*h
     return [nx*radius+nz*tangent,-34,nz*radius-nx*tangent,k==='laser'?1.23:2.64,k==='hush'?.029:.21+.086*u]
   }
   if(q.kind==='spot'){
     const r=q.inverted?42:37
     return [nx*r,r*(q.inverted?-.68:.68),nz*r,k==='laser'?1.72:2.42,k==='hush'?.035:.175]
   }
   let top=row===2,bot=row===0
   let height=top?52:bot?26:-34,rad=top?15:bot?32:16,tan=f*17,wide=1.8,power=1
   switch(k){
     case 'fan':tan=f*(28+9*u)+6*h;rad+=9*u;wide=2.25;break
     case 'cross':tan=w*21+h*7;rad=top?12:bot?9:6;wide=1.48;break
     case 'column':tan=2*h;rad=(top?4:bot?2:0)+u;wide=1.26;power=.62+.38*sin(i*.69+t);break
     case 'halo':tan=sin(a*3+t)*24;rad=top?-17:bot?20+12*u:8;wide=2.6;break
     case 'wave':tan=u*25;rad=h*18+(bot?17:10);height*=.8+.36*u;wide=2;break
     case 'tunnel':tan=top?-19:16;rad=top?-34:bot?9+u*7:4;wide=1.9;break
     case 'sweep':tan=32*sin(t*.831+row*PI+sin(a));rad+=sin(t*.66+a)*16;wide=2.5;power=.42+.58*(.5+.5*u);break
     case 'crown':tan=f*11;rad=top?26+7*h:bot?16:20;height*=.58+.6*Math.abs(f);wide=1.36;power=.6+.4*Math.abs(f);break
     case 'laser':tan=f*(bot?51:33)+sin(t*.9)*14;rad=top?41:bot?30:39;height=top?12+9*u:bot?18+12*h:-19-6*u;wide=.58;power=2.3;break
     case 'arch':tan=f*9;rad=top?-28+9*h:bot?21+u*9:12;height=top?32-17*f*f:height;wide=2.1;break
     case 'rain':rad=bot?6:3;tan=9*row-6+u*5;wide=.84;power=.7+.38*h;break
     case 'hush':tan=7*u;rad=top?14:bot?10:7;wide=3.1;power=i%4?.019:.69;break
   }
   if(!top&&!bot&&k!=='hush'&&k!=='laser'){
      let a=Math.floor(i/4)*.746+t*.51
      if(i%4===0)tan*=.42
      rad+=sin(a)*7.
   }
   if(bot&&!['column','halo','rain','hush'].includes(k)){rad+=15; height*=.42+.11*cos(t*.18+i*.51)}
   return [nx*rad+nz*tan,height,nz*rad-nx*tan,wide*(k==='laser'?1.14:2.14),power]
 }

 // Cache the panel centres. A beam hits the revolving physical leaves, not
 // their bounding box: light may pass between leaves or through a raised gap.
 const masks=[]
 for(let f=0;f<4;f++){
   const theta=f*PI*.5,n=f%2?11:24,L=f%2?31:68,d=f%2?34:15.5
   for(let b=0;b<2;b++)for(let j=0;j<n;j++){
     const a=((j+.5)/n-.5)*L
     masks.push({x:a*cos(theta)+d*sin(theta),z:d*cos(theta)-a*sin(theta),y:0,
       nx:0,nz:0,ny:0,tx:0,tz:0,ty:1,wx:0,wz:0,w:L/n*.5,h:3.745,theta,spin:(b?1:-1)*(f%2?-1:1),j,b})
   }
   const a=theta+PI*.25,nx=sin(a),nz=cos(a)
   for(const offset of [.69,-2.372])
     masks.push({x:Math.sign(nx)*55.5+nx*offset,z:Math.sign(nz)*32.5+nz*offset,y:10.97,
       nx,nz,ny:0,wx:nz,wz:-nx,tx:0,tz:0,ty:1,w:5.5,h:9.73,kind:1})
   masks.push({theta,x:0,y:0,z:0,nx:0,nz:0,ny:0,tx:0,tz:0,ty:1,wx:cos(theta),wz:-sin(theta),
        d:f%2?34.82:16.55,w:f%2?12.45:32,h:2.5,kind:2})
 }
 function positionMasks(s){
   const flip=((s.flip??1)-1)*PI*.5
   for(const q of masks){
     if(q.kind===1)continue
     if(q.kind===2){
       const d=q.d+2.5*sin(flip)-.092*cos(flip)
       q.x=-q.wz*d;q.z=q.wx*d;q.y=3.055+2.5*cos(flip)+.092*sin(flip)
       q.nx=-q.wz*cos(flip);q.nz=q.wx*cos(flip);q.ny=-sin(flip)
       q.tx=-q.wz*sin(flip);q.tz=q.wx*sin(flip);q.ty=cos(flip)
     }else{
       q.y=15.8+q.b*7.5+(s.lift||0)+(q.b-.5)*(s.gap||0)
       const a=q.theta+q.spin*(s.yaw||0)*rad*(.934+.066*sin(q.j*1.5+s.time*1.24))
       q.nx=sin(a);q.nz=cos(a);q.wx=q.nz;q.wz=-q.nx
     }
   }
 }
 const poolMat=new T.ShaderMaterial({...add,vertexShader:`
  varying vec2 st;varying vec3 shade;
  void main(){
   st=uv*2.-1.;shade=instanceColor;
   gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
  }`,fragmentShader:`
  varying vec2 st;varying vec3 shade;
  void main(){
   float d=dot(st,st);
   gl_FragColor=vec4(shade*(.76*exp(-7.*d)+.24*(1.-smoothstep(.113,.46,d))+ .16*exp(-49.*d)),1.);
  }`})
 const pools=new T.InstancedMesh(new T.PlaneGeometry(1,1).rotateX(-PI/2),poolMat,count)
 pools.frustumCulled=false;pools.renderOrder=4;pools.name='台板 · 随动光斑'
 pools.instanceColor=new T.InstancedBufferAttribute(new Float32Array(count*3),3)
 pools.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(pools)
 let start=V(),dir=V(),right=V(),tmp=V(),hit=V(),deckY=-1
 function clip(max){
   deckY=-1
   if(dir.y<-.0001){
     const d=(3.71-start.y)/dir.y,dx=start.x+d*dir.x,dz=start.z+d*dir.z
     if(d>0&&d<max&&dx*dx+dz*dz<6.14**2){
       max=d;deckY=3.71
     }else{
       const t=(2.90-start.y)/dir.y
       const x=Math.abs(start.x+t*dir.x),z=Math.abs(start.z+t*dir.z)
       const inDeck=Math.max(0,x-38.49)**2+Math.max(0,z-18.49)**2<7.36**2
       if(t>0&&t<max&&inDeck){max=t;deckY=2.90}
       else max=Math.min(max,-start.y/dir.y)
     }
   }else if(dir.y>.0001&&start.y<34.02){
     const d=(34.02-start.y)/dir.y
     const x=Math.abs(start.x+d*dir.x),z=Math.abs(start.z+d*dir.z)
     if(d<max&&x<44&&z<24)max=d
   }
   // Reject anything above the roof before the per-leaf tests.
   if(Math.min(start.y,start.y+dir.y*max)<34){
     for(const q of masks){
       const dot=dir.x*q.nx+dir.z*q.nz+dir.y*q.ny
       if(Math.abs(dot)<.00001)continue
       const dx=q.x-start.x,dy=q.y-start.y,dz=q.z-start.z
       const t=(dx*q.nx+dy*q.ny+dz*q.nz)/dot
       if(t<=0||t>=max)continue
       const x=dir.x*t-dx,z=dir.z*t-dz,y=dir.y*t-dy
       if(Math.abs(x*q.wx+z*q.wz)>q.w||Math.abs(x*q.tx+z*q.tz+y*q.ty)>q.h)continue
       max=Math.max(.001,t-.14);deckY=-1
     }
   }
   return Math.max(.001,max)
 }
 function rays(s,cam){
  const lit=s.lights!==false&&(s.power??.7)>.001,air=channels.haze
  glow.visible=lit;beams.visible=lit&&air>.0001
  glow.material.uniforms.height.value=s.height||900
  m.uniforms.tick.value=s.time;const t=s.phase||0
  pools.count=0
  positionMasks(s)
  for(let i=0;i<count;i++){
   const q=list[i],edit=bank(q),isSpot=q.kind==='spot',isRing=q.kind==='ring'
   let d=target(q,s.pattern,t)
   if(s.blend<1&&s.prevPattern!==s.pattern){let p=target(q,s.prevPattern,t);for(let k=0;k<5;k++)d[k]=mix(p[k],d[k],s.blend)}
   start.set(q.x,q.y,q.z);dir.set(d[0],d[1],d[2])
   const reach=Math.max(.2,dir.length())
   dir.multiplyScalar(1/reach)
   if(edit.pan||edit.tilt){
     let az=Math.atan2(dir.x,dir.z)+edit.pan*rad
     let el=Math.asin(clamp(dir.y,-1,1))+edit.tilt*rad
     if(isSpot)el=q.inverted?clamp(el,-82*rad,-2*rad):clamp(el,2*rad,82*rad)
     else el=clamp(el,-89.8*rad,89.8*rad)
     dir.set(sin(az)*cos(el),sin(el),cos(az)*cos(el))
   }
   const col=edit.color||(q.alt?s.b:s.a)
   let sweep=.6+.4*(.5+.5*cos(q.ring*6-t*2.4))**3
   let lane=clamp(Math.floor(6+((Math.abs(q.nz)>.5?q.x*q.nz/42:q.z*q.nx/24))*5.9),0,11)
   const drive=(s.band?.[(q.row===0?12:0)+lane]??63)/255
   let track=mix(1,clamp(.18+3.82*drive,.12,2.48),s.strength||0)
   let group=.28+.72*Math.pow(.5+.5*cos(Math.floor(q.i/4)*2.1-t*1.66+q.row*2.2),2.1)
   let gain=(lit?s.power??.7:0)*edit.gain*(q.row===2?1.15:q.row===0?1.66:2.14)*sweep*d[4]*(q.i%2?.75:1.62)*group*track
   if(q.row===2&&s.pattern!=='crown'&&s.pattern!=='laser')gain*=.56
   if(s.song<=2)gain*=.19
   if(s.song===3)gain*=.37
   let p0=isSpot?.164:isRing?.133:.065
   if(!isSpot){
     const len=isRing?.172:.101,radius=isRing?.152:.074
     pose.quaternion.setFromUnitVectors(up,dir)
     pose.position.copy(start).addScaledVector(dir,len*.46)
     pose.scale.set(radius,len*1.08,radius)
     pose.updateMatrix();motors.setMatrixAt(i,pose.matrix)
     start.addScaledVector(dir,len+.0025)
     pose.position.copy(start);pose.scale.set(p0,1,p0);pose.updateMatrix()
     optics.setMatrixAt(i,pose.matrix)
     radiance.copy(col).multiplyScalar(lit?.57*edit.gain+gain*3.18:0)
     optics.setColorAt(i,radiance)
   }else start.addScaledVector(dir,.277)
   const span=clip(reach),ratio=span/reach
   tmp.subVectors(cam.position,start);right.crossVectors(tmp,dir)
   if(right.lengthSq()<1e-8){right.set(1,0,0);if(Math.abs(dir.x)>.92)right.set(0,0,1);right.cross(dir)}
   right.normalize()
   let h=i*12,len=p0+Math.max(0,d[3]*(1.03+.72*q.id)*edit.width-p0)*ratio
   uv[i*8]=-p0/len;uv[i*8+2]=p0/len
   uv[i*8+5]=uv[i*8+7]=ratio
   for(let k=0;k<3;k++){
     let ax=k===0?'x':k===1?'y':'z',x=start[ax],y=x+dir[ax]*span,a=right[ax]*p0,b=right[ax]*len
     pos[h+k]=x-a;pos[h+3+k]=x+a;pos[h+6+k]=y-b;pos[h+9+k]=y+b
     hp[i*3+k]=x+dir[ax]*.009
   }
   // The material patch is projected onto the local horizontal stage plane.
   // Hide partial footprints outside the curved deck or over the central stair.
   if(deckY>0&&gain>.004&&Math.abs(dir.y)>.176){
     hit.copy(start).addScaledVector(dir,span)
     const r=Math.hypot(hit.x,hit.z),size=Math.min(7.2,len*1.29),stretch=Math.min(2.14,1/Math.abs(dir.y))
     if(deckY>3?r<6.14-.28*size:r>7.12+.29*size&&Math.abs(hit.x)<45-size*.41&&Math.abs(hit.z)<25-size*.41){
       pose.position.set(hit.x,deckY+.018,hit.z);pose.rotation.set(0,Math.atan2(dir.x,dir.z),0)
       pose.scale.set(size,1,size*stretch);pose.updateMatrix();pools.setMatrixAt(pools.count,pose.matrix)
       radiance.copy(col).multiplyScalar((isRing?.75:.178)*gain/(.6+edit.width*.45))
       pools.setColorAt(pools.count++,radiance)
     }
   }
   const luminance=gain*air/Math.pow(edit.width,.34)
   for(let j=0;j<4;j++){
     let a=h+j*3;color[a]=col.r*luminance;color[a+1]=col.g*luminance;color[a+2]=col.b*luminance
     axis[a]=dir.x;axis[a+1]=dir.y;axis[a+2]=dir.z
   }
   let gain2=Math.min(gain,1.85)*(.72+.28*air)
   hc[i*3]=col.r*gain2;hc[i*3+1]=col.g*gain2;hc[i*3+2]=col.b*gain2
  }
  pools.visible=pools.count>0
  motors.instanceMatrix.needsUpdate=optics.instanceMatrix.needsUpdate=optics.instanceColor.needsUpdate=true
  pools.instanceColor.needsUpdate=pools.instanceMatrix.needsUpdate=true
  g.attributes.rayAxis.needsUpdate=g.attributes.uv.needsUpdate=g.attributes.position.needsUpdate=g.attributes.rayColor.needsUpdate=halo.attributes.col.needsUpdate=halo.attributes.position.needsUpdate=true
 }
 const total=3800,pa=new Float32Array(total*3),pb=new Float32Array(total*4)
 for(let i=0;i<total;i++){pa.set([r(),r(),r()],i*3);pb.set([r(),r(),r(),r()],i*4)}
 let field=new T.BufferGeometry();field.setAttribute('position',new T.BufferAttribute(pa,3));field.setAttribute('seed',new T.BufferAttribute(pb,4))
 let effects=['none','snow','petals','dust','sparks','embers','mist','confetti','stars','rain']
 function fxLayer(){
 const uni={t:{value:0},alpha:{value:1},mode:{value:1},height:{value:900},a:{value:new T.Color()},b:{value:new T.Color()}}
 let mo=new T.ShaderMaterial({...add,uniforms:uni,vertexShader:`
 uniform float t,alpha,height; uniform int mode;uniform vec3 a,b;
 attribute vec4 seed;
 varying vec3 light;varying vec3 details;
 void main(){
 float tm=t;vec3 u=position;vec4 k=seed;
 vec3 p=(u-.5)*vec3(119.,32.,76.);float sz=.34+k.z*.4;vec3 c=mix(a,b,k.w);float br=.96;float angle=k.z*120.+tm;
 float fall=fract(u.y-tm*(.056+k.x*.064));p.y=3.+fall*32.;
 if(mode==1 || mode==2 || mode==7){
   p.x+=3.5*sin(tm*.66+u.z*20.)+1.8*sin(angle);p.z+=cos(tm*.73+k.y*40.)*2.8;
   if(mode==1){c=vec3(.72,.88,1.);sz*=.64;}
   if(mode==2){c=mix(vec3(1.,.05,.14),vec3(1.,.47,.64),k.z);sz*=1.25;}
   if(mode==7){c=mix(vec3(1.,.41,.068),c,k.x);angle*=2.8;sz*=1.33;}
   br=.65+.54*cos(k.x*57.+tm*1.3);br*=smoothstep(0.,.12,fall)*smoothstep(0.,.1,1.-fall);
 }else if(mode==4 || mode==5){
   float age=fract(u.y+tm*(mode==4?.7:.23)*(1.+.48*k.y));
   float vx=(k.x-.5)*10.,vz=(k.z-.5)*6.;
   p.x=(floor(u.x*10.)-4.5)*8.55+age*vx;p.z=sign(u.z-.5)*24.7+age*vz;
   p.y=3.1+age*(mode==4?41.:21.)*(.53+.47*k.w)-age*age*(mode==4?30.:5.);
   br=2.*pow(1.-age,.6)*(.72+.26*sin(2.*tm+u.x*90.));
   c=mix(vec3(1.,.19,.014),vec3(1.,.91,.37),k.z*pow(1.-age,.63));angle=atan(vx,42.-age*60.);
   sz*=mode==4?1.34:.71;
 }else if(mode==6){
   p.y=4.+u.y*9.+1.3*sin(angle*.3);p.x+=sin(angle*.18)*8.;sz=23.+k.z*19.;br=.068;
 }else if(mode==9){
   p.y=3.+fract(u.y-tm*(.37+.08*k.y))*37.;angle=-.09;sz*=2.2;c=mix(c,vec3(.43,.59,.97),.44);
   br*=.5;
 }else{
   p.x+=sin(tm*.41+u.y*38.)*2.8;p.z+=cos(k.w*90.+tm*.23)*2.;
   p.y=mode==3?3.2+fract(u.y+tm*.044)*30.:7.+u.y*61.;
   br=.28+1.6*pow(.5+.5*cos(k.z*36.+tm*(.6+k.x)),5.);
   sz*=mode==3?.62:1.32;
   if(mode==3)c=mix(c,vec3(1.,.65,.12),.34);
 }
 vec4 view=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*view;
 gl_PointSize=clamp(height*sz/max(1.,-view.z),1.2,mode==6?420.:64.);
 light=c*br*alpha*smoothstep(1.,7.,-view.z);
 details=vec3(cos(angle),sin(angle),cos(angle+k.w*32.));
 }`,fragmentShader:`
 uniform int mode;varying vec3 light,details;
 void main(){
 vec2 p=gl_PointCoord*2.-1.;
 vec2 q=mat2(details.x,details.y,-details.y,details.x)*p;
 float d=dot(p,p);float k=exp(-4.9*d);
 if(mode==1)k=.5*exp(-4.*d)+exp(-18.*d);
 if(mode==4||mode==9)k=exp(-190.*q.x*q.x-3.*q.y*q.y);
 if(mode==2)k=exp(-q.x*q.x*3.-q.y*q.y*(6.+21.*abs(details.z)));
 if(mode==6)k=exp(-3.5*d)*(1.-smoothstep(.64,1.,d));
 if(mode==7)k=step(abs(q.x),.25+.48*abs(details.z))*step(abs(q.y),.5);
 if(mode==8)k=exp(-18.*d)+.65*exp(-22.*abs(p.x)-3.*abs(p.y))+.65*exp(-22.*abs(p.y)-3.*abs(p.x));
 gl_FragColor=vec4(k*light,1.);
 }`})
 const obj=new T.Points(field.clone(),mo);obj.renderOrder=7;obj.frustumCulled=false;scene.add(obj)
 return (s,which,level,weight)=>{
  const mode=effects.indexOf(which)
  obj.visible=mode>0&&level>0&&weight>.001&&s.fxOn
  if(!obj.visible)return
  obj.geometry.setDrawRange(0,Math.floor((mode===6?103:total)*level))
  const fxRate=Number.isFinite(s.desk?.fxRate)?clamp(s.desk.fxRate,.1,3):1
  uni.mode.value=mode;uni.alpha.value=weight*(mode===6?channels.haze:1)
  uni.t.value=(s.time*.53+s.phase*.24)*fxRate
  uni.height.value=s.height;uni.a.value.copy(s.a);uni.b.value.copy(s.b)
 }
 }
 const oldFX=fxLayer(),newFX=fxLayer()
 const washGroup=[4,6,5,7,8,10,9,11]
 return (s,cam)=>{
   let pow=s.lights!==false?s.power:0
   for(let i=0;i<washes.length;i++){
     const lamp=washes[i],edit=channels.field[washGroup[i]]||unit
     lamp.color.copy(edit.color||(i%3?s.a:s.b))
     lamp.intensity=(i<4?560:1010)*pow*(.73+.27*cos(i*1.57+s.phase*1.32))*edit.gain
   }
   const inspect=['rack','fanbox','hoist','plug','bracket','steel','lamp','lens','stairs','drum','piano','gold','bear','lion','pit','flank','backlion','haloRig'].includes(s.view)
   key.intensity=inspect?1.85:.13+pow*.49;fill.intensity=inspect?1.3:.076+.36*pow;hemi.intensity=inspect?.64:.13+pow*.12;fill.color.set(0xaab9dc).lerp(s.a,.6)
   rays(s,cam)
   oldFX(s,s.prevFX,s.oldDensity,s.prevFX===s.fx?0:1-s.blend)
   newFX(s,s.fx,s.density,s.prevFX===s.fx?1:s.blend)
 }
}

