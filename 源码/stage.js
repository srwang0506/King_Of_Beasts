const T=THREE, TAU=Math.PI*2, V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), PI=Math.PI, clamp=(x,a=0,b=1)=>Math.max(a,Math.min(x,b)),mix=(a,b,t)=>a+(b-a)*t,smooth=x=>clamp(x)**2*(3-2*clamp(x)),{sin,cos}=Math
async function loadInstruments(scene){
 const [defs,obs]=PACK.model
 const bin=Uint8Array.from(atob(PACK.binary),x=>x.charCodeAt(0));PACK.binary=null
 let p=0,bytes=await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer(),groups={},geo={},shine=[]
 for(let [id,[count,faces,lo,d,mats,big]] of Object.entries(defs)){
   let q=new Uint16Array(bytes.slice(p,p+=count*6)),ids=big?new Uint32Array(bytes.slice(p,p+=faces*12)):new Uint16Array(bytes.slice(p,p+=faces*6)),mt=new Uint8Array(bytes,p,big?count:faces);p+=big?count:faces
   let coords=new Float32Array(q.length);for(let i=0;i<q.length;i++)coords[i]=lo[i%3]+d[i%3]*q[i]/65535
   let g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(coords,3));g.setIndex(new T.BufferAttribute(ids,1));if(!big){if(id.startsWith("白狐"))g.computeVertexNormals();g=g.toNonIndexed()}
   if(!g.attributes.normal)g.computeVertexNormals()
   let color=new Float32Array(g.attributes.position.count*3)
   for(let i=0;i<(big?count:faces);i++){
     let m=mats[big?0:mt[i]]||[.05,.06,.09,0]
     for(let j=0;j<(big?1:3);j++) for(let k=0;k<3;k++) color[(big?i:i*3+j)*3+k]=m[k]*(m[3]?5:1)*(big?(mt[i]/255)**2.2:1)
   }
   g.setAttribute('color',new T.BufferAttribute(color,3));g.computeBoundingSphere();geo[id]=g
 }
 const brass=new T.MeshPhongMaterial({vertexColors:true,shininess:35,specular:0x99774b,side:T.DoubleSide}),other=new T.MeshPhongMaterial({vertexColors:true,shininess:32,specular:0x444a50,side:T.DoubleSide})
 // Reflected stadium strips on the cast-metal relief.
 const sculpture=new T.MeshPhongMaterial({vertexColors:true,specular:0x764420,shininess:68})
 sculpture.onBeforeCompile=sh=>{
   sh.fragmentShader=sh.fragmentShader.replace('#include <opaque_fragment>',`
   vec3 refl=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
   float u=atan(refl.z,refl.x);
   float edge=pow(1.-max(0.,dot(normal,normalize(vViewPosition))),3.);
   float band=.28+.72*pow(abs(cos(u*9.)),9.);
   float y=refl.y+.1*cos(u*4.);
   float glitter=exp(-75.*abs(y-.21))*4.4+exp(-57.*abs(y-.48))*3.5;
   float sheen=pow(max(0.,sin(12.*y)),9.)*(.54+.37*sin(6.*u));
   float bright=(glitter+.72*sheen)*band;
   vec3 sky=(.028+.088*pow(abs(sin(3.*u)),7.)+.15*max(0.,y)+bright+edge*.67)*vColor.rgb;
   outgoingLight=outgoingLight*vec3(.19,.139,.105)+sky*1.32;
   #include <opaque_fragment>`)
 }
 const fur=new T.MeshPhongMaterial({vertexColors:true,shininess:7,specular:0x191615,side:T.DoubleSide})
 fur.onBeforeCompile=sh=>{
   sh.fragmentShader=sh.fragmentShader.replace('#include <opaque_fragment>',` 
   float edge=pow(1.-max(0.,dot(normal,normalize(vViewPosition))),3.);
   vec3 wn=inverseTransformDirection(normal,viewMatrix);
   vec3 wp=(vec4(-vViewPosition,1.)*viewMatrix).xyz;
   float fibre=sin(dot(wp,normalize(vec3(.09,.97,.03)+wn.yzx*.45))*370.+sin(wn.x*56.0));
   vec3 base=max(vec3(.0),vColor.rgb);
   outgoingLight=outgoingLight*(.43+.15*wn.y)+(.025+.17*edge+.025*fibre)*base;
   #include <opaque_fragment>`)
 }
 const eyes=new T.MeshBasicMaterial({vertexColors:true,color:new T.Color(.45,.11,.1),side:T.DoubleSide})
 for(const [key,id,m] of obs){
    if(!groups[key]){groups[key]=new T.Group();scene.add(groups[key])}
    const o=new T.Mesh(geo[id],key==='east'&&id.includes('立像')?new T.MeshPhongMaterial({vertexColors:true,color:0xb4d0bb,specular:0x283635,shininess:29}):id.startsWith('白狐')?id.includes('虹膜')?eyes:fur:PACK.model[0][id][5]&&key==='west'?sculpture:key==='west'?brass:other)
    o.matrixAutoUpdate=false;o.matrix.set(...m).premultiply(new T.Matrix4().makeRotationX(-PI/2))
    
    o.name=id;groups[key].add(o)
 }
 // Sample the lower hull of each statue in stage coordinates. Contact falls off
 // with clearance. The resulting occlusion moves with the actual turntable.
 for(let [key,cx,cy,R] of [['lift',0,4.08,5.2],['east',87.6,2.2,7.6],['west',-87.6,2.69,7.6]]){
   let maps=groups[key].children
   let v=V(),N=192,heights=new Float32Array(N*N).fill(18),buf=new Uint8Array(N*N*4)
   for(let o of maps){
     if(!o.name.includes('立像')&&!o.name.startsWith('白狐'))continue
     let p=o.geometry.attributes.position
     for(let i=0;i<p.count;i++){
       v.fromBufferAttribute(p,i).applyMatrix4(o.matrix)
       let h=Math.max(.0,v.y-cy)
       if(h>5)continue
       let x=Math.round((.5+(v.x-cx-h*.095)/(2*R))*N),z=Math.round((.5+(v.z-h*.115)/(2*R))*N)
       if(x>=0&&x<N&&z>=0&&z<N)heights[x+N*z]=Math.min(h,heights[x+N*z])
     }
   }
   let a=new Float32Array(N*N)
   for(let i=0;i<N*N;i++){
    let y=heights[i]
    if(y>5.)continue
    let k=Math.min(23,Math.floor((.65+.28*y)*N/(2*R))),x=i%N,z=i/N|0,t=.92/(1+.54*y)
    for(let b=-k;b<=k;b++)if(z+b>=0&&z+b<N)for(let u=-k;u<=k;u++)if(x+u>=0&&x+u<N){
      let j=i+b*N+u,f=(b*b+u*u)/(k*k)
      if(f<1)a[j]=Math.max(a[j],t*(1-f)**3)
    }
   }
   for(let i=0;i<N*N;i++)buf[4*i+3]=Math.floor(255*a[i])
   let tex=new T.DataTexture(buf,N,N);tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true
   for(let node of maps){
     if(!/八角板台|岩石基座|低台面/.test(node.name))continue
     const geom=node.geometry,points=geom.attributes.position,st=[]
     for(let i=0;i<points.count;i++){v.fromBufferAttribute(points,i).applyMatrix4(node.matrix);st.push(.5+(v.x-cx)/(2*R),.5+v.z/(2*R))}
     geom.setAttribute('uv',new T.Float32BufferAttribute(st,2))
     let mat=new T.MeshPhongMaterial({vertexColors:true,side:T.DoubleSide,shininess:18,specular:0x1f2024,map:tex})
     mat.onBeforeCompile=sh=>{sh.fragmentShader=sh.fragmentShader.replace('#include <map_fragment>','').replace('#include <opaque_fragment>', 'outgoingLight*=1.-texture2D(map,vMapUv).a; \n#include <opaque_fragment>')}
     node.material=mat
   }
 }


 for(const [x,y,z,c,intensity,d] of [[-80,10,7,0xffddae,200,24],[80,11,7,0xd8efe8,130,24],[1,12,6,0xffcc85,126,19],[18,5.7,-4,0xffdd9a,10,6],[-.4,6.1,22,0xffe5c9,11,7]]){
   const l=new T.PointLight(c,intensity,d);l.position.set(x,y,z);scene.add(l);shine.push(l)
 }
 return s=>{
   let lift=-11.55*(1-s.lion)
   groups.lift.position.y=lift;groups.lift.rotation.y=s.desk.foxAngle*PI/180
   
   groups.west.visible=groups.east.visible=s.desk.legs
   for(let k of ['drum','keys','monitor'])if(groups[k])groups[k].visible=s.desk.drums
   groups.lift.visible=s.lion>.12
   groups.grand.visible=s.desk.piano===1||(s.desk.piano===0&&(s.song===28||s.view==='piano'))
   shine[2].color.set(0xffeddf);shine[2].intensity=s.lion*(s.song===8&&s.trackTime<81.6?14:69);shine[4].visible=groups.grand.visible
   for(let lamp of shine)lamp.visible=s.lights&&(lamp!==shine[4]||groups.grand.visible)
 }
}
function walls(scene,pics){
 const cases=makeCases(scene)
 const rows=[],panels=new T.BoxGeometry(1,1,1),offsets=[],meta=[],dummy=new T.Object3D()
 function material(variant){
 const u={gridMap:{value:pics['白笼带']},cover:{value:0},frames:{value:0},ink:{value:0},stamp:{value:0},wallTint:{value:new T.Color()},outset:{value:0},t0:{value:pics['暗']},t1:{value:pics['暗']},blend:{value:1},elapsed:{value:0},gain:{value:1},tone:{value:new T.Color()},drive:{value:0},style0:{value:0},style1:{value:0},crop0:{value:1},crop1:{value:1}}
 const m=new T.ShaderMaterial({uniforms:u,vertexShader:`
   attribute vec4 panel;
   varying vec2 tc; varying vec2 luv;varying vec3 norm;varying vec3 wn;
   void main(){
     tc=uv*panel.zw+panel.xy;
     luv=uv; norm=normal;
     wn=normalize(mat3(instanceMatrix)*normal);
     gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
   }`,
   fragmentShader:`
   varying vec2 tc; varying vec2 luv; varying vec3 norm;varying vec3 wn;
   uniform sampler2D t0,t1;
   uniform float blend,elapsed,gain,drive,style0,style1,crop0,crop1;uniform vec3 tone;
   vec2 travel(vec2 v,float k){
     float t=elapsed;
     vec2 a=(v-.5)*vec2(4.53,1.);
     float d=length(a);
     if(k==1.){
       vec2 q=a*vec2(1.,1.57);
       float l=length(q),theta=.065*sin(t*.55+l*3.)+.014*cos(l*35.-t*.93);
       float c=cos(theta),s=sin(theta);
       q=mat2(c,s,-s,c)*q;
       q*=.94+.026*sin(l*19.-t*.83);
       v=q/vec2(4.53,1.57)+.5;
     }
     if(k==2.){
       float h=smoothstep(0.,.22,v.y)*smoothstep(0.,.2,1.-v.y);
       v.y+=h*(.037*sin(14.*v.x-t)+.01*sin(45.*v.x+t*.5));
       v.x+=.006*sin(8.*v.y+t*.62);
     }
     if(k==3.){
       v.y=fract(v.y+.043*t);
       v.x+=sin(t*.73+v.y*5.)*.008;
     }
     if(k==4.){
       float r=.46*sin(t*.26)*(1.-smoothstep(.27,.43,d));float c=cos(r),s=sin(r);
       vec2 q=mat2(c,s,-s,c)*a;
       v=q/vec2(4.53,1.)+.5;
     }
     if(k==5.)v.y+=.011*sin(v.x*14.+t*.59)*sin(3.14*v.y);
     return v;
   }
   uniform sampler2D gridMap; uniform float cover,frames,ink; uniform vec3 wallTint;uniform float stamp,outset;
   float bar(float q,float w){return 1.-smoothstep(w,w+max(.00001,fwidth(q)),abs(q));}
   void main(){
     if(norm.z<.90){
       vec2 v=luv*vec2(3.,6.);
       vec2 px=abs(fract(v+.5)-.5);
       float c=.028+.081*max(bar(px.x,.034),bar(px.y,.025))+.08*bar(luv.x-.5,.024);
       gl_FragColor=vec4(mix(vec3(.003,.005,.009),vec3(.087,.113,.15),c)*(.53+.45*abs(wn.y)),1.);
       return;
     }
     vec2 t=tc;
     float z=.977+.014*cos(elapsed*.32);
     t=(tc-.5)*z+.5;
     t.x+=.004*sin(elapsed*.62+tc.y*2.);
     vec3 a=texture2D(t0,travel(vec2(.5+(t.x-.5)*crop0,t.y),style0)).rgb;
     vec3 b=texture2D(t1,travel(vec2(.5+(t.x-.5)*crop1,t.y),style1)).rgb;
     vec3 col=mix(a,b,blend);
     if(cover>.001)col=mix(col,texture2D(gridMap,vec2(tc.x,fract(tc.y*2.))).rgb,cover);
     if(frames>.001){
       float j=floor(tc.x*24.)+floor(tc.y*2.)*5.;
       float h=sin(4.84*j+floor(elapsed*1.7+sin(j*1.86))*.38);
       vec3 tint=mix(vec3(.03,.13,.68),vec3(.35,.97,.37),smoothstep(-.96,-.28,h));
       tint=mix(tint,vec3(.98,.047,.048),smoothstep(-.28,.29,h));
       tint=mix(tint,vec3(.98,.79,.51),smoothstep(.44,.91,h));
       vec2 p=abs(2.*luv-1.);
       float edge=1.-smoothstep(.91,.98,max(p.x,p.y));
       float lines=bar(max(p.x,p.y)-.88,.012)+bar(max(p.x,p.y)-.786,.011);
       float shine=pow(.5+.5*cos(5.*tc.x+elapsed*1.9+j*.31),3.);
       vec3 prism=tint*(.18+.59*shine+.15*p.y)*edge+vec3(1.,.88,.68)*lines*.89;
       col=mix(col,col*.56+prism,frames*.83);
     }
     if(ink>.001)col*=mix(1.,.23+.77*smoothstep(.0,.47,abs(tc.x-.5)),ink);
     float glint=pow(max(0.,cos(13.*tc.x+tc.y*.47-elapsed*1.36)),24.);
     float fade=1.-smoothstep(.22,1.,fwidth(uvDot(tc))*1.);
     float led=1.-.095*fade*(1.+cos(6.2831853*uvDot(tc)));
     col=col*led*(.953+.08*sin(4.*tc.x+elapsed*.69)+.17*glint);
     col+=tone*drive*glint*.008;
     col*=mix(vec3(1.),wallTint,stamp);
     float dv=length(fwidth(uvDot(tc)));
     float u=1.-smoothstep(.08,.54,dv);
     vec2 pix=fract(tc*vec2(1156.,255.))-.5;
     col*=1.-u*.16*smoothstep(.34,.49,max(abs(pix.x),abs(pix.y)));
     if(outset>.5){
       float cell=floor(luv.x*3.)*11.+floor(luv.y*6.);
       col*=.96+.055*fract(sin(cell*25.8)*813.3);
     }
     gl_FragColor=vec4(col*gain,1.);
   }`.replace('void main()', 'float uvDot(vec2 p){return p.y*256.;} void main()')})
 return m
 }
 function bank(k,info){
   let bins=new Map()
   info.forEach(p=>{let id=k==='tower'?8+p.f:k==='foot'?12:4*(1-p.b)+p.f
   if(!bins.has(id))bins.set(id,[]);bins.get(id).push(p)})
   for(const [id,bin] of bins)makeBank(k,bin,id)
 }
 function makeBank(k,info,id){
   const geo=panels.clone(),m=material(k),o=new T.InstancedMesh(geo,m,info.length)
   o.frustumCulled=false;o.instanceMatrix.setUsage(T.DynamicDrawUsage)
   geo.setAttribute('panel',new T.InstancedBufferAttribute(new Float32Array(info.flatMap(x=>x.uv)),4))
   o.userData.zone=id;scene.add(o);rows.push({k,o,info,u:m.uniforms,id})
 }
 let main=[],side=[],foot=[],towers=[]
 for(let f=0;f<4;f++){
   let n=f%2?11:24,len=f%2?31:68,w=len/n,theta=f*PI/2
   for(let b=0;b<2;b++)for(let j=0;j<n;j++){
    const x=((j+.5)/n-.5)*len,d=f%2?34:15.5
    ;(f%2?side:main).push({x:x*cos(theta)+d*sin(theta),z:-x*sin(theta)+d*cos(theta),theta,w,j,b,f,uv:[j/n,b*.5,1/n,.5]})
   }
   let seg=f%2?12:32,L=f%2?24.9:64
   for(let j=0;j<seg;j++){
      let x=((j+.5)/seg-.5)*L,d=f%2?34.82:16.55
      foot.push({x:x*cos(theta)+d*sin(theta),z:-x*sin(theta)+d*cos(theta),theta,w:L/seg,uv:[j/seg,0,1/seg,1]})
   }
   let a=theta+PI/4
   for(let sign of [-1,1]){
     let d=sign>0?.69:-2.372
     towers.push({f,x:Math.sign(sin(a))*55.5+sin(a)*d,z:Math.sign(cos(a))*32.5+cos(a)*d,theta:a+(sign<0?PI:0),uv:[0,0,1,1]})
   }
 }
 bank('main',main);bank('side',side);bank('foot',foot);bank('tower',towers)
 function tex(k,key){
   return pics[key==='白笼'&&(k==='side'||k==='tower')?'白笼侧':key==='白笼'&&k==='foot'?'白笼带':key]||pics['暗']
 }
 const motion={漩涡:1,海蓝:2,巨浪:2,金尘:2,山脉:2,电流:2,银幕:2,羽翼:2,光雨:3,冰晶:3,机械:4,圆环:4,林火:5,粉钻:5,纤维:5,海面:5}
 function crop(k,key){
    if(k==='tower')return ['白笼','吉他','鼓组','贝斯','琴键'].includes(key)?.34:.162
    if(k==='side')return key==='白笼'?1:.48
    return 1
 }
 return (frameState,cam=camera)=>{
   cases.begin()
   for(let {k,o,info,u,id} of rows){
    let s=frameState
    let target=s.desk.walls[id],old=s.prevDesk.walls[id]
    let label=k==='tower'&&(s.song===1||s.song===2&&s.trackTime<10)
    let art=target.art||(label?'暗':s.art)
    let prevArt=old.art||(label?'暗':s.prevArt)
    let gain=mix(old.gain,target.gain,s.blend)
    s={...s,art,prevArt,screenGain:s.screenGain*gain}
    let map0=tex(k,s.prevArt),map1=tex(k,s.art)
    if(k==='foot'&&s.song===11){
       if(s.prevArt==='漩涡')map0=pics['海蓝']
       if(s.art==='漩涡')map1=pics['海蓝']
    }
    const part=key=>(s.art===key?s.blend:0)+(s.prevArt===key?1-s.blend:0)
    u.cover.value=k==='main'&&s.song===14?part('白笼')*(1-smooth((s.trackTime-155.2)/2.)):0
    u.frames.value=k==='main'||k==='side'?part('镜框'):0
    u.ink.value=s.song<3&&k==='main'?.96:0
    u.t0.value=map0;u.t1.value=map1;u.blend.value=s.blend
    u.crop0.value=crop(k,s.prevArt);u.crop1.value=crop(k,s.art)
    u.style0.value=motion[s.prevArt]||0;u.style1.value=motion[s.art]||0
    u.elapsed.value=s.time;u.gain.value=s.screens?(k==='tower'?1.08:k==='foot'?1.15:1.53)*s.screenGain:0
    u.tone.value.copy(s.b);u.drive.value=s.power;u.wallTint.value.copy(s.imageColor);u.stamp.value=s.strength*.35;u.outset.value=k==="main"?1:0
    for(let i=0;i<info.length;i++){
     let p=info[i]
     if(k==='tower'){
       dummy.position.set(p.x,10.97,p.z);dummy.rotation.set(0,p.theta,0,'YXZ');dummy.scale.set(10.87,19.31,.044)
     }else if(k==='foot'){
       const a=(s.flip-1)*PI*.5,dist=2.5*sin(a)-.092*cos(a)
       dummy.rotation.set(a,p.theta,0,'YXZ');dummy.position.set(p.x+dist*sin(p.theta),3.055+2.5*cos(a)+.092*sin(a),p.z+dist*cos(p.theta));dummy.scale.set(p.w-.015,4.99,.191)
     }else{
       dummy.position.set(p.x,15.8+p.b*7.5+s.lift+(p.b-.5)*s.gap,p.z)
       dummy.rotation.set(0,p.theta+(p.b?1:-1)*(p.f%2?-1:1)*s.yaw*PI/180*(.934+.066*sin(p.j*1.5+s.time*1.24)),0,'YXZ');dummy.scale.set(p.w-.023,7.477,.303)
     }
     dummy.updateMatrix();o.setMatrixAt(i,dummy.matrix);if(k==="main"||k==="side")cases.add(dummy,p,cam)
    }
    o.instanceMatrix.needsUpdate=true
   }
   cases.finish()
 }
}

