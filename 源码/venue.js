/* Physical set for the four-sided stage. Offline, procedurally built, metres.
   All modelling coordinates below are Z-up, just as on the engineering plan.
   One root rotation maps to Three (+X, +Z, -Y) including normals and fog. */
function makeVenue(THREE,scene) {
  'use strict';
  const T=THREE, pi=Math.PI, rad=pi/180, tau=2*pi, sin=Math.sin, cos=Math.cos;
  let seed=791910;
  function random(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296;}
  const rand=(a,b)=>a+(b-a)*random(), sides=[-1,1], X=[1,0,0], Y=[0,1,0], Z=[0,0,1];
  const add=(a,b,t=1)=>[a[0]+t*b[0],a[1]+t*b[1],a[2]+t*b[2]];
  const sub=(a,b)=>add(a,b,-1), mul=(a,t)=>[t*a[0],t*a[1],t*a[2]];
  const norm=a=>Math.hypot(...a), unit=a=>mul(a,1/(norm(a)||1));
  const lerp=(a,b,t)=>add(a,sub(b,a),t), at=(a,z)=>[a[0],a[1],z];
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const xy=a=>[cos(a),sin(a),0], up=(p,h)=>[p[0],p[1],p[2]+h];
  const root=new T.Group();root.name='场馆 · 实时四面台';root.rotation.x=-pi/2;scene.add(root);
  const materials={},geos={},instances={},surfaces={},colors=new Map(),lampRows=[[],[],[]];
  // The three engineering rows have a different order from the console.
  // Bank 0 points skyward, bank 1 is the deck and bank 2 hangs below the roof.
  // Positive world Z is the south stand. Building once in local Z-up space
  // keeps all emitter IDs stable even while the camera and screens move.
  const fader=Array.from({length:12},()=>new T.Vector4(-1,0,0,1));
  const field=Array.from({length:12},()=>({gain:1,color:null,pan:0,tilt:0,width:1,changed:false}));
  const desk={field,haze:1,boost:1};lampRows.desk=desk;
  const face=(nx,nz)=>Math.abs(nx)>Math.abs(nz)?(nx>0?1:3):(nz>0?0:2);
  const stripGroup=p=>{
    const dist=Math.hypot(p[0],p[1]);
    const row=p[2]>35?0:p[2]>30?2:1;
    return 4*row+face(p[0]/(dist>19?1.74:1),-p[1]);
  };
  const finite=(v,d,a,b)=>Number.isFinite(v)?Math.min(b,Math.max(a,v)):d;
  const colourCode=c=>typeof c==='string'&&/^#[0-9a-fA-F]{6}$/.test(c);
  function syncDesk(d){
    let dirty=false;
    const haze=finite(d?.haze,1,0,2),boost=finite(d?.crowdGain,1,0,2);
    dirty=desk.haze!==haze||desk.boost!==boost;
    desk.haze=haze;desk.boost=boost;
    for(let i=0;i<12;i++){
      const p=d?.groups?.[i],o=field[i];
      const pan=finite(p?.pan,0,-180,180),tilt=finite(p?.tilt,0,-120,120);
      const width=finite(p?.width,1,.2,2.5),gain=finite(p?.gain,1,0,2);
      const tag=colourCode(p?.color)?p.color:null;
      o.changed=o.pan!==pan||o.tilt!==tilt;
      if(o.changed||width!==o.width||o.gain!==gain||o.tag!==tag)dirty=true;
      if(tag!==o.tag)o.color=tag?new T.Color(tag):null;
      o.tag=tag;o.gain=gain;o.pan=pan;o.tilt=tilt;o.width=width;
      fader[i].set(o.color?o.color.r:-1,o.color?.g||0,o.color?.b||0,gain);
    }
    return dirty;
  }
  lampRows.inner=[];lampRows.spots=[];
  let activeLane=-1,drive=null;
  const motions=[];
  function motion(pivot,tangent,inverted){
    const m={lane:activeLane,pivot:new T.Vector3(...pivot),
      axis:tangent?new T.Vector3(...tangent):null,inverted,blocks:[],objects:[],dots:[]};
    motions.push(m);return m;
  }
  const uniforms={
    uA:{value:new T.Color(0x5298ff)},uB:{value:new T.Color(0xffe7cc)},
    audienceTint:{value:new T.Color()},chooseAudience:{value:0},
    venueDesk:{value:fader},crowdLevel:{value:1},air:{value:1},
    deckView:{value:new T.Matrix4()},deckMap:{value:null},deckOn:{value:0},
    power:{value:.75},motion:{value:.5},now:{value:0},bright:{value:1},
    viewport:{value:800},lift:{value:0},gap:{value:0},yaw:{value:0},flip:{value:1},
    mapA:{value:null},mapB:{value:null},mapMix:{value:0},mapOn:{value:0},screenGain:{value:1}
  };
  const black=0x0a101b,carbon=0x141e2b,iron=0x253344,navy=0x1b2534,metal=0x43566c,
        silver=0x778ba5,alum=0xa2afbf,brass=0x876440,stone=0x222938,
        cold=0x82bedc,cream=0xf6be78,white=0xffffff,signal=0xff331c;
  function rgb(c){
    if(!colors.has(c))colors.set(c,new T.Color(c).toArray());
    return colors.get(c);
  }
  function geometry(name){
    if(geos[name])return geos[name];
    let g;
    if(name==='box')g=new T.BoxGeometry(1,1,1);
    else if(name==='rect')g=new T.PlaneGeometry(1,1);
    else if(name==='disc')g=new T.CircleGeometry(1,10);
    else{
      const n={strut:4,wire:3,tube:8,cylinder:12}[name];
      g=new T.CylinderGeometry(1,1,1,n,1,name!=='cylinder');g.rotateX(pi/2);
    }
    geos[name]=g;return g;
  }
  // Powder-coated truss, enamel cabinets and brushed steel. Keep the near
  // field edge sheen in object space, and the environmental strips in world
  // space, so the highlights travel with the camera instead of the object.
  function finish(specular,shininess,coat,panels=false){
    const m=new T.MeshPhongMaterial({specular,shininess,vertexColors:panels,
      side:panels?T.DoubleSide:T.FrontSide,emissive:0x010204});
    m.onBeforeCompile=sh=>{
      Object.assign(sh.uniforms,{stageWarm:uniforms.uA,stageCool:uniforms.uB,
        floorAudience:uniforms.audienceTint,ownAudience:uniforms.chooseAudience,stageTime:uniforms.now,
        floorBoost:uniforms.crowdLevel,
        stagePower:uniforms.power,finishAmount:{value:coat}});
      sh.vertexShader='varying vec3 piece,realPoint;\n'+sh.vertexShader.replace('#include <project_vertex>',`
        piece=position;
        #ifdef USE_INSTANCING
          realPoint=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;
        #else
          realPoint=(modelMatrix*vec4(position,1.)).xyz;
        #endif
        #include <project_vertex>`);
      sh.fragmentShader=`
        varying vec3 piece,realPoint;
        uniform vec3 stageWarm,stageCool,floorAudience;
        uniform float finishAmount,stagePower,stageTime,ownAudience,floorBoost;
        float steelHash(vec3 q){
          vec3 h=fract(q*.1031);h+=dot(h,h.yzx+33.33);
          return fract((h.x+h.y)*h.z);
        }
      `+sh.fragmentShader.replace('#include <opaque_fragment>',`
        vec3 N=inverseTransformDirection(normal,viewMatrix);
        vec3 E=normalize(cameraPosition-realPoint);
        vec3 R=reflect(-E,N);
        float grazing=pow(1.-clamp(dot(E,N),0.,1.),3.4);
        float grain=steelHash(floor(realPoint*588.));
        float rangeToEye=length(realPoint-cameraPosition);
        float closeUp=1.-smoothstep(1.,16.,rangeToEye);
        float scratch=(grain-.5)*closeUp;
        vec3 tint=mix(stageWarm,stageCool,.36);
        vec3 ambient=vec3(.19,.232,.31)+.87*tint*stagePower;
        float beamLine=exp(-abs(R.y+.042-.143*R.x)*16.)*.64+
                       exp(-abs(R.y-.306-.067*R.z)*32.)*.9+
                       .47*exp(-abs(R.y-.802)*21.);
        float lower=exp(-abs(R.y+.24)*9.)*(.5+.43*cos(15.*R.x+5.*R.z));
        float stageArea=1.-smoothstep(39.,76.,length(realPoint.xz));
        float edge=0.;
        #ifdef USE_INSTANCING
          vec3 q=abs(piece);
          float m=max(max(q.x,q.y),q.z);
          float box=step(.499,m)*step(m,.501);
          float hi=max(min(q.x,q.y),min(max(q.x,q.y),q.z));
          edge=box*smoothstep(.464,.5,hi)*(.18+.82*closeUp);
        #endif
        float floorContact=smoothstep(.02,.31,realPoint.y-2.90);
        float occlusion=mix(.64,1.,floorContact);
        float dim=1.-.41*stageArea*smoothstep(27.,34.,realPoint.y);
        vec3 albedo=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.29,.55,.16))),.53);
        vec3 coatLight=mix(outgoingLight,albedo*(.11+.045*N.y),.19);
        float roughStripe=steelHash(floor(realPoint*vec3(41.,366.,52.)));
        float satin=beamLine*(.57+.42*R.z*R.z)+.73*lower;
        float luma=dot(albedo,vec3(.23,.57,.20));
        float polish=.015+.06*sqrt(max(0.,luma));
        vec3 reflected=ambient*polish*(.139+.84*satin+1.79*grazing);
        reflected+=ambient*edge*(.021+.176*roughStripe+.153*grazing);
        vec3 litCoat=coatLight*vec3(.33,.302,.279)*(.5+.5*stagePower);
        litCoat+=reflected*finishAmount*(.85+.15*stagePower);
        litCoat*=.976+.157*scratch+closeUp*.068*(roughStripe-.5);
        float macro=1.-smoothstep(2.,24.,rangeToEye);
        litCoat+=polish*ambient*finishAmount*(.27+.32*satin+.184*N.y)*(.94*macro+.18);
        litCoat*=1.+.87*macro;
        outgoingLight=litCoat*occlusion*dim;
        // Broad reflected washes reach the concrete aisles, guard rails
        // and the upper catwalks, with subtler spill on horizontal faces.
        vec3 crowdTone=mix(tint,floorAudience,.49*ownAudience)*(.39+.61*floorBoost);
        if(realPoint.y<2.05&&stageArea<.998){
          vec2 location=abs(realPoint.xz);
          float away=max(0.,max(location.x-46.5,location.y-26.5));
          float rim=exp(-away*.15);
          float pool=sin(realPoint.x*.194+realPoint.z*.049+stageTime*.203);
          float crossing=pow(max(0.,cos(.281*realPoint.z-.16*realPoint.x-stageTime*.217)),10.);
          float reflectedWash=(.009+.006*pool+.011*crossing+.024*rim)*(.14+.86*stagePower);
          outgoingLight+=vec3(.0028,.0039,.0058)+crowdTone*reflectedWash*(.44+.56*abs(N.y));
        }
        if(realPoint.y>28.)outgoingLight+=ambient*stagePower*(.0019+.0034*max(0.,-N.y));
        #include <opaque_fragment>`);
    };
    return m;
  }
  materials.frame=finish(0x364354,55,.674);
  materials.house=finish(0x182431,14,.11);
  materials.cabinet=finish(0x405167,51,1.03);
  for(const n of ['steady','strip','strip2','lamp','lamp2']){
    materials[n]=new T.MeshBasicMaterial({side:T.DoubleSide});
    if(n==='steady')continue;
    const m=materials[n];m.userData.drive={value:1};
    m.onBeforeCompile=sh=>{
      Object.assign(sh.uniforms,{venueDesk:uniforms.venueDesk,venueIntensity:m.userData.drive});
      sh.vertexShader=`attribute float venueLane;
        varying vec4 assigned;
        uniform vec4 venueDesk[12];
      `+sh.vertexShader.replace('#include <begin_vertex>',`
        assigned=venueDesk[int(venueLane+.5)];
        #include <begin_vertex>`);
      sh.fragmentShader=`varying vec4 assigned;
        uniform float venueIntensity;
      `+sh.fragmentShader.replace('#include <opaque_fragment>',`
        if(assigned.x>=0.)outgoingLight=assigned.rgb*venueIntensity;
        outgoingLight*=assigned.w;
        #include <opaque_fragment>`);
    };
  }
  // All identical bars or cylinders of a finish share one matrix/color buffer.
  let drafting=null;
  function inst(g,m,p,u,v,w,c){
    if(drafting){drafting(geometry(g),p,u,v,w,c);return;}
    const id=m+'/'+g;
    const b=instances[id]||(instances[id]={g,m,mt:[],cs:[],lanes:[]});
    if(materials[m]?.userData.drive||m==='glass')b.lanes.push(activeLane<0?stripGroup(p):activeLane);
    if(drive)drive.blocks.push([b,b.mt.length]);
    b.mt.push(...u,0,...v,0,...w,0,...p,1);b.cs.push(...rgb(c));
  }
  function box(p,d,c,m='frame',u=X,v=Y,w=Z){
    inst('box',m,p,mul(u,d[0]),mul(v,d[1]),mul(w,d[2]),c);
  }
  function panel(p,u,v,l,h,c,m){
    inst('rect',m,p,mul(u,l),mul(v,h),cross(u,v),c);
  }
  function rod(a,b,r,c,m='frame',kind='strut'){
    const w=sub(b,a),d=norm(w);
    if(d<.00001)return;
    const n=mul(w,1/d),u=unit(cross(Math.abs(n[2])>.91?Y:Z,n)),v=cross(n,u);
    inst(kind,m,lerp(a,b,.5),mul(u,r),mul(v,r),w,c);
  }
  function disc(p,n,r,c,m='lamp'){
    const u=unit(cross(Math.abs(n[2])>.91?Y:Z,n)),v=cross(n,u);
    inst('disc',m,p,mul(u,r),mul(v,r),n,c);
  }
  // Irregular surfaces are accumulated into indexed batches, one per finish.
  function surface(m,pts,c,uv){
    const b=surfaces[m]||(surfaces[m]={p:[],ix:[],color:[],uv:[]});
    const first=b.p.length/3,cl=rgb(c);
    for(let j=0;j<pts.length;j++){
      b.p.push(...pts[j]);b.color.push(...cl);
      if(uv)b.uv.push(...uv[j]);
      if(j>=2)b.ix.push(first,first+j-1,first+j);
    }
  }
  function quad(m,p,q,r,s,c){surface(m,[p,q,r,s],c);}
  function beam(a,b,depth,width,c,m='frame'){
    const w=sub(b,a),u=unit(w),v=unit(cross(Math.abs(u[2])>.99?Y:Z,u)),h=cross(u,v);
    inst('box',m,lerp(a,b,.5),w,mul(v,depth),mul(h,width),c);
  }
  // Build one local, indexed geometry for each serviceable assembly. Reusing
  // the same buffer at every fixture avoids hundreds of per-screw draw calls.
  // A stand or balcony view never submits these small parts to the renderer.
  const detailMat=finish(0x818995,72,1.49,true);
  detailMat.side=T.FrontSide;
  geos.hex=new T.CylinderGeometry(1,1,1,6,1,false).rotateX(pi/2);
  const rubber=0x14171b,bronze=0xbe7f35,grey=0x757c83,chrome=0xc2c8cf;
  function assembly(name,make){
    const coords=[],normal=[],col=[],faces=[],mat=new T.Matrix4(),nmat=new T.Matrix3(),scratch=new T.Vector3();
    drafting=(g,p,u,v,w,c)=>{
      const {position,normal:ns}=g.attributes,index=g.index?.array;
      const start=coords.length/3,colour=rgb(c);
      mat.makeBasis(scratch.fromArray(u),new T.Vector3(...v),new T.Vector3(...w));
      mat.setPosition(...p);nmat.getNormalMatrix(mat);
      for(let i=0;i<position.count;i++){
        scratch.fromBufferAttribute(position,i).applyMatrix4(mat);
        coords.push(scratch.x,scratch.y,scratch.z);
        scratch.fromBufferAttribute(ns,i).applyNormalMatrix(nmat);
        normal.push(scratch.x,scratch.y,scratch.z);col.push(...colour);
      }
      const count=index?index.length:position.count;
      for(let i=0;i<count;i++)faces.push(start+(index?index[i]:i));
    };
    make();drafting=null;
    const g=new T.BufferGeometry();
    g.name=name;
    for(const [key,data] of [['position',coords],['normal',normal],['color',col]])
      g.setAttribute(key,new T.Float32BufferAttribute(data,3));
    g.setIndex(faces);g.computeBoundingSphere();
    return (p,dist,u=X,v=Y,w=Z)=>{
      const node=new T.LOD();node.name=name;
      node.matrix.makeBasis(new T.Vector3(...u),new T.Vector3(...v),new T.Vector3(...w));
      node.matrix.setPosition(...p);node.matrixAutoUpdate=false;
      if(drive)drive.objects.push([node,node.matrix.clone()]);
      const mesh=new T.Mesh(g,detailMat);mesh.name=name;
      mesh.matrixAutoUpdate=false;
      node.addLevel(mesh,0);node.addLevel(new T.Group(),dist,.042);
      root.add(node);
    };
  }
  function cap(p,n,r,color=chrome){
    rod(p,add(p,n,.288*r),r,color,'frame','tube');
    rod(add(p,n,r*.264),add(p,n,r*.731),r*.79,color,'frame','hex');
    disc(add(p,n,.747*r),n,r*.341,rubber);
  }
  function loom(path,r,c=black,samples=0){
    const curve=new T.CatmullRomCurve3(path.map(p=>new T.Vector3(...p)));
    const g=new T.TubeGeometry(curve,samples||path.length*2,r,7,false);
    drafting(g,[0,0,0],X,Y,Z,c);
  }
  function hoop(p,n,r,gauge,c=grey,angle=tau){
    const u=unit(cross(Math.abs(n[2])>.91?Y:Z,n)),v=cross(n,u);
    drafting(new T.TorusGeometry(r,gauge,5,18,angle),p,u,v,n,c);
  }
  function ribbox(p,d,c,bevel=.009){
    // Milled alloy plate with a chamfer around its four exposed corners.
    const x=d[0]/2,y=d[1]/2,z=d[2]/2,b=Math.min(bevel,x*.63,y*.63,z*.7);
    const ring=[[-x+b,-y],[x-b,-y],[x,-y+b],[x,y-b],[x-b,y],[-x+b,y],[-x,y-b],[-x,-y+b]];
    const shape=new T.Shape(ring.map(p=>new T.Vector2(...p)));
    shape.closePath();
    const g=new T.ExtrudeGeometry(shape,{depth:d[2]-b,bevelEnabled:true,bevelSize:.42*b,
      bevelThickness:b*.5,bevelSegments:1,steps:1,curveSegments:1});
    drafting(g,up(p,-z+.5*b),X,Y,Z,c);
  }
  // Arc-length traversal, starting at the east tangent of the north-east corner.
  function rounded(a,b,r,t){
    const hx=a-r,hy=b-r,arc=pi*r/2;
    let l=(((t%1)+1)%1)*(4*hx+4*hy+tau*r);
    for(let q=0;q<4;q++){
      const center=[q===0||q===3?hx:-hx,q<2?hy:-hy,0];
      if(l<=arc){
        const n=xy(q*pi/2+l/r);return {p:add(center,n,r),n,t:cross(Z,n)};
      }
      l-=arc;
      const len=q%2?2*hy:2*hx;
      if(l<=len || q===3){
        const n=xy((q+1)*pi/2),v=cross(Z,n);
        return {p:add(add(center,n,r),v,l),n,t:v};
      }
      l-=len;
    }
  }
  function contour(a,b,r,segments=16){
    const pts=[];
    for(let q=0;q<4;q++){
      const center=[q===0||q===3?a-r:r-a,q<2?b-r:r-b,0];
      for(let i=0;i<=segments;i++)pts.push(add(center,xy((q+i/segments)*pi/2),r));
    }
    return pts;
  }
  const circle=(r,n=120)=>Array.from({length:n},(_,i)=>mul(xy(i*tau/n),r));
  function eachEdge(points,fn){
    let q=points[points.length-1];
    for(const p of points){fn(q,p);q=p;}
  }
  function slab(points,z0,z1,color,m='plates',topColor=color,topMat=m){
    eachEdge(points,(p,q)=>{
      quad(m,at(p,z0),at(q,z0),at(q,z1),at(p,z1),color);
      if(topMat)surface(topMat,[[0,0,z1],at(p,z1),at(q,z1)],topColor);
    });
  }
  function rim(points,z,w,color,m='strip'){
    eachEdge(points,(p,q)=>rod(at(p,z),at(q,z),w,color,m));
  }
  function truss(a,b,w,h,pitch,r,coat=silver){
    const n=unit(sub(b,a)),u=unit(cross(Math.abs(n[2])>.99?Y:Z,n)),v=cross(n,u);
    const d=Math.max(2,Math.round(norm(sub(b,a))/pitch)),corners=[];
    for(const i of [[1,1],[-1,1],[-1,-1],[1,-1]])corners.push(add(mul(u,i[0]*w*.5),v,i[1]*h*.5));
    for(let j=0;j<4;j++){
      const p=corners[j],q=corners[(j+1)%4];
      rod(add(a,p),add(b,p),r,coat,'frame',r>.105?'tube':'strut');
      for(let k=0;k<d;k++){
        const s=lerp(a,b,k/d),t=lerp(a,b,(k+1)/d);
        if(k%2===0)rod(add(s,p),add(s,q),r*.62,metal);
        rod(add(s,k%2?p:q),add(t,k%2?q:p),r*.62,coat,'frame',r>.105?'tube':'wire');
      }
      rod(add(b,p),add(b,q),r*.61,metal);
    }
  }
  // Vertex-coloured geometry uses the same lighting as the hardware instances.
  materials.plates=finish(0x263548,47,.54,true);
  materials.shell=finish(0x141921,19,.075,true);
  materials.canopy=finish(0x243041,25,.25,true);
  materials.citylit=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,color:0x757c88});
  const halo={p:[],seed:[],lanes:[]}, audience={p:[],seed:[]};
  function lightDot(p,size,mix,intensity,phase=0){
    halo.lanes.push(activeLane<0?stripGroup(p):activeLane);
    if(drive)drive.dots.push(halo.p.length);
    halo.p.push(...p);halo.seed.push(size,mix,intensity,phase);
  }
  function stick(p,stand){
    const h=stand?rand(1.12,1.89):rand(.99,1.87);
    audience.p.push(p[0]+rand(-.256,.256),p[1]+rand(-.20,.20),p[2]+h);
    const q=random();
    audience.seed.push(rand(.384,.766),q,rand(.22,1.28)*(random()<.198?.037:1.),rand(0,6.28));
  }

  // Soft capsules for the light-stick sea, and a second single draw for optical bloom.
  // Distances are angular, so bright points neither disappear overhead nor grow
  // into large billboards when the camera walks through the front rows.
  function makeDots(buffer,people){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(buffer.p,3));
    g.setAttribute('info',new T.Float32BufferAttribute(buffer.seed,4));
    if(!people)g.setAttribute('venueLane',new T.Float32BufferAttribute(buffer.lanes,1));
    const mat=new T.ShaderMaterial({
      uniforms,transparent:true,blending:T.AdditiveBlending,depthWrite:false,toneMapped:true,
      defines:people?{LIGHT_STICKS:1}:{},
      vertexShader:`
        uniform vec3 uA,uB,audienceTint;
        uniform float chooseAudience,crowdLevel,air;
        #ifndef LIGHT_STICKS
          attribute float venueLane;
          uniform vec4 venueDesk[12];
        #endif
        uniform float viewport,power,bright,motion,now;
        attribute vec4 info;
        varying vec3 tint;
        varying float intensity;
        varying vec2 lean;
        varying float device;
        void main(){
          vec3 p=position;
          float angle=info.w;
          device=0.;
          float clock=now*(0.65+0.56*motion);
          float wave=sin(-clock*1.34+p.x*.104+p.y*.081+p.z*.34);
          float flicker=sin(clock*1.8+angle);
          #ifdef LIGHT_STICKS
            device=step(.88,info.y);
            float phase=angle*8.56+clock*(.76+.82*info.y);
            float sweep=sin(phase);
            float tilt=sin(angle*11.82);
            p.xy+=vec2(.181*sweep,.115*flicker)+vec2(.057,.041)*wave;
            p.z+=.129*sin(angle+clock*1.73)+.069*flicker;
            angle=(.51*sweep+.32*wave+.417*tilt)*(1.-device*.76);
            vec3 body=mix(uA,uB,info.y<.23?.66:info.y*.21);
            vec3 autoTint=mix(max(body,vec3(.006)),vec3(.048,.19,.68),.5+.15*sin(info.w*13.));
            vec3 custom=mix(audienceTint,vec3(1.),pow(info.y,6.)*.451);
            tint=mix(autoTint,custom,chooseAudience);
            if(device>.5)tint=mix(vec3(.81,.915,1.),tint,.15+.12*info.x);
            float swayOffset=sin(.176*p.x-.117*p.y+.102*p.z+clock*.58)*.16;
            float section=1.+swayOffset+.167*sin(p.y*.632+p.z*.429+clock*.72);
            float glint=pow(max(0.,cos(phase*1.54)),14.);
            intensity=info.z*mix(.283+.34*power,.541,chooseAudience)*section;
            intensity*=crowdLevel*max(.072,.641+.237*wave+.28*flicker+.352*glint);
          #else
            tint=mix(uA,uB,info.y);
            if(info.y>1.)tint=mix(uB,vec3(.872,.94,1.),.721);
            vec4 assigned=venueDesk[int(venueLane+.5)];
            if(assigned.x>=0.)tint=assigned.rgb;
            intensity=info.z*bright*(.47+.685*power)*(.91+.09*sin(angle+clock*2.14))*assigned.w;
            intensity*=.65+.35*air;
          #endif
          lean=vec2(cos(angle),sin(angle));
          vec4 view=modelViewMatrix*vec4(p,1.);
          gl_Position=projectionMatrix*view;
          float d=max(-view.z,.1);
          float px=viewport*.5*projectionMatrix[1][1]*info.x/d;
          #ifdef LIGHT_STICKS
            gl_PointSize=clamp(px*(.882-.212*device),1.61,54.);
            intensity*=smoothstep(1.9,7.2,d)*min(1.19,.72+px*.112)*exp(-.000006*d*d);
          #else
            gl_PointSize=clamp(px,2.4,118.);
            intensity*=smoothstep(.08,.5,d)*min(1.,.4+px*.107)*exp(-.000005*d*d);
          #endif
        }
      `,
      fragmentShader:`
        varying vec3 tint;
        varying float intensity;
        varying vec2 lean;
        varying float device;
        void main(){
          vec2 c=gl_PointCoord*2.-1.;
          float r2=dot(c,c);
          if(r2>1.)discard;
          #ifdef LIGHT_STICKS
            vec2 d=vec2(dot(c,lean),dot(c,vec2(-lean.y,lean.x)));
            float r=length(vec2(d.x,max(0.,abs(d.y)-.306)));
            float s=clamp(fwidth(r),.035,.58);
            float core=1.-smoothstep(.029,.059+s,r);
            float phone=1.-smoothstep(.033,.091+s,length(max(abs(d)-vec2(.143,.259),0.)));
            float glow=exp(-r2*5.47);
            float light=(mix(core,phone,device)+.254*glow)*intensity;
            gl_FragColor=vec4(tint*1.164,clamp(light,0.,1.29));
          #else
            float core=exp(-r2*37.);
            float glint=max(exp(-r2*5.77)-.004,0.);
            gl_FragColor=vec4(tint*1.36,(core*.64+glint*.34)*intensity);
          #endif
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }
      `
    });
    const dots=new T.Points(g,mat);
    dots.name=people?'席位 · 分区荧光棒':'光学镜片 · 局部光晕';
    const size=new T.Vector2();
    dots.onBeforeRender=(renderer)=>{
      const target=renderer.getRenderTarget();
      uniforms.viewport.value=target?target.height:renderer.getDrawingBufferSize(size).y;
    };
    dots.frustumCulled=false;dots.renderOrder=people?1:4;root.add(dots);
    return dots;
  }
  // Reflect only the stage's luminous and opaque features. The deck, ground,
  // truss webs and upper stands never enter the auxiliary pass. It is bounded
  // by a 640 x 360 offscreen target, independent of the main post-process size.
  const reflectionStats={passes:0,skipped:0,width:0,height:0};
  let wantMirror=true,forceMirror=true,mirrorRequest='',reflectionPass=false;
  function installMirror(deck){
    let target=null,lastTime=-1,lastStamp=0,registered=-1;
    const eye=new T.PerspectiveCamera(),look=new T.Vector3(),world=new T.Matrix4(),
          projection=new T.Matrix4(),plane=new T.Plane(),n=new T.Vector3(0,1,0),
          bias=new T.Matrix4().set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1),
          clip=new T.Vector4(),corner=new T.Vector4(),size=new T.Vector2();
    const layer=27,level=2.9;
    eye.layers.set(layer);
    function setupLayers(){
      for(const child of root.children){
        const m=child.material;
        if(child===deck||!m)continue;
        if(m===materials.plates||m===materials.glass||m===materials.strip||
           m===materials.strip2||m===materials.lamp2||m===materials.lamp||
           (m===materials.cabinet&&child.geometry===geos.box)||child.isPoints)
             child.layers.enable(layer);
      }
      // Actual moving LED panels, beams, light sources and nearby backline.
      for(const child of scene.children)if(child!==root)child.traverse(o=>{
        if(o.isLight||o.isPoints||o.isInstancedMesh||o.isMesh&&o.parent===scene)
          o.layers.enable(layer);
        if(o.isMesh&&o.parent!==scene){
          const g=o.geometry;
          if(!g.boundingSphere)g.computeBoundingSphere();
          const at=g.boundingSphere.center.clone().applyMatrix4(o.matrixWorld);
          const tris=(g.index?.count||g.attributes.position.count)/3;
          if(Math.abs(at.x)<47&&Math.abs(at.z)<27&&(tris<5500||Math.abs(at.z)<22))
             o.layers.enable(layer);
        }
      });
      registered=scene.children.length;
    }
    deck.onBeforeRender=function(renderer,stage,cam){
      if(reflectionPass||!wantMirror||!cam.isPerspectiveCamera||cam.matrixWorld.elements[13]<level+.065){
        uniforms.deckOn.value=0;return;
      }
      if(registered!==scene.children.length)setupLayers();
      const previous=renderer.getRenderTarget(),now=performance.now(),t=uniforms.now.value;
      const moved=!world.equals(cam.matrixWorld)||!projection.equals(cam.projectionMatrix);
      if(target&&!moved&&!forceMirror&&(t===lastTime||now-lastStamp<31&&Math.abs(t-lastTime)<.048)){
        reflectionStats.skipped++;uniforms.deckOn.value=1;return;
      }
      if(!target){
        target=new T.WebGLRenderTarget(640,360,{
          type:renderer.extensions.has('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType,
          minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true
        });
        target.texture.name='台面反射 · 低分辨率';
        uniforms.deckMap.value=target.texture;
        deck.geometry.addEventListener('dispose',()=>target.dispose());
      }
      world.copy(cam.matrixWorld);projection.copy(cam.projectionMatrix);
      renderer.getDrawingBufferSize(size);
      const aspect=Math.max(.28,Math.min(3.2,size.x/Math.max(1,size.y)));
      const width=Math.round(Math.min(640,360*aspect)),height=Math.round(width/aspect);
      if(width!==target.width||height!==target.height)target.setSize(width,height);
      reflectionStats.width=width;reflectionStats.height=height;
      eye.position.setFromMatrixPosition(world);
      eye.position.y=2*level-eye.position.y;
      eye.up.setFromMatrixColumn(world,1);eye.up.y*=-1;
      look.setFromMatrixColumn(world,2);look.y*=-1;
      eye.lookAt(look.negate().add(eye.position));eye.far=cam.far;
      eye.updateMatrixWorld(true);eye.projectionMatrix.copy(projection);
      uniforms.deckView.value.copy(bias).multiply(projection).multiply(eye.matrixWorldInverse).multiply(deck.matrixWorld);
      // Move the near plane onto the floor so below-deck elements cannot
      // occult a reflection. The camera remains in normal Three.js Y-up space.
      plane.set(n,-level-.012).applyMatrix4(eye.matrixWorldInverse);
      clip.set(plane.normal.x,plane.normal.y,plane.normal.z,plane.constant);
      corner.set(Math.sign(clip.x),Math.sign(clip.y),1,1).applyMatrix4(cam.projectionMatrixInverse);
      const den=clip.dot(corner);
      if(den<.0001){uniforms.deckOn.value=0;return;}
      clip.multiplyScalar(2/den);
      const e=eye.projectionMatrix.elements;
      e[2]=clip.x;e[6]=clip.y;e[10]=clip.z+1;e[14]=clip.w;
      eye.projectionMatrixInverse.copy(eye.projectionMatrix).invert();
      const shadows=renderer.shadowMap.autoUpdate,xr=renderer.xr.enabled;
      reflectionPass=true;
      try{
        renderer.xr.enabled=false;renderer.shadowMap.autoUpdate=false;
        renderer.setRenderTarget(target);
        renderer.state.buffers.depth.setMask(true);
        if(!renderer.autoClear)renderer.clear();
        renderer.render(stage,eye);
        uniforms.deckOn.value=1;
        reflectionStats.passes++;forceMirror=false;lastTime=t;lastStamp=now;
      }finally{
        renderer.setRenderTarget(previous);
        renderer.shadowMap.autoUpdate=shadows;renderer.xr.enabled=xr;
        if(cam.viewport)renderer.state.viewport(cam.viewport);
        reflectionPass=false;
      }
    };
  }
  // The analytic projection also covers the low-power setting and the rare
  // case of a camera skimming the physical plane from below.
  materials.mirror=new T.ShaderMaterial({
    uniforms,side:T.DoubleSide,
    vertexShader:`
      varying vec3 p;
      varying vec4 deckUV;
      uniform mat4 deckView;
      void main(){
        p=position;deckUV=deckView*vec4(p,1.);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }
    `,
    fragmentShader:`
      varying vec3 p;
      varying vec4 deckUV;
      uniform float deckOn;
      uniform sampler2D deckMap;
      uniform vec4 venueDesk[12];
      uniform vec3 uA,uB;
      uniform float power,bright,now,lift,gap,yaw,flip,mapMix,mapOn,screenGain;
      uniform sampler2D mapA,mapB;
      float hash21(vec2 a){
        vec3 b=fract(vec3(a.xyx)*vec3(.1031,.1030,.0973));
        b+=dot(b,b.yzx+33.33);
        return fract((b.x+b.y)*b.z);
      }
      float oblong(vec2 v, vec2 h, float r){
        vec2 d=abs(v)-h+vec2(r);
        return length(max(d,0.))+min(max(d.x,d.y),0.)-r;
      }
      vec3 screen(vec2 uv){
        vec3 c=mix(texture2D(mapA,uv,1.73).rgb,texture2D(mapB,uv,1.73).rgb,mapMix);
        return mix(mix(uA,uB,uv.y)*.36,c,mapOn);
      }
      vec4 panelHit(vec3 eyeRay,vec2 norm,vec2 axis,float depth,float width){
        float dn=-dot(eyeRay.xy,norm);
        float dist=dot(p.xy,norm)-depth;
        float along=dist/max(.0001,dn);
        if(dn<=.001||along<0.)return vec4(0.);
        vec3 here=p+eyeRay*along;
        float side=dot(here.xy,axis)/width;
        if(abs(side)>.5)return vec4(0.);
        float z=here.z-19.55-lift;
        float band=abs(z)-.5*gap;
        float on=smoothstep(-.08,.22,band)*(1.-smoothstep(7.41,7.65,band));
        vec2 uv=vec2(side+.5,.5+sign(z)*band/15.);
        if(width<40.)uv.x=.5+side*.45588235;
        vec3 a=screen(uv)*on*(1.-.009*yaw);
        // At full height the flip strip is closer than the suspended wall.
        float h=flip*1.5707963;
        float base=width>40.?16.55:34.82;
        vec3 n=vec3(norm*sin(h),cos(h));
        vec3 org=vec3(norm*base,3.05);
        float denom=dot(eyeRay,n);
        if(denom<-.001&&flip>.12){
          float d2=dot(org-p,n)/denom;
          vec3 f=p+d2*eyeRay;
          float u=dot(f.xy,axis)/(width>40.?64.:24.9);
          float h2=dot(f-org,vec3(-norm*cos(h),sin(h)))/5.;
          if(d2>0.&&h2>=0.&&h2<=1.&&abs(u)<.5){
            a=screen(vec2(u+.5,h2))*smoothstep(.12,.57,flip)*.81;
          }
        }
        return vec4(a,1.);
      }
      void main(){
        vec3 cameraB=vec3(cameraPosition.x,-cameraPosition.z,cameraPosition.y);
        vec3 incident=normalize(p-cameraB);
        float distanceToEye=length(cameraB-p);
        vec3 r=reflect(incident,vec3(0.,0.,1.));
        float speckle=hash21(floor(153.*p.xy));
        vec2 tile=floor(p.xy*.5);
        float rough=hash21(tile);
        r.xy+=vec2(speckle-.5,rough-.5)*.007;
        vec3 reflection;
        float fres=.118+.312*pow(1.-clamp(r.z,0.,1.),3.);
        if(deckOn>.5){
          vec2 footprint=deckUV.xy/max(.00001,deckUV.w);
          vec2 grain=vec2(speckle-.5,hash21(floor(p.xy*53.))-.5);
          footprint+=grain*vec2(.0015,.0026)+vec2(rough-.5,hash21(tile+1.)-.5)*.002;
          float blur=.5+.953*rough+.44*(1.-r.z);
          vec3 reflected=textureLod(deckMap,footprint,blur).rgb;
          reflected=mix(reflected,textureLod(deckMap,footprint,blur+2.06).rgb,.192);
          reflection=min(reflected,vec3(5.6));
        }else{
          vec4 fy=panelHit(r,vec2(0.,-sign(r.y)),vec2(sign(r.y),0.),15.644,68.);
          vec4 fx=panelHit(r,vec2(-sign(r.x),0.),vec2(0.,-sign(r.x)),34.144,31.);
          reflection=(fy.rgb+fx.rgb)*screenGain;
        }
        float dist=oblong(p.xy,vec2(45.85,25.85),7.36);
        float ring=length(p.xy);
        vec3 base=mix(vec3(.006,.009,.017),vec3(.015,.021,.033),rough*.59+speckle*.098);
        vec3 chroma=mix(uA,uB,.147+.078*sin(p.x*.24+now*.62));
        float lip=exp(-abs(dist+.9)*4.)+.56*exp(-abs(dist+4.10)*3.)+.51*exp(-abs(dist+7.1)*3.);
        lip+=exp(-abs(ring-8.72)*3.)+.75*exp(-abs(ring-15.12)*2.2)+.27*exp(-abs(ring-17.3)*3.);
        vec2 top=p.xy+r.xy*30.8/max(.055,r.z);
        float overhead=exp(-abs(oblong(top,vec2(44.,24.),7.82))*.67)+.67*exp(-abs(length(top)-13.)*1.23);
        int side=abs(p.x)>abs(p.y)*(ring>19.?1.74:1.)?(p.x>0.?1:3):(p.y<0.?0:2);
        vec4 low=venueDesk[4+side],high=venueDesk[8+side];
        vec3 down=(high.x>=0.?high.rgb:chroma)*high.w;
        chroma=(low.x>=0.?low.rgb:chroma)*low.w;
        base+=bright*(chroma*(.011+.092*lip)+down*.12*overhead)*(.14+.92*power);
        base+=reflection*fres*(.851+.203*rough);
        vec2 st=min(fract(.5*p.xy),1.-fract(.5*p.xy));
        float grain=min(st.x,st.y);
        // Recessed fasteners and panel seams stay in world space as the
        // camera crosses the 2 m modules. Fine marks fade before aliasing.
        float nearEye=1.-smoothstep(5.,26.,distanceToEye);
        float perPixel=clamp(fwidth(grain),.0001,.049);
        float valley=1.-smoothstep(.0007,.003+perPixel,grain);
        float hole=length(st-vec2(.019));
        float bolt=1.-smoothstep(.0031,.0068,hole);
        float lip2=(1.-smoothstep(.002,.004,abs(hole-.007)))*nearEye;
        float fine=hash21(floor(p.xy*vec2(36.,553.)));
        float wear=hash21(floor(p.xy*vec2(265.,17.)));
        base*=1.-valley*(.068+.73*nearEye);
        base*=1.-bolt*.8*nearEye;
        base+=lip2*(.026+.13*wear)*chroma;
        base*=.847+.103*rough+.091*speckle+.109*nearEye*(fine-.5);
        float nearPylon=length(max(abs(abs(p.xy)-vec2(29.4,11.7))-vec2(.97),0.));
        base*=.384+.616*smoothstep(.04,.89,nearPylon);
        float hub=smoothstep(6.8,7.47,ring);
        base*=.26+.74*hub;
        gl_FragColor=vec4(mix(vec3(.014,.021,.033),base,exp(-.00000484*distanceToEye*distanceToEye)),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `
  });
  // Woven black masking below the stage and on the outer roof frame.
  // The horizontal fabric's world-space UV length keeps the weave and
  // tension folds continuous as each layer rounds the four corners.
  materials.skirt=new T.ShaderMaterial({
    side:T.DoubleSide,uniforms,vertexShader:`
      varying vec2 stripWorld;
      varying float eyeDistance;
      void main(){
        vec4 v=modelViewMatrix*vec4(position,1.);
        stripWorld=uv;eyeDistance=length(v.xyz);
        gl_Position=projectionMatrix*v;
      }`,
    fragmentShader:`
      varying vec2 stripWorld;
      varying float eyeDistance;
      uniform vec3 uA,uB;
      uniform float power;
      void main(){
        vec2 t=vec2(stripWorld.x,clamp(stripWorld.y,0.,1.));
        float s=t.x+.009*sin(t.x*4.+t.y*2.9);
        float fold=sin(13.2*s+sin(s*5.3))*.43+.32*sin(33.9*s+.3*t.y)+.25*cos(64.3*s);
        float grid=cos(913.*s)*cos(1265.*t.y);
        float seam=abs(fract(t.x/3.097+.5)-.5);
        float cord=1.-smoothstep(.001,.004+fwidth(seam),seam);
        float weave=grid*(1.-smoothstep(.3,3.,eyeDistance));
        vec3 reflected=mix(uA,uB,.18)*power;
        vec3 black=vec3(.0032,.0047,.0071)+reflected*(.0027+.0091*pow(t.y,4.));
        vec3 c=black*(.82+.235*fold+.22*weave+.14*cord);
        c+=reflected*pow(t.y,33.)*.022;
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  function drape(a,b,r,lo,hi){
    let d=0;
    eachEdge(contour(a,b,r,26),(p,q)=>{
      const e=d+norm(sub(q,p));
      surface('skirt',[at(p,lo),at(q,lo),at(q,hi),at(p,hi)],white,[[d,0],[e,0],[e,1],[d,1]]);
      d=e;
    });
  }
  drape(46.609,26.609,8.106,.045,2.352);
  drape(44.026,24.026,7.876,34.139,35.824);
  materials.relays=new T.ShaderMaterial({uniforms,vertexShader:`
      varying vec2 tv;
      void main(){
        tv=uv;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
      }`,fragmentShader:`
      varying vec2 tv;
      uniform float screenGain,mapMix;
      uniform sampler2D mapA,mapB;
      void main(){
        vec2 t=vec2(.5+.422*(tv.x-.5),tv.y);
        vec3 c=mix(texture2D(mapA,t).rgb,texture2D(mapB,t).rgb,mapMix);
        float scan=.93+.07*cos(tv.y*318.);
        vec3 cool=vec3(.032,.055,.089);
        gl_FragColor=vec4((cool+c*vec3(.22,.25,.31))*screenGain*scan,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  // Layered deck and recessed spring lines. The 22 wedge monitors and the
  // central powered lift are assembled by the main viewer.
  slab(contour(46.5,26.5,8),.05,2.55,carbon,'plates',iron);
  slab(contour(46.24,26.24,7.74),2.55,2.8,iron,'plates',metal);
  slab(contour(45.85,25.85,7.36),2.78,2.9,black,'plates',white,'mirror');
  for(const h of [.31,1.85,2.37])rim(contour(46.51,26.51,8),h,.045,metal,'frame');
  rim(contour(46.53,26.53,8),2.392,.049,white,'strip');
  rim(contour(46.61,26.61,8),2.723,.026,silver,'frame');
  for(let i=0;i<144;i++){
    const {p,t,n}=rounded(46.5,26.5,8,i/144);
    box(at(p,1.04),[.085,.18,2.0],metal,'frame',t,mul(n,-1));
    if(i%12===4 && Math.abs(p[1])>4.2){
      box(at(add(p,n,.184),1.291),[1.928,.213,1.148],carbon,'cabinet',t,mul(n,-1));
      panel(at(add(p,n,.294),1.303),t,Z,1.82,1.028,white,'relays');
      box(at(add(p,n,.299),.743),[.063,.019,.019],0x72ffad,'steady',t,mul(n,-1));
      for(const s of sides)box(at(add(add(p,n,.071),t,.414*s),1.227),[.093,.211,1.22],metal,'frame',t,mul(n,-1));
    }
  }
  for(const d of [.9,3.8,4.1,7.1]){
    rim(contour(45.85-d,25.85-d,Math.max(.8,7.36-d*.72)),2.925,.036,d===3.8?silver:white,d===3.8?'frame':'strip');
  }
  for(const r of [7.2,8.5,8.75,11.5,14.8,15.2,17.3]){
    rim(circle(r,112),2.926,.044,r===11.5?metal:white,r===11.5?'frame':'strip');
  }
  for(let i=0;i<120;i++){
    const u=xy(i*tau/120);
    rod(at(mul(u,15.28),2.93),at(mul(u,i%5===0?16.95:15.77),2.93),.04,white,'strip');
    if(i%5===0)rod(at(mul(u,9),2.93),at(mul(u,14.7),2.93),.04,brass,'frame');
  }
  const stairKit=assembly('两翼 · 防滑踏板、侧腹梁与护栏扣件',()=>{
    for(const s of sides){
      const side=[0,s,0];
      const a=[-2.75,s*2.63,2.45],b=[2.75,s*2.63,-.35];
      beam(up(a,-1.151),up(b,-1.151),.125,.142,metal);
      beam(up(a,-.866),up(b,-.866),.032,.043,grey);
      for(let j=0;j<5;j++){
        const top=lerp(a,b,j/4);
        for(const offset of [0,-.53,-.871,-1.067]){
          const p=up(top,offset);
          rod(up(p,-.047),up(p,.032),.061,grey,'frame','cylinder');
          cap(add(p,side,.059),side,.019,chrome);
        }
        const foot=up(top,-1.061);
        box(foot,[.129,.157,.202],iron);
        for(const z of [-.063,.063])cap(add(up(foot,z),side,.081),side,.02,chrome);
        if(j<4){
          const q=lerp(a,b,(j+1)/4);
          beam(up(top,-.516),up(q,-1.075),.039,.041,metal);
        }
      }
      rod(a,add(a,X,-.536),.043,grey,'frame','tube');
      rod(add(a,X,-.536),up(add(a,X,-.536),-.961),.044,grey,'frame','tube');
      cap(add(b,X,.024),X,.041);
      ribbox(up(b,-1.121),[.274,.27,.076],metal);
      for(const j of sides)cap(up(add(b,X,.095*j),-1.082),Z,.024,chrome);
    }
    for(let i=0;i<16;i++){
      const x=46.66+i*.34-49.25,h=(16-i)*2.9/16-1.45;
      ribbox([x+.15,0,h-.047],[.059,5.21,.068],metal);
      for(const j of [-1,0,1]){
        const y=1.728*j;
        box([x-.063,y,h+.012],[.026,1.696,.022],rubber);
        box([x-.023,y,h+.012],[.026,1.696,.022],rubber);
        box([x+.017,y,h+.012],[.026,1.696,.022],rubber);
        box([x+.087,y,h+.009],[.011,1.703,.016],grey);
        for(const s of sides){
          cap([x+.18,y+.717*s,h-.048],X,.014,chrome);
          cap([x-.112,y+.772*s,h+.011],Z,.011,chrome);
        }
      }
      for(const s of sides){
        box([x,2.371*s,h+.018],[.316,.145,.025],rubber);
        for(let j=0;j<4;j++)
          beam([x-.152+.076*j,2.306*s,h+.034],[x-.09+.076*j,2.437*s,h+.034],.036,.007,0xd7a845);
      }
    }
  });
  materials.grip=new T.ShaderMaterial({
    uniforms,vertexShader:`
      varying vec2 tex;
      void main(){
        tex=uv;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
      }`,fragmentShader:`
      uniform vec3 uA,uB;
      uniform float power;
      varying vec2 tex;
      void main(){
        vec2 p=tex*vec2(7.,113.);
        vec2 q=fract(p)-.5;
        float signA=mod(floor(p.x)+floor(p.y),2.)*2.-1.;
        vec2 d=vec2(q.x+signA*q.y,q.y-signA*q.x);
        float rib=1.-smoothstep(.049,.143,length(max(abs(d)-vec2(.33,.021),0.)));
        float show=1.-smoothstep(.31,1.5,fwidth(p.x)+fwidth(p.y));
        float shade=.55+.8*(1.-tex.x);
        vec3 ambient=vec3(.019,.023,.031)+mix(uA,uB,.21)*power*.019;
        gl_FragColor=vec4(ambient*shade*(.91+show*rib*(.73+2.1*d.y)),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  for(const sign of sides){
    stairKit([sign*49.25,0,1.45],22,mul(X,sign),mul(Y,sign));
    box([sign*46.246,0,2.953],[.807,5.23,.039],carbon,'cabinet');
    for(const y of [-4.1,4.1])for(let i=0;i<11;i++)box([sign*(17.5+2.28*i),y,2.933],[1.79,.085,.037],white,'strip');
    for(const x of [-40,40])for(let i=0;i<7;i++)box([x,sign*(6.1+i*.48),2.94],[4,.16,.035],white,'strip');
    for(let i=0;i<16;i++){
      const h=2.9/16*(16-i);
      box([sign*(46.66+i*.34),0,h/2],[.35,5.2,h],iron);
      panel([sign*(46.627+i*.34),0,h+.007],mul(X,sign),mul(Y,sign),.269,5.125,white,'grip');
      box([sign*(46.8+i*.34),0,h],[.041,5.095,.041],0x94a5bf,'strip2');
    }
    for(const y of [-2.63,2.63]){
      const a=[sign*46.5,y,3.9],b=[sign*52,y,1.1];
      for(const dz of [0,-.53])rod(up(a,dz),up(b,dz),.043,silver,'frame','tube');
      for(let j=0;j<5;j++){const p=lerp(a,b,j/4);rod(p,up(p,-1.15),.047,silver,'frame','tube');}
    }
  }
  // The central trap is made up of radial replaceable deck plates and
  // recessed uplights. The middle 9.6 m stay clear for the lifting sculpture.
  materials.rostrum=new T.ShaderMaterial({
    uniforms,vertexShader:`
      varying vec3 pos;
      void main(){pos=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(pos,1.);}
    `,fragmentShader:`
      varying vec3 pos;
      uniform vec3 uA,uB;
      uniform vec4 venueDesk[12];
      uniform float power,now;
      float line(float d,float w){return 1.-smoothstep(0.,w+max(.00014,.57*fwidth(d)),abs(d));}
      void main(){
        float r=length(pos.xy),a=atan(pos.y,pos.x);
        float m=3.819718634*a;
        float joint=abs(fract(m+.5)-.5)*r*.26179939;
        float sector=floor(m+.5);
        float variation=fract(sin(sector*4.135+123.1)*193.482);
        float grain=fract(sin(dot(floor(pos.xy*321.),vec2(77.,42.)))*196.425);
        float groove=line(joint,.012)*smoothstep(1.,1.24,r);
        groove=max(groove,max(line(r-1.125,.021),line(r-4.827,.024)));
        float shoulder=line(r-4.906,.012)+line(r-5.694,.026)+line(r-6.082,.013);
        vec3 E=normalize(vec3(cameraPosition.x,-cameraPosition.z,cameraPosition.y)-pos);
        float grazing=pow(1.-clamp(E.z,0.,1.),3.);
        float sheen=.25+.75*pow(max(0.,cos(2.*a+atan(E.x,E.y)*2.)),9.);
        vec3 ink=mix(uA,uB,.27+.17*sin(now*.33));
        int side=abs(pos.x)>abs(pos.y)?(pos.x>0.?1:3):(pos.y<0.?0:2);
        vec4 source=venueDesk[4+side];
        ink=(source.x>=0.?source.rgb:ink)*source.w;
        vec3 base=vec3(.007,.011,.018)*(.85+grain*.27+variation*.16);
        base+=ink*power*(.009+.021*sheen+.047*grazing);
        base+=shoulder*vec3(.065,.071,.083);
        base*=1.-.82*groove;
        gl_FragColor=vec4(base,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  const trapKit=assembly('升降台 · 楔形盖板、检修格栅与嵌灯',()=>{
    ribbox([0,0,0],[.249,.283,.019],metal);
    rod([0,0,.009],[0,0,.019],.103,black,'frame','cylinder');
    hoop([0,0,.025],Z,.098,.006,grey);
    for(const s of sides)for(const k of sides)cap([.101*s,.111*k,.011],Z,.009,chrome);
    for(const [x,h] of [[.381,-.194],[.701,-.394],[1.016,-.584]]){
      ribbox([x,.001,h],[.147,.479,.012],iron);
      for(let j=0;j<12;j++)box([x,-.174+.031*j,h+.006],[.108,.017,.003],black);
      for(const s of sides)cap([x,.221*s,h+.006],Z,.011,grey);
    }
    ribbox([-.68,0,.005],[.311,.369,.014],iron);
    ribbox([-.68,0,.014],[.09,.201,.007],black);
    for(const s of sides)for(const k of sides)cap([-.68+.111*s,.139*k,.013],Z,.012,grey);
    rod([-.679,-.082,.021],[-.679,.082,.021],.011,silver,'frame','tube');
  });
  for(const [j,r,z,h]of [[0,7.1,2.906,.214],[1,6.78,3.12,.19],[2,6.48,3.31,.2],[3,6.14,3.51,.2]]){
    const curve=circle(r,144);
    slab(curve,z,z+h,j%2===0?navy:metal,'plates',j===3?carbon:iron,j===3?'rostrum':'plates');
    rim(curve,z+h-.068,.022,j%2===0?white:0x98876b,j%2===0?'strip':'steady');
    rim(curve,z+h-.012,.016,grey,'frame');
    rim(curve,z+.033,.02,black,'cabinet');
  }
  geos.rostrumLens=new T.CircleGeometry(1,28);
  for(let i=0;i<48;i++){
    const u=xy(i*tau/48),v=cross(Z,u),p=at(mul(u,5.93),3.712);
    trapKit(p,16.8,u,v);
    inst('rostrumLens','lamp2',up(p,.024),mul(u,.087),mul(v,.087),Z,white);
    lightDot(up(p,.052),.77,1.4,.61,i);
    for(const [r,z] of [[7.1,3.025],[6.78,3.212],[6.48,3.412],[6.14,3.611]])
      box(at(mul(u,r),z),[.035,.036,.184],rubber,'cabinet',u,v);
  }
  // Rubber-covered cable runs and a guarded crossing at either entrance.
  for(let i=0;i<168;i++){
    const a=rounded(47.2,27.2,8.65,i/168).p,b=rounded(47.2,27.2,8.65,(i+1)/168).p;
    if(Math.max(Math.abs(a[1]),Math.abs(b[1]))<4.68)continue;
    const t=unit(sub(b,a)),n=cross(t,Z),p=at(lerp(a,b,.5),.023);
    box(p,[norm(sub(b,a))-.022,.445,.122],rubber,'cabinet',t,mul(n,-1));
    box(up(p,.071),[norm(sub(b,a))-.036,.239,.026],0x665435,'cabinet',t,mul(n,-1));
  }
  const towerKit=assembly('立柱 · 法兰、卡箍、锁销、卷线及检修梯',()=>{
    for(const s of sides){
      const outer=[s,0,0];
      const cx=.88*s;
      for(const k of sides){
        const foot=[cx,k*.88,0];
        ribbox(up(foot,.061),[.329,.347,.112],iron);
        ribbox(up(foot,.419),[.358,.355,.061],metal);
        rod(up(foot,.436),up(foot,.663),.126,grey,'frame','cylinder');
        for(const z of [.467,.626])hoop(up(foot,z),Z,.13,.011,chrome);
        rod(up(foot,.481),up(foot,.613),.139,metal,'frame','cylinder');
        for(const j of sides){
          const pin=add(up(foot,.549),X,j*.132);
          rod(pin,add(pin,X,.047*j),.036,grey,'frame','cylinder');
          cap(add(pin,X,j*.043),[j,0,0],.033,bronze);
          if(s===j)hoop(add(up(pin,-.033),X,j*.069),X,.044,.007,grey);
          for(const l of sides){
            const bolt=add(add(up(foot,.449),X,.128*j),Y,.128*l);
            cap(bolt,Z,.022);
          }
        }
        for(const z of [1.466,2.884]){
          rod(up(foot,z),up(foot,z+.124),.124,iron,'frame','cylinder');
          rod(up(foot,z+.032),up(foot,z+.084),.131,grey,'frame','tube');
          cap(add(up(foot,z+.058),outer,.132),outer,.022);
        }
      }
      const a=.279*s;
      for(let i=0;i<11;i++){
        const h=.453+i*.247;
        box([a,-.687,h],[.08,.061,.087],metal);
        cap([a,-.726,h],[0,-1,0],.014,grey);
      }
      for(let j=0;j<4;j++){
        const h=.528+j*.805;
        box([s*.33,-.585,h],[.17,.151,.069],grey);
        box([s*.426,-.715,h],[.123,.079,.077],metal);
        cap([s*.426,-.759,h],[0,-1,0],.017);
      }
      // Three insulated feeders and stamped vertical tray running alongside the ladder.
      for(let k=0;k<3;k++){
        const x=s*(.394+.039*k);
        rod([x,-.668,.044],[x,-.668,3.149],.017,k===1?0x343a49:rubber,'frame','tube');
      }
      ribbox([s*.638,-.796,.185],[.277,.233,.299],iron);
      box([s*.613,-.997,.191],[.139,.123,.151],grey);
      cap([s*.613,-1.061,.189],[0,-1,0],.032);
      for(const z of [.193,.663,1.525,2.331,3.059]){
        ribbox([s*.627,.161,z],[.14,.394,.148],metal);
        for(const k of sides)cap([s*.698,.165+k*.112,z],outer,.031);
      }
      for(let j=0;j<14;j++){
        const h=.594+.176*j;
        box([s*.521,.013,h],[.022,.824,.043],metal);
      }
    }
    const out=[0,-1,0];
    for(let i=-4;i<=4;i++)cap([.219*i,-1.061,.206],out,.023);
    ribbox([0,-1.074,.216],[.928,.051,.148],rubber);
    for(let i=-4;i<=4;i++)beam([i*.092-.024,-1.105,.161],[i*.092+.024,-1.105,.266],.019,.045,0xe2a644);
    loom([[-.434,-.68,.449],[-.462,-.733,.502],[-.586,-.817,.657],
          [-.685,-.814,.597],[-.716,-.793,.437],[-.708,-.804,.296]],.019,rubber);
  });
  const towerFoot=assembly('立柱 · 地脚螺栓、限位挡块、侧向撑板',()=>{
    ribbox([0,0,.029],[2.484,2.416,.069],iron,.029);
    for(const s of sides)for(const k of sides){
      const x=1.115*s,y=1.1*k;
      ribbox([x,y,.082],[.199,.17,.067],metal);
      cap([x,y,.118],Z,.047);
      beam([s*.881,k*1.152,.124],[s*.881,k*.945,.418],.084,.084,grey);
      beam([s*1.136,k*.882,.124],[s*.945,k*.882,.418],.079,.079,grey);
      cap([s*.61,y,.061],Z,.037);
      cap([x,k*.612,.061],Z,.037);
    }
  });

  // Four 10-section climbing towers. The lift rails, ladders and sleeves
  // are separate from the moving wall so their silhouettes show through its gaps.
  for(const sx of sides)for(const sy of sides){
    const x=sx*29.4,y=sy*11.7;
    towerFoot([x,y,2.91],18,mul(X,-sy),mul(Y,-sy));
    truss([x,y,2.91],[x,y,34.71],1.76,1.76,1.45,.114,silver);
    box([x,y,18.47],[1.04,1.04,31.12],black);
    for(const sign of sides){
      box([x+sign*.98,y+sy,18.75],[.064,.083,31.33],white,'strip');
      box([x+sign*.26,y+.63*sy,18.67],[.05,.064,31.38],alum);
    }
    for(let i=0;i<10;i++){
      const z=2.91+i*3.18;
      towerKit([x,y,z],11.5,mul(X,-sy),mul(Y,-sy));
      box([x,y,z+.19],[2.11,2.11,.196],iron);
      box([x,y,z+.315],[2.04,2.04,.055],metal);
      for(const s of sides){
        box([x,y+1.026*s,z+.319],[1.53,.017,.022],0x8faabe,'strip2');
        box([x+1.026*s,y,z+.319],[.017,1.53,.022],0x8faabe,'strip2');
      }
      for(const a of sides)for(const b of sides){
        box([x+.88*a,y+.88*b,z+.302],[.281,.281,.425],metal);
      }
      for(let k=0;k<11;k++)box([x,y+.68*sy,z+.453+k*.247],[.524,.038,.039],silver);
    }
    box([x,y,36.27],[3.6,3.6,.47],metal);
    for(let j=-2;j<=2;j++){
      box([x+j*.52,y,36.68],[.409,2.29,.54],carbon);
      rod([x+j*.52,y-1.12,36.95],[x+j*.52,y+1.12,36.95],.082,silver,'frame','tube');
    }
    box([x,y,37.05],[.191,.191,.226],signal,'steady');
  }
  for(const x of [-38,-30,-22,-14,-7,0,7,14,22,30,38])truss([x,-21,34.88],[x,21,34.88],1.04,1.5,2.2,.089,metal);
  for(const y of [-21,-16,-11.7,-6,0,6,11.7,16,21]){
    const a=Math.abs(y)>18?38:42;
    truss([-a,y,34.91],[a,y,34.91],1,1.74,2.43,.078,metal);
  }
  for(const z of [34.03,34.21,35.74,35.95])rim(contour(44,24,7.85),z,.1,silver,'frame');
  for(const z of [34.047,35.947])rim(contour(44.17,24.17,8.02,24),z,.028,white,'strip2');
  slab(contour(43.7,23.7,7.55),35.68,35.78,carbon,'plates',navy);
  const under=contour(43.7,23.7,7.55);
  eachEdge(under,(p,q)=>surface('plates',[[0,0,35.679],at(q,35.679),at(p,35.679)],black));
  for(let i=0;i<186;i++){
    const {p,t}=rounded(44,24,7.85,i/186);
    rod(at(p,34.06),at(p,35.95),.046,silver);
    rod(add(at(p,34.06),t,-.65),add(at(p,35.95),t,.65),.041,silver);
  }
  for(let x=-36;x<37;x+=4)box([x,0,35.84],[.161,46,.14],metal);
  for(const y of [-21,-15.5,-11.7,0,11.7,15.5,21]){
    const a=Math.abs(y)>16?37:41.75;
    box([0,y,36.01],[2*a,1.1,.135],iron);
    for(const s of sides){
      rod([-a,y+s*.52,36.28],[a,y+s*.52,36.28],.054,silver);
      for(let i=-36;i<=36;i+=6){
        box([i,y+s*.52,36.19],[.18,.13,.38],silver);
        if(s>0)box([i,y,36.23],[.251,.145,.142],i%12===0?signal:cream,'steady');
      }
    }
  }
  for(let i=-4;i<=4;i++)for(let j=-2;j<2;j++){
    const x=i*8.6,y=j*10.5;
    for(const s of sides)rod([x-4.25,y+5.25+5.2*s,36],[x+4.25,y+5.25-5.2*s,36],.101,metal);
    box([x,y+5.25,35.95],[.31,10.5,.16],metal);
  }
  for(const z of [33.47,33.79]){
    rim(circle(13,100),z,.129,silver,'frame');
    rim(circle(12.7,100),z,.061,white,'strip2');
  }
  // Continuous tubular truss, triangular gussets and cable drops.
  const ringBracket=assembly('聚光环 · 夹箍与双耳支架',()=>{
    hoop([0,0,.249],X,.135,.013,grey);
    for(const s of sides){
      box([s*.179,0,.122],[.022,.136,.158],metal);
      rod([s*.147,0,.091],[s*.209,0,.091],.045,iron,'frame','cylinder');
      cap([s*.21,0,.091],[s,0,0],.021);
      cap([s*.186,.043,.174],[s,0,0],.011);
    }
    hoop([0,0,.035],Z,.177,.008,chrome);
    for(let j=0;j<3;j++)hoop([0,0,.143+.014*j],Z,.176,.005,iron);
    for(let j=0;j<12;j++){
      const m=xy(j*tau/12),t=cross(Z,m);
      box(at(mul(m,.178),.08),[.032,.009,.045],rubber,'frame',t,mul(m,-1));
      if(j%2===0)cap(at(mul(m,.163),-.002),[0,0,-1],.007,chrome);
    }
    loom([[0,.154,.093],[0,.252,.112],[.042,.291,.17],[.17,.266,.296],[.258,.104,.414],[.283,0,.417]],.011);
  });
  for(let i=0;i<84;i++){
    const n=xy(i*tau/84),p=at(mul(n,13),33.22),next=at(mul(xy((i+1)*tau/84),13),33.22);
    activeLane=8+face(n[0],-n[1]);
    rod(up(p,.25),up(next,.57),.038,metal);
    rod(up(p,.57),up(next,.25),.038,metal);
    rod(up(p,.25),up(p,.57),.052,silver);
    if(i%3===0){
      rod(up(p,.57),up(p,1.21),.048,metal);
      rod(add(up(p,.57),n,-.39),add(up(p,.57),n,.33),.054,silver);
    }
    rod(up(p,.417),up(next,.417),.025,black,'frame','wire');
    rod(p,up(p,.32),.178,iron,'frame','cylinder');
    ringBracket(p,10.5,cross(Z,n),mul(n,-1),Z);
    if(i%3){
      disc(up(p,-.02),[0,0,-1],.151,white,'lamp2');
      lightDot(up(p,-.025),1.14,1.5,.73,i);
    }else lampRows.inner.push({x:p[0],y:p[2]-.02,z:-p[1],nx:n[0],nz:-n[1],lane:activeLane,kind:'ring'});
  }
  activeLane=-1;
  for(const sy of sides)for(let j=0;j<5;j++){
    const y=sy*(1.48+2.75*j);
    rod([-30.24,y,33.59],[30.24,y,33.59],.058,iron);
    for(let x=-30;x<=30;x+=6)rod([x,y,33.59],[x,y,34.39],.038,silver);
  }
  const pinSpot=assembly('吊灯 · 顶座、防坠索与防眩环',()=>{
    hoop([0,0,1.42],X,.064,.011,grey);
    rod([0,0,-.012],[0,0,.038],.076,metal,'frame','cylinder');
    hoop([0,0,-.037],Z,.211,.0075,chrome);
    hoop([0,0,-.151],Z,.211,.006,grey);
    hoop([0,0,-.184],Z,.175,.008,rubber);
    for(let j=0;j<12;j++){
      const n=xy(j*tau/12),t=cross(Z,n);
      for(let z=0;z<3;z++)
        box(at(mul(n,.209),-.117+.021*z),[.073,.009,.012],rubber,'frame',t,mul(n,-1));
      if(j%2===0){
        cap(at(mul(n,.166),.004),Z,.011,grey);
        cap(at(mul(n,.197),-.184),[0,0,-1],.009,chrome);
      }
    }
    for(const s of sides){
      rod([s*.068,0,-.005],[s*.068,0,.038],.028,rubber,'frame','cylinder');
      cap([s*.068,0,.038],Z,.012,grey);
      box([s*.046,0,1.36],[.019,.094,.122],iron);
      cap([s*.053,0,1.331],[s,0,0],.017);
    }
    loom([[.068,.014,.015],[.098,.034,.11],[.069,0,.23],[.058,.011,.82],[.094,.028,1.33],[.148,0,1.42]],.009);
    for(const h of [.153,.553,1.091,1.297])hoop([0,0,h],Z,.051,.0065,grey);
  });
  for(const sx of sides)for(const sy of sides)for(let i=0;i<11;i++)for(let j=0;j<5;j++){
    const p=[sx*(1.53+2.86*i),sy*(1.48+2.75*j),32.17];
    if(Math.abs(Math.hypot(p[0],p[1])-13)<.49)continue;
    rod(p,up(p,1.42),.037,metal,'frame','wire');
    rod(p,up(p,-.183),.211,carbon,'frame','cylinder');
    pinSpot(p,8.6);
    disc(up(p,-.185),[0,0,-1],.172,white,'lamp2');
    lightDot(up(p,-.19),.84,1.5,.63,i+.5*j);
  }
  // The flying wall supplies three live drops per upper leaf. These seventy
  // ceiling sheaves exactly follow its centres and terminate all three ropes.
  const winch=assembly('环幕吊点 · 导绳轮、防脱耳板和接线箱',()=>{
    ribbox([0,0,.115],[.792,.403,.21],carbon,.024);
    ribbox([0,0,.241],[.841,.419,.054],metal,.017);
    for(const s of sides){
      const x=s*.22;
      for(const j of sides){
        box([x,j*.081,.015],[.216,.023,.191],iron);
        cap([x,j*.095,-.005],[0,j,0],.034);
        cap([s*.344,j*.163,.053],[0,0,-1],.02,chrome);
      }
      rod([x,-.076,.016],[x,.076,.016],.084,grey,'frame','cylinder');
      for(const j of sides)hoop([x,.05*j,.016],Y,.085,.007,bronze);
      box([.373*s,0,.027],[.029,.32,.106],metal);
      for(let j=0;j<3;j++)cap([s*.395,-.111+j*.111,.037],[s,0,0],.017,chrome);
    }
    ribbox([0,.24,.137],[.537,.096,.158],iron);
    for(let j=0;j<8;j++)box([-.132+j*.035,.292,.132],[.018,.011,.09],black);
    for(const s of sides)cap([s*.228,.292,.138],Y,.019,grey);
    rod([0,0,-.052],[0,0,.026],.073,metal,'frame','cylinder');
    hoop([0,0,-.047],Z,.069,.012,grey);
    loom([[.273,.262,.121],[.371,.291,.138],[.433,.325,.218],[.41,.369,.347],[.303,.339,.389],[.149,.144,.391]],.018);
  });
  for(let f=0;f<4;f++){
    const N=f%2?11:24,L=f%2?31:68,d=f%2?34:15.5,axis=xy(f*pi*.5),back=cross(Z,axis);
    const p=u=>at(add(mul(axis,u),back,-d),33.9);
    for(const s of sides)
      rod(add(up(p(-L*.5),.365),back,.136*s),add(up(p(L*.5),.365),back,.136*s),.064,silver);
    for(let i=0;i<N;i++){
      const anchor=p(((i+.5)/N-.5)*L);
      box(up(anchor,.148),[.754,.378,.27],carbon,'frame',axis,back);
      box(up(anchor,.274),[.838,.404,.048],silver,'frame',axis,back);
      winch(anchor,11.5,axis,back);
    }
  }
  // Four portrait IMAG carriers. Screen planes are supplied by the viewer.
  for(const sx of sides)for(const sy of sides){
    const p=[sx*55.5,sy*32.5,0],n=unit([sx,sy,0]),u=cross(Z,n),v=mul(n,-1);
    const local=(x,y,z)=>at(add(add(p,u,x),v,y),z);
    const part=(x,y,z,d,c,m='frame')=>box(local(x,y,z),d,c,m,u,v);
    part(0,0,.44,[13.5,6.8,.88],iron);
    part(0,0,10.8,[11.44,1.18,20.25],black);
    part(0,2.205,10.97,[11.034,.19,19.65],black);
    for(const s of sides){
      truss(local(5.4*s,1.08,.76),local(5.4*s,1.08,21.16),.76,.76,1.23,.074);
      rod(local(5.4*s,3.1,.78),local(5.4*s,1.15,13),.149,silver,'frame','tube');
      part(s*5.61,-.72,11.14,[.13,.116,19.35],white,'lamp');
      part(s*5.506,2.36,10.97,[.116,.114,19.39],white,'lamp');
      for(let j=0;j<34;j++){
        const h=1.62+.56*j;
        lightDot(local(5.6*s,-.83,h),1.84,.035,.408,h*.14);
        lightDot(local(5.51*s,2.483,h),1.84,.035,.408,h*.14);
      }
      for(let i=0;i<10;i++)part(s*5.73,0,1.38+i*2.084,[.094,1.21,.081],metal);
    }
    for(const z of [1.15,7.78,13.82,20.42]){
      truss(local(-5.18,1.08,z),local(5.18,1.08,z),.78,.8,1.57,.059);
    }
    for(const z of [1.22,20.72])part(0,-.69,z,[10.79,.08,.061],white,'strip');
    for(const s of sides)part(4.94*s,0,21.082,[.176,.17,.249],signal,'steady');
  }
  // Paired suspension pick points and the hoist safety. The cross-bolts and
  // shackles are separate from the cabinet's adjustable splay links.
  const hangDetails=assembly('线阵 · 双吊点与保险钢索',()=>{
    for(const s of sides){
      const x=s*.536;
      beam([x,-.466,-.039],[x,.466,-.039],.179,.174,iron);
      for(const j of sides){
        const y=.147*j;
        ribbox([x,y,.111],[.133,.042,.252],grey);
        rod([x,y-.038,.154],[x,y+.038,.154],.041,chrome,'frame','cylinder');
        cap([x,y+j*.038,.154],[0,j,0],.036);
        loom([[x,y,.154],[x+.064*s,y*.73,.288],[x+.047*s,y*.2,.525],[x,0,.667]],.019,chrome);
        const a=[x,j*.377,.042];
        cap(up(a,.085),Z,.038);
        const offset=s*.851;
        cap([offset,j*.478,.118],Z,.023);
        box([offset,.44*j,-.166],[.062,.084,.262],metal);
        cap([offset+.036*s,.44*j,-.21],[s,0,0],.03);
      }
      rod([x,0,.491],[x,0,.714],.068,grey,'frame','cylinder');
      for(const h of [.52,.603,.679])hoop([x,0,h],Z,.068,.009,chrome);
      for(let j=0;j<9;j++){
        const z=.733+j*.095;
        const u=j%2?X:Y;
        drafting(new T.TorusGeometry(.039,.009,5,15),[x,0,z],u,mul(Z,1.52),cross(u,Z),grey);
      }
      for(let j=0;j<6;j++){
        const a=[(.692-.239*j)*s,.493,.002];
        cap(a,Y,.019,grey);
      }
      const exit=[s*.423,.567,-.19];
      loom([exit,[s*.381,.673,.032],[s*.236,.558,.35],[s*.306,.679,.873],
            [s*.425,.51,1.85],[s*.48,.225,3.63],[s*.52,.044,7.73]],.026,rubber);
      loom([[s*.848,.475,.09],[s*.964,.462,.481],[s*.823,.358,.764],
            [s*.701,.286,1.431],[s*.541,0,2.35]],.013,silver);
    }
    for(let j=-6;j<=6;j++){
      const x=.104*j;
      box([x,-.49,0],[.045,.018,.095],black);
      cap([x,-.501,.04],[0,-1,0],.012);
    }
    ribbox([0,-.508,.008],[.258,.031,.091],iron);
    for(let j=-4;j<=4;j++)box([.023*j,-.524,0],[.015,.002,.057],j%3===0?bronze:grey);
    beam([-.422,-.416,0],[.422,.416,0],.052,.079,metal);
    beam([-.422,.416,0],[.422,-.416,0],.052,.079,metal);
  });
  const speakerDetails=assembly('线阵 · 侧插销、锁片、信号板',()=>{
    for(const s of sides){
      const side=[s,0,0];
      // Folded side handles, powder-coated lift plates and safety pin rings.
      ribbox([s*.911,-.028,-.012],[.014,.423,.204],black);
      for(const sign of sides){
        box([s*.941,sign*.168-.028,0],[.071,.043,.066],metal);
        cap([s*.979,sign*.168-.028,0],side,.017);
        for(const yy of [-.431,.374]){
          box([s*.915,yy,sign*.14],[.028,.114,.119],iron);
          const pin=[s*.934,yy,sign*.137];
          cap(pin,side,.033,chrome);
          hoop([s*.96,yy,sign*.137-.025],side,.029,.005,sign>0?bronze:chrome);
        }
      }
      rod([s*.963,-.199,0],[s*.963,.143,0],.026,grey,'frame','cylinder');
      rod([s*.963,-.148,0],[s*.963,.099,0],.031,rubber,'frame','tube');
      for(let j=0;j<7;j++)box([s*.921,.192,-.068+.019*j],[.011,.059,.008],grey);
      // Patch panel, keyed connectors, strain relief boot and cap tethers.
      const x=.435*s;
      ribbox([x,.541,0],[.169,.022,.26],iron);
      for(const h of [-.059,.059]){
        rod([x,.55,h],[x,.571,h],.048,grey,'frame','cylinder');
        rod([x,.568,h],[x,.597,h],.037,h>0?0x395d8a:rubber,'frame','cylinder');
        rod([x,.594,h],[x,.652,h],.029,rubber,'frame','cylinder');
        for(const sy of sides)cap([x+.061*sy,.554,h*1.73],Y,.009);
      }
      if(s===1)for(let j=0;j<21;j++){
        const pos=.213-.021*j;
        box([pos,.501,0],[.013,.022,.143],metal);
      }
      for(const h of [-.181,.181]){
        box([0,.496,h],[1.694,.022,.028],iron);
        for(const k of [.199,.584,.817])cap([s*k,.509,h],Y,.014);
      }
      // Reinforced grille edge, pole cups and fasteners.
      for(const h of [-.21,.21]){
        box([.422*s,-.502,h],[.861,.024,.016],iron);
        for(const k of [.092,.425,.816])cap([s*k,-.514,h],[0,-1,0],.012,grey);
      }
      box([.844*s,-.498,0],[.016,.026,.414],iron);
      for(const k of [-.113,0,.113])cap([.846*s,-.516,k],[0,-1,0],.013,chrome);
    }
  });
  const jumpers=assembly('线阵 · 箱间跨接线与角度插销',()=>{
    for(const s of sides){
      const x=s*.435;
      loom([[x,.648,-.059],[x,.715,-.064],[x+.069*s,.754,-.147],
            [x+.107*s,.741,-.289],[x+.067*s,.699,-.403],[x,.645,-.438]],.016,black);
      ribbox([.887*s,-.327,-.247],[.044,.078,.214],grey);
      ribbox([.887*s,.405,-.247],[.052,.081,.232],iron);
      cap([.917*s,.405,-.248],[s,0,0],.023,bronze);
      cap([.917*s,-.327,-.248],[s,0,0],.025,chrome);
    }
  });
  // Speaker fronts use an anti-aliased grille pattern at close range.
  materials.grill=new T.ShaderMaterial({
    vertexShader:`
      varying vec2 uv0;
      varying float depth;
      void main(){
        uv0=uv;
        vec4 v=modelViewMatrix*instanceMatrix*vec4(position,1.);
        depth=-v.z;gl_Position=projectionMatrix*v;
      }`,
    fragmentShader:`
      varying vec2 uv0;
      varying float depth;
      void main(){
        vec2 cell=uv0*vec2(107.,23.);
        vec2 q=abs(fract(cell)-.5);
        float m=smoothstep(.246,.383,length(q));
        float cover=1.-smoothstep(.28,.941,fwidth(cell.x));
        float shine=.33+.65*max(0.,.83-abs(uv0.y-.87));
        vec2 axis=vec2((uv0.x-0.5)*3.89,uv0.y-.46);
        axis.x=abs(axis.x)-1.18;
        float dome=length(axis);
        float cone=(1.-smoothstep(.293,.407,dome))*.181;
        float edge=1.-smoothstep(.051,.081,min(uv0.x,1.-uv0.x));
        float ribs=.921+.079*cos(uv0.x*81.);
        vec3 c=vec3(.021,.031,.042)*mix(.53,m,cover)*shine*(1.-cone)*ribs;
        c+=vec3(.016,.019,.024)*edge*.42;
        gl_FragColor=vec4(c+vec3(.0013,.002,.0034),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`});
  for(const sx of sides)for(const sy of sides)for(let j=0;j<2;j++){
    const p=j?[sx*36.75,sy*14.3,0]:[sx*31.8,sy*18.15,0];
    const n=unit(j?[sx,sy*.48,0]:[sx*.36,sy,0]),u=cross(Z,n),v=mul(n,-1);
    hangDetails(at(p,26),13.7,u,v);
    for(const s of sides){
      const a=add(p,u,.536*s);
      rod(at(a,26.06),at(a,34.54),.039,silver,'frame','wire');
      rod(at(a,26.04),at(a,26.39),.091,metal,'frame','tube');
      box(at(add(p,v,.42*s),26),[1.85,.139,.235],metal,'frame',u,v);
      box(at(add(p,u,.825*s),26),[.129,1.02,.236],iron,'frame',u,v);
    }
    let q=at(p,25.6);
    const tilt=k=>rad*1.45*Math.pow(Math.max(0,k-5),1.3);
    for(let k=0;k<16;k++){
      const a=tilt(k),b=(a+tilt(k+1))*.5;
      const t=add(mul(v,cos(a)),Z,sin(a)),h=cross(u,t);
      speakerDetails(q,10.6,u,t,h);
      if(k<15)jumpers(q,11.3,u,t,h);
      const atBox=(x,y,z)=>add(add(add(q,u,x),t,y),h,z);
      box(q,[1.738,.987,.453],carbon,'cabinet',u,t,h);
      panel(atBox(0,-.501,0),u,h,1.661,.389,white,'grill');
      for(const s of sides){
        box(atBox(s*.887,0,0),[.045,1.016,.411],metal,'cabinet',u,t,h);
        box(atBox(s*.908,.324,-.083),[.026,.089,.391],silver,'frame',u,t,h);
        box(atBox(s*.39,-.519,0),[.029,.036,.396],iron,'cabinet',u,t,h);
        box(atBox(s*.435,.506,0),[.194,.064,.28],black,'cabinet',u,t,h);
      }
      box(atBox(0,-.54,-.146),[.162,.017,.055],black,'cabinet',u,t,h);
      box(atBox(0,-.552,-.144),[.054,.011,.025],silver,'cabinet',u,t,h);
      q=add(add(q,v,.494*sin(b)),Z,-.494*cos(b));
    }
  }
  // Five-emitter bars. The ray system reads these exact world-space optical centres.
  for(const [level,a,b,r,z,slope] of [[0,46.42,26.42,7.98,2.82,.38],[1,44.08,24.08,7.93,34.03,-.52],[2,44.08,24.08,7.93,35.92,.65]]){
    for(let i=0;i<280;i++){
      const {p,t,n}=rounded(a,b,r,i/280),d=unit(add(n,Z,slope)),h=cross(d,t);
      const base=add(at(p,z),n,.123);
      box(base,[.83,.214,.206],black,'cabinet',t,mul(d,-1),h);
      const optical=add(base,d,.149);
      activeLane=[4,8,0][level]+face(n[0],-n[1]);
      lampRows[level].push({x:optical[0],y:optical[2],z:-optical[1],nx:n[0],nz:-n[1],lane:activeLane});
      const whiteHead=i%6===0;
      for(let j=-2;j<=2;j++){
        const c=add(optical,t,.159*j);
        rod(add(c,d,-.061),c,.075,metal,'cabinet','strut');
        if(!j&&i%4===0)continue;
        disc(add(c,d,.002),d,.063,white,whiteHead?'lamp2':'lamp');
      }
      lightDot(add(optical,d,.011),1.32,whiteHead?1.45:.053,.623,i*.311+level);
    }
  }
  activeLane=-1;
  // The local DMX address is an instance number, printed with seven-segment LEDs.
  // Lens and status glass remain sharp at inspection distance without image assets.
  function opticMat(shader,glass=false){
    return new T.ShaderMaterial({
      defines:glass?{DRIVEN_OPTIC:1}:{},
      uniforms,vertexShader:`
        varying vec2 st;
        varying float head;
        #ifdef DRIVEN_OPTIC
          attribute float venueLane;
          uniform vec4 venueDesk[12];
          varying vec4 lensPlan;
          varying vec3 lensAngle;
          varying float lensRange;
        #endif
        void main(){
          st=uv;head=float(gl_InstanceID+1);
          #ifdef DRIVEN_OPTIC
            lensPlan=venueDesk[int(venueLane+.5)];
            mat4 frame=modelMatrix*instanceMatrix;
            vec3 delta=cameraPosition-frame[3].xyz;
            lensRange=length(delta);
            vec3 look=delta/max(lensRange,.0001);
            lensAngle=vec3(dot(normalize(frame[0].xyz),look),
                           dot(normalize(frame[1].xyz),look),dot(normalize(frame[2].xyz),look));
          #endif
          gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);
        }`,
      fragmentShader:`
        uniform vec3 uA,uB;
        uniform float power,bright;
        varying vec2 st;
        varying float head;
        `+shader+`
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`
    });
  }
  materials.glass=opticMat(`
    varying vec4 lensPlan;
    varying vec3 lensAngle;
    varying float lensRange;
    void main(){
      vec2 q=(st-.5)*2.;
      float r=length(q);
      if(r>1.)discard;
      float groove=cos(r*92.);
      float spill=1.-smoothstep(.78,1.,r);
      vec3 front=mix(uA,uB,.74)*.71+vec3(.386,.44,.51);
      vec3 glass=vec3(.015,.037,.069)*(.76+.29*groove+q.y*.35);
      if(lensPlan.x>=0.)front=lensPlan.rgb;
      float closeUp=1.-smoothstep(2.4,10.,lensRange);
      vec2 ring=q+lensAngle.xy*.11;
      float inner=length(ring);
      float iris=cos(atan(ring.y,ring.x)*14.+inner*6.);
      float baffle=1.-smoothstep(.42,.89,inner);
      float caustic=pow(max(0.,iris),12.)*smoothstep(.42,.98,r);
      float cap=exp(-abs(inner-.71)*46.)+.44*exp(-abs(inner-.837)*57.);
      vec2 glint=q+vec2(.34,-.27)-.44*lensAngle.xy;
      glass+=vec3(.42,.55,.64)*pow(max(0.,1.-length(glint)),9.);
      glass+=vec3(.045,.087,.093)*caustic+vec3(.06,.146,.173)*cap;
      glass+=vec3(.067,.132,.16)*pow(1.-abs(clamp(lensAngle.z,-1.,1.)),4.)*smoothstep(.55,.94,r);
      glass+=vec3(.29,.46,.55)*exp(-abs(glint.y+.13*glint.x)*79.-abs(glint.x)*2.)*(.24+.76*spill);
      float bevel=1.-smoothstep(.94,.98,r);
      float enamel=(.15+.85*max(0.,lensAngle.z))*(.04+.24*caustic+.37*cap+1.41*baffle);
      float lamp=mix(.51+spill,enamel*bevel,closeUp);
      gl_FragColor=vec4(glass+front*bright*lensPlan.w*(.41+2.95*power)*(.82+.18*groove)*lamp,1.);
  `,true);
  materials.control=opticMat(`
    float numeral(int n, vec2 x){
      int mask=n==0?63:n==1?6:n==2?91:n==3?79:n==4?102:n==5?109:n==6?125:n==7?7:n==8?127:111;
      int hb=x.y>.25?0:x.y<-.25?3:6;
      int vb=x.x>0.?(x.y>0.?1:2):(x.y>0.?5:4);
      bool h=(mask&(1<<hb))!=0 && abs(x.x)<.154 && abs(fract(x.y*2.+.5)-.5)<.101;
      bool v=(mask&(1<<vb))!=0 && abs(abs(x.x)-.204)<.054 && abs(abs(x.y)-.25)<.2;
      return h||v?1.:0.;
    }
    void main(){
      vec2 p=(st-.5)*vec2(5.68,1.);
      float f=1.-smoothstep(.038,.276,fwidth(p.x));
      vec3 c=vec3(.013,.024,.042);
      if(abs(p.x)>1.051){
        c*=.19+.68*smoothstep(.169,.32,abs(fract(p.x*5.88)-.5));
      }else if(p.x<.34){
        c=vec3(.006,.015,.027);
        vec2 x=vec2((p.x+.365)*1.715,p.y*1.835);
        int col=int(floor(x.x/.67+.5)),num=int(floor(head+.5));
        x.x-=float(col)*.67;
        float seg=numeral((num/(col==-1?100:col==0?10:1))%10,x);
        if(abs(x.y)<.56&&abs(col)<2)c+=vec3(.52,.87,1.12)*seg*f;
      }else{
        float r=length(fract(vec2(p.x-.36,p.y)*vec2(3.,2.))-.5);
        c=mix(vec3(.003),c,smoothstep(.21,.27,r));
      }
      gl_FragColor=vec4(c,1.);
  `);
  materials.contact=opticMat(`
    void main(){
      vec2 q=max(abs(st-.5)-vec2(.198,.165),0.);
      float opacity=.67*(1.-smoothstep(.024,.243,length(q)));
      gl_FragColor=vec4(0.,0.,0.,opacity);
  `);
  materials.contact.transparent=true;materials.contact.depthWrite=false;
  function turning(profile,n=20){
    const g=new T.LatheGeometry(profile.map(x=>new T.Vector2(x[0],x[1])),n);
    g.rotateX(pi/2);return g;
  }
  geos.barrel=turning([[0,-.25],[.174,-.25],[.207,-.212],[.214,-.148],[.214,-.14],
                         [.214,.124],[.204,.161],[.186,.174],[.179,.277],[.168,.281],[.168,.258]],22);
  geos.baffle=turning([[.18,.169],[.206,.181],[.203,.19],[.187,.198],[.188,.237],
                         [.203,.244],[.199,.269],[.173,.279]],22);
  geos.sleeve=turning([[.176,-.261],[.199,-.239],[.217,-.212],[.217,-.153],[.211,-.14]],20);
  const headDetails=assembly('摇头灯 · 转台、吊耳、伺服轴及电气面板',()=>{
    ribbox([0,0,.032],[.611,.454,.024],rubber);
    ribbox([0,0,.178],[.634,.479,.02],metal);
    const face=[0,-1,0];
    ribbox([0,0,.199],[.591,.439,.012],iron);
    // Front fascia, gasket and the four raised selection keys.
    for(const s of sides){
      rod([-.292,-.237,.114+.053*s],[.292,-.237,.114+.053*s],.0036,grey);
      rod([.289*s,-.237,.06],[.289*s,-.237,.168],.0036,grey);
      for(let j=0;j<2;j++){
        const x=.054+.034*j,z=.115+.025*s;
        rod([x,-.242,z],[x,-.247,z],.009,grey,'frame','cylinder');
        rod([x,-.247,z],[x,-.249,z],.007,rubber,'frame','cylinder');
      }
    }
    for(let j=0;j<4;j++){
      const x=-.089+j*.014;
      rod([x,-.236,.157],[x,-.239,.157],.0028,j===0?0x84d37f:metal,'frame','tube');
    }
    for(const s of sides){
      const side=[s,0,0],x=.243*s;
      // Vibration isolators, arm end caps and removable service cover.
      for(const j of sides){
        const y=.173*j;
        rod([x,y,-.024],[x,y,.032],.049,black,'frame','cylinder');
        hoop([x,y,-.008],Z,.046,.004,grey);
        cap([s*.279,j*.207,.2],Z,.0095,chrome);
        cap([s*.299,j*.236,.064],[0,j,0],.0075,grey);
        cap([s*.299,j*.236,.152],[0,j,0],.0075,grey);
      }
      // Paired folding carry handles on the gear housing.
      const handle=(y,z)=>[s*.315,y,z];
      for(const j of sides){
        const y=.142*j;
        box(handle(y,.112),[.021,.034,.068],grey);
        cap([.326*s,y,.133],side,.009);
      }
      loom([[.323*s,-.142,.116],[.353*s,-.127,.117],[.36*s,-.09,.117],
            [.36*s,.091,.117],[.353*s,.127,.117],[.323*s,.142,.116]],.011,rubber);
      rod([.36*s,-.076,.117],[.36*s,.076,.117],.014,metal,'frame','tube');
    }
  });
  const yokeDetails=assembly('摇头灯 · 双臂冷却格栅和旋转轴承',()=>{
    const face=[0,-1,0];
    ribbox([0,0,.251],[.536,.207,.045],iron,.018);
    ribbox([0,0,.277],[.409,.187,.012],rubber);
    for(let j=0;j<11;j++)box([-.145+.029*j,0,.284],[.011,.141,.005],metal);
    for(const s of sides){
      const side=[s,0,0];
      // Each gearbox is a cast aluminium shell with a recessed front
      // keeper plate and a separate guide pin, clear of the rotating drum.
      ribbox([s*.264,0,.382],[.084,.193,.321],iron,.024);
      ribbox([s*.264,-.091,.39],[.062,.023,.211],metal,.01);
      ribbox([s*.264,-.104,.39],[.051,.008,.197],carbon,.004);
      for(const j of sides)cap([s*.264,-.108,.39+.084*j],face,.007,grey);
      for(let j=0;j<7;j++){
        const z=.349+j*.013;
        beam([s*.264-.016,-.109,z],[s*.264+.016,-.109,z+.008],.0034,.005,rubber);
      }
      for(let j=0;j<3;j++)box([s*.263,-.109,.444+.006*j],[.031,.003,.003],j===0?bronze:grey);
      cap([s*.216,-.105,.251],face,.012);
      const ax=[s*.263,0,.561];
      hoop(ax,side,.099,.0056,grey);
      hoop([s*.302,0,.561],side,.098,.0042,rubber);
      for(let j=0;j<16;j++){
        const a=j*tau/16,offset=[0,.101*cos(a),.101*sin(a)];
        rod(add(ax,offset),add(add(ax,offset),side,.034),.004,j%3?iron:grey);
      }
      // Louvered cooling vents follow the lower arm rather than floating on it.
      ribbox([s*.309,-.003,.366],[.014,.154,.207],iron);
      for(let j=0;j<8;j++){
        const z=.306+.017*j;
        box([s*.317,-.002,z],[.005,.118,.01],black);
        box([s*.319,-.002,z+.005],[.005,.118,.0037],grey);
      }
      for(const j of sides)for(const k of sides)
        cap([s*.318,.062*j,.366+.087*k],side,.0055,chrome);
      const hub=[s*.326,0,.561];
      hoop(hub,side,.058,.0048,chrome);
      rod(hub,add(hub,side,.009),.047,iron,'frame','cylinder');
      cap(add(hub,side,.01),side,.018,grey);
      for(let j=0;j<6;j++){
        const a=j*tau/6;
        cap([s*.329,.059*cos(a),.561+.059*sin(a)],side,.0078,chrome);
      }
    }
  });
  const rearDetails=assembly('摇头灯 · 电气面板、保险与信号接口',()=>{
    const back=Y;
    for(const s of sides){
      const socket=[s*.113,.254,.102];
      hoop(socket,back,.031,.004,chrome);
      rod(socket,add(socket,back,.006),.025,rubber,'frame','cylinder');
      for(let j=0;j<3;j++){
        const a=j*tau/3;
        cap([s*.113+.012*cos(a),.262,.102+.012*sin(a)],Y,.004,bronze);
      }
      for(let j=0;j<7;j++){
        box([s*.197+.013*j,.236,.112],[.006,.011,.073],black);
      }
    }
    for(let j=0;j<3;j++)hoop([0,0,.205+.012*j],Z,.202,.0036,j===1?grey:iron);
    ribbox([0,.237,.111],[.104,.013,.067],rubber);
    box([0,.247,.111],[.076,.008,.039],black);
    for(let j=-1;j<2;j++)box([j*.019,.252,.111],[.008,.009,.019],brass);
    for(let j=0;j<6;j++){
      const y=.263+j*.006;
      hoop([.113,y,.105],Y,.012,.0023,j===0?bronze:iron);
    }
    box([-.111,.24,.159],[.091,.006,.011],0x577694);
    box([.111,.24,.159],[.098,.006,.011],0xbf8b37);
    for(let j=0;j<4;j++){
      const x=.054+(j%2)*.034,z=.09+Math.floor(j/2)*.05;
      rod([x,-.236,z],[x,-.241,z],.01,iron,'frame','cylinder');
    }
  });
  const drumDetails=assembly('摇头灯 · 多层遮光圈、散热盘及镜组',()=>{
    // Lens retaining ring, three spring clips and the zoom collar.
    hoop([0,0,.281],Z,.168,.0035,rubber);
    for(let j=0;j<24;j++){
      const v=xy(j*tau/24),u=cross(Z,v),n=mul(v,-1);
      box(at(mul(v,.192),.216),[.014,.009,.036],rubber,'frame',u,n);
      if(j%8===0){
        box(at(mul(v,.173),.282),[.031,.016,.005],grey,'frame',u,n);
        cap(at(mul(v,.175),.285),Z,.0055);
      }else if(j%4===0)cap(at(mul(v,.182),.277),Z,.0055,grey);
    }
    for(const [z,r,target,c] of [[.276,.175,.004,chrome],[.267,.197,.0037,grey],[.239,.199,.004,metal],
                                    [.218,.188,.003,grey],[.181,.204,.003,chrome],[-.123,.215,.003,metal]]){
      hoop([0,0,z],Z,r,target,c);
    }
    const back=[0,0,-1];
    rod([0,0,-.245],[0,0,-.26],.162,rubber,'frame','cylinder');
    for(let j=1;j<8;j++)hoop([0,0,-.263],back,.019*j,.0037,j===7?grey:metal);
    for(let j=0;j<8;j++){
      const u=xy(j*tau/8);
      rod([0,0,-.268],at(mul(u,.134),-.268),.004,metal,'frame','tube');
      cap(at(mul(u,.156),-.266),back,.008,chrome);
    }
    rod([0,0,-.255],[0,0,-.273],.037,grey,'frame','cylinder');
    for(let j=0;j<18;j++){
      const v=xy(j*tau/18),n=mul(v,-1),u=cross(Z,v);
      const a=at(mul(v,.215),-.056);
      box(a,[.018,.009,.079],rubber,'frame',u,n);
      box(add(a,u,-.011),[.004,.011,.083],metal,'frame',u,n);
      if(j%3===0){
        cap(at(mul(v,.214),.105),v,.006,grey);
        cap(at(mul(v,.201),.22),v,.005,grey);
      }
    }
  });
  // Lower and inverted heads: foot, display, twin yoke arms, finned barrel, glass.
  for(let k=0;k<2;k++)for(let i=0;i<88;i++){
    const {p,t,n}=rounded(k?42.9:44.88,k?22.9:24.86,7,i/88);
    if(!k&&Math.abs(p[1])<2.86){
      p[0]=43.82*Math.sign(p[0]);p[1]=3.181*Math.sign(p[1]||1);
    }
    const upAxis=k?[0,0,-1]:Z,w=k?mul(t,-1):t,v=mul(n,-1);
    const base=at(p,k?33.988:2.926),pivot=add(base,upAxis,.561);
    const d=unit(add(n,upAxis,.68)),f=cross(d,w);
    activeLane=(k?8:4)+face(n[0],-n[1]);
    const panDrive=motion(pivot,null,k),tiltDrive=motion(pivot,t,k);
    headDetails(base,5.9,w,v,upAxis);
    rearDetails(base,5.9,w,v,upAxis);
    drive=panDrive;
    yokeDetails(base,5.9,w,v,upAxis);
    drive=tiltDrive;
    if(!k)drumDetails(pivot,6.3,w,f,d);
    drive=null;
    const local=(a,b,c)=>add(add(add(base,w,a),v,b),upAxis,c);
    box(local(0,0,.109),[.624,.468,.139],iron,'cabinet',w,v,upAxis);
    box(local(0,0,.185),[.603,.448,.023],metal,'cabinet',w,v,upAxis);
    panel(local(0,-.235,.115),w,upAxis,.576,.101,white,'control');
    rod(local(0,0,.192),local(0,0,.249),.202,carbon,'cabinet','cylinder');
    drive=panDrive;
    box(local(0,0,.238),[.559,.16,.059],iron,'cabinet',w,v,upAxis);
    for(const s of sides){
      box(local(s*.264,0,.39),[.081,.174,.349],iron,'cabinet',w,v,upAxis);
      rod(add(pivot,w,.223*s),add(pivot,w,.306*s),.099,iron,'cabinet','tube');
      rod(add(pivot,w,.3*s),add(pivot,w,.325*s),.072,metal,'cabinet','cylinder');
      drive=null;
      if(k)rod(add(base,t,s*.207),add(add(base,t,s*.207),n,1.26),.038,metal);
      else{
        for(const sy of sides)box(local(s*.243,sy*.174,.012),[.069,.066,.058],carbon,'cabinet',w,v,upAxis);
        drive=panDrive;
        for(let j=0;j<4;j++)box(local(s*.306,0,.3+j*.026),[.006,.13,.015],carbon,'cabinet',w,v,upAxis);
        drive=null;
        rod(local(s*.113,.233,.102),local(s*.113,.257,.102),.036,metal,'cabinet','tube');
      }
      drive=panDrive;
    }
    drive=null;
    if(!k){
      panel(local(0,.032,-.022),w,v,1.43,1.19,white,'contact');
      box(local(-.223,.424,-.022),[.143,.127,.023],metal,'cabinet',w,v,upAxis);
      rod(local(-.223,.424,-.012),local(-.223,.424,.012),.021,grey,'cabinet','tube');
      let q=local(.113,.253,.105);
      for(const end of [[.113,.315,.105],[.093,.413,.056],[.012,.49,.001],[-.098,.516,-.012],[-.169,.45,-.012],[-.214,.42,.016],[-.223,.424,-.004]]){
        const to=local(...end);rod(q,to,.009,carbon,'cabinet','strut');q=to;
      }
      drive=tiltDrive;
      inst('barrel','cabinet',pivot,w,f,d,iron);
      inst('baffle','cabinet',pivot,w,f,d,metal);
      inst('sleeve','cabinet',pivot,w,f,d,carbon);
      for(let j=0;j<20;j++){
        const phi=j*tau/20;
        const pos=add(add(pivot,w,.217*cos(phi)),f,.217*sin(phi));
        rod(add(pos,d,-.191),add(pos,d,-.157),.009,metal,'cabinet','strut');
      }
    }else{
      drive=tiltDrive;
      rod(add(pivot,d,-.252),add(pivot,d,.17),.217,carbon,'cabinet','cylinder');
      rod(add(pivot,d,.17),add(pivot,d,.265),.195,iron,'cabinet','tube');
      for(const z of [-.16,.24])rod(add(pivot,d,z-.009),add(pivot,d,z+.009),z>0?.202:.224,metal,'cabinet','tube');
    }
    const front=add(pivot,d,.273);
    panel(front,w,f,.337,.337,white,'glass');
    lightDot(add(front,d,.008),1.49,1.54,.921,i*.4);
    if(i%4===0)lampRows.spots.push({x:pivot[0],y:pivot[2],z:-pivot[1],nx:n[0],nz:-n[1],
      inverted:k,lane:activeLane,kind:'spot'});
    drive=null;activeLane=-1;
  }


  // Raked seating. The exact bay lengths and evacuation gaps determine the
  // stick positions. Fold-down seats use repeated backs, never human figures.
  const bowl=(a,d,h)=>[(96+d)*cos(a),(64+d)*sin(a),h];
  const radial=(a,d=0)=>unit([cos(a)/(96+d),sin(a)/(64+d),0]);
  function bowlSkirt(d,h,d1,h1,c,n=200,m='shell'){
    for(let i=0;i<n;i++){
      const a=i*tau/n,b=(i+1)*tau/n;
      quad(m,bowl(a,d,h),bowl(b,d,h),bowl(b,d1,h1),bowl(a,d1,h1),c);
    }
  }
  function seatRing(d,h,r,c,m='frame',n=180){
    let p=bowl(0,d,h);
    for(let i=1;i<=n;i++){
      const q=bowl(i*tau/n,d,h);
      rod(p,q,r,c,m);p=q;
    }
  }
  materials.seatside=new T.ShaderMaterial({
    side:T.DoubleSide,
    vertexShader:`
      varying vec2 seat;
      void main(){seat=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
    `,
    fragmentShader:`
      varying vec2 seat;
      void main(){
        vec2 uv=vec2(abs(fract(seat.x)-.5),seat.y);
        float d=length(max(vec2(uv.x-.31,uv.y-.852),0.));
        if(d>.136)discard;
        float trim=1.-smoothstep(.017,.058,abs(d-.105));
        float f=1.-smoothstep(.043,.54,fwidth(seat.x));
        float variation=.76+.25*fract(sin(floor(seat.x)*137.17)*721.);
        vec3 c=vec3(.0038,.006,.0104)*(.48+.88*uv.y)*variation+f*trim*vec3(.002,.0028,.005);
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`});
  function seatBack(a,b,normal,count){
    const c=add(a,normal,.141),d=add(b,normal,.141);
    surface('seatside',[up(c,.298),up(d,.298),up(d,.882),up(c,.882)],white,
      [[0,0],[count,0],[count,1],[0,1]]);
    quad('shell',up(c,.367),up(d,.367),up(add(d,normal,-.47),.367),up(add(c,normal,-.47),.367),0x152239);
  }
  // Matte ground pad, concrete plinth and walkway highlight.
  slab(circle(179,140),-.55,-.076,0x141e2d,'shell',0x1e293c);
  bowlSkirt(-.08,-.1,-.08,2.26,stone);
  for(const h of [.32,1.02,1.09])seatRing(-.7,h,.048,metal);
  for(let i=0;i<332;i++){
    const p=bowl(i*tau/332,-.7,0);
    rod(p,up(p,1.11),.043,metal,'frame','wire');
  }
  const sector=tau/40;
  for(const [level,d,h,rows,step,spacing] of [[0,0,2.25,19,.419,.86],[1,18.5,13.38,18,.48,.858],[2,36.55,25.07,16,.526,.86]]){
    for(let row=0;row<rows;row++){
      const offset=d+row*spacing,z=h+row*step;
      bowlSkirt(offset,z-step,offset,z,0x162132,160);
      bowlSkirt(offset,z,offset+spacing,z,row%2===0?0x1b2431:0x202a37,160);
      for(let i=0;i<40;i++){
        const a=(i+.5)*sector;
        const length=sector*Math.hypot((96+offset)*sin(a),(64+offset)*cos(a));
        const count=Math.floor((length-1.75)/.573);
        const pos=j=>a+(j-(count-1)*.5)*sector*.567/length;
        let start=0;
        for(let j=0;j<=count;j++){
          if(j===count || (row>=3&&row<=6&&Math.abs(j-(count-1)*.5)<3.7)){
            if(j>start){
              seatBack(bowl(pos(start-.5),offset+.588,z),bowl(pos(j-.5),offset+.588,z),radial(a,offset),j-start);
            }
            start=j+1;continue;
          }
          stick(bowl(pos(j),offset+.47,z),true);
        }
        if(row%4===0){
          const n=radial(i*sector,offset),t=cross(Z,n);
          box(bowl(i*sector,offset+.122,z+.034),[1.245,.082,.038],cream,'steady',t,mul(n,-1));
        }
      }
    }
    const outer=d+rows*spacing,top=h+step*(rows-1);
    bowlSkirt(outer,top,outer+2.17,top,0x293342);
    bowlSkirt(outer+2.13,top,outer+2.13,top+3.08,0x111823);
    bowlSkirt(outer+.15,top+2.8,outer+2.25,top+2.8,metal);
    seatRing(d-.16,h-.12,.074,0x46586b,'steady');
    seatRing(d-.16,h+.79,.059,metal);
    seatRing(outer+.19,top+2.72,.082,0x827059,'steady');
    seatRing(outer+.19,top+2.89,.106,metal);
    for(let i=0;i<40;i++){
      const a=(i+.5)*sector,n=radial(a,d),t=cross(Z,n),p=bowl(a,d+2.7,h+3*step);
      const portal=(x,y,z)=>up(add(add(p,t,x),n,y),z);
      box(portal(0,.91,1.18),[4.19,2.34,2.38],stone,'house',t,mul(n,-1));
      box(portal(0,-.28,1.03),[3.49,.066,2.08],black,'house',t,mul(n,-1));
      box(portal(0,-.332,2.18),[.66,.119,.19],0x5df4b8,'steady',t,mul(n,-1));
      for(const s of sides){
        box(portal(s*1.59,-.353,1.),[.069,.089,1.93],cream,'steady',t,mul(n,-1));
      }
      for(let j=0;j<6;j++){
        const ar=(i+j/6)*sector;
        box(bowl(ar,outer+.33,top+1.36),[.25,.59,2.72],stone,'house',t,mul(n,-1));
        const e=bowl(ar,d-.15,h-.1);
        rod(e,up(e,.96),.045,silver,'frame','wire');
        if(j%2===0)box(bowl(ar,outer+2,top+1.65),[2.21,.19,.139],cold,'steady',t,mul(n,-1));
      }
    }
  }
  // The membrane roof has 80 triangulated cantilevers and a scalloped inner edge.
  function roof(a,k){return bowl(a,53-22*k,38.3+3.2*k+2.4*sin(pi*k)+2.2*cos(2*a)+.32*cos(80*a));}
  for(let i=0;i<320;i++){
    const a=i*tau/320,b=(i+1)*tau/320;
    for(let j=0;j<5;j++)quad('canopy',roof(a,j/5),roof(b,j/5),roof(b,(j+1)/5),roof(a,(j+1)/5),i%4<3?0x364258:stone);
    if(i%4===0){
      const p=roof(a,0),q=roof(a,1),n=radial(a),t=cross(Z,n);
      rod(bowl(a,53,0),p,.397,stone,'frame','tube');
      rod(p,q,.245,metal);rod(up(p,-3.55),q,.19,silver);
      for(let k=0;k<5;k++){
        rod(roof(a,k/5),roof(a,(k+1)/5),.175,silver);
        rod(roof(a,k/5),lerp(p,q,k/5),.12,metal);
        rod(roof(a,k/5),lerp(p,q,(k+1)/5),.084,metal,'frame','wire');
      }
      box(up(q,-.34),[1.19,.61,.19],cold,'steady',t,mul(n,-1));
      lightDot(up(q,-.55),3.74,1.62,.273,i);
    }
    rod(roof(a,1),roof(b,1),.185,silver);
    rod(up(roof(a,1),-.181),up(roof(b,1),-.181),.061,cold,'steady');
  }
  bowlSkirt(53.2,-.4,53.2,35.83,navy);
  for(const h of [2,12,24,34.9])seatRing(53.4,h,.165,metal);
  // Floor sections with clear security lanes and separate mixer booths.
  function rail(p,q){
    for(const h of [.22,1.08])rod(up(p,h),up(q,h),.041,metal);
    const count=Math.max(1,Math.round(norm(sub(q,p))/2.1));
    for(let i=0;i<=count;i++){
      const c=lerp(p,q,i/count);
      rod(c,up(c,1.109),.04,metal,'frame','wire');
    }
  }
  function pen(x1,y1,x2,y2){
    rail([x1,y1,0],[x2,y1,0]);rail([x1,y2,0],[x2,y2,0]);
    rail([x1,y1,0],[x1,y2,0]);rail([x2,y1,0],[x2,y2,0]);
    box([(x1+x2)/2,(y1+y2)/2,-.031],[Math.abs(x2-x1),Math.abs(y2-y1),.095],0x101b2b,'house');
  }
  for(const sy of sides)for(const sx of sides){
    for(let block=0;block<2;block++){
      const x0=2.5+block*23.5,x1=x0+21.8,y0=31.35,y1=52.25-block*2.2;
      pen(x0*sx,y0*sy,x1*sx,y1*sy);
      for(let row=0;row<Math.floor((y1-y0-1)/.89);row++){
        if(row===12)continue;
        const y=(y0+.66+row*.89)*sy;
        let n=0;
        for(let j=0;j<36;j++){
          const x=(x0+.72+j*.58)*sx;
          if((x/92)**2+(y/62.4)**2>.98)continue;
          stick([x,y,0]);n++;
        }
        seatBack([(x0+.43)*sx,y+.123*sy,0],[(x0+.43+n*.58)*sx,y+.123*sy,0],[0,sy,0],n);
      }
    }
    pen(54*sx,2.1*sy,82.9*sx,24.7*sy);
    for(let row=0;row<30;row++){
      if(row===12||row===13)continue;
      const x=sx*(55+row*.907);let start=0;
      for(let j=0;j<37;j++){
        const y=sy*(2.68+j*.59);
        if(Math.abs(x)>78&&Math.abs(y)<9.9){start++;continue;}
        stick([x,y,0]);
      }
      seatBack([x+.07*sx,sy*(2.385+start*.59),0],[x+.07*sx,sy*(2.385+37*.59),0],[sx,0,0],37-start);
    }
  }
  for(const sy of sides)for(const x of [-12,12]){
    const y=sy*56.6;
    box([x,y,.64],[8.6,5.26,1.28],carbon,'house');
    box([x,y,2.24],[7.3,1.68,.23],metal,'house');
    for(let i=-3;i<=3;i++){
      box([x+i,y+.14*sy,2.69],[.85,.13,.55],cold,'steady');
      box([x+i,y+.22*sy,2.69],[.86,.12,.59],navy,'house');
    }
    for(const a of sides)for(const b of sides){
      const p=[x+3.87*a,y+2.32*b,1.27];
      rod(p,up(p,3.36),.088,silver);
    }
    box([x,y,4.62],[8.48,5.08,.19],iron,'house');
  }
  // Irregular double skyline. Windows are small indexed quads instead of meshes.
  for(let i=0;i<104;i++){
    const a=i*tau/104,d=rand(217,324),h=rand(36,96)*(i%11===0?1.24:1);
    const p=mul(xy(a),d),n=mul(xy(a),-1),t=cross(Z,n),w=rand(11,23);
    const win=(x,y,z)=>at(add(add(p,t,x),n,y),z);
    box(at(p,h/2),[w,15,h],0x071121,'house',t,mul(n,-1));
    box(at(p,h+1.2),[w*.63,11,2.8],carbon,'house',t,mul(n,-1));
    if(i%3===0){
      box(at(p,h+2.72),[.57,.57,.63],signal,'steady');
      box(win(0,7.57,h-.38),[w,.17,.268],cold,'steady',t,mul(n,-1));
    }
    for(let j=8;j<Math.floor(h/3.35);j++)for(let k=0;k<6;k++)if(random()<.327){
      const q=win((k-2.5)*w/6,7.58,j*3.35),l=mul(t,w/18.1);
      quad('citylit',sub(q,l),add(q,l),up(add(q,l),1.094),up(sub(q,l),1.094),[0x385c82,0xa2a5ac,0xbb9d7b,0x597ea8][Math.floor(random()*4)]);
    }
  }
  // Bake. No per-frame allocations or transformations of individual seats and fixtures.
  // Distant rigs share a single silhouette. Close-up views enable the machined profiles.
  const opticLOD=new T.LOD(),nearHeads=new T.Group();
  opticLOD.name='台口灯具 · 镜筒细节';root.add(opticLOD);
  opticLOD.addLevel(nearHeads,0);
  for(const [id,b]of Object.entries(instances)){
    const geo=b.lanes.length?geometry(b.g).clone():geometry(b.g);
    if(b.lanes.length)geo.setAttribute('venueLane',new T.InstancedBufferAttribute(new Float32Array(b.lanes),1));
    const mesh=b.mesh=new T.InstancedMesh(geo,materials[b.m],b.cs.length/3);
    mesh.instanceMatrix.array.set(b.mt);mesh.instanceMatrix.needsUpdate=true;
    mesh.instanceColor=new T.InstancedBufferAttribute(new Float32Array(b.cs),3);
    mesh.name='场馆实例 · '+id;mesh.frustumCulled=false;
    if(['barrel','baffle','sleeve'].includes(b.g)){
      nearHeads.add(mesh);
      if(b.g==='barrel'){
        const simple=turning([[0,-.25],[.218,-.203],[.214,.145],[.19,.27]],10);
        const far=new T.InstancedMesh(simple,materials.cabinet,mesh.count);
        far.instanceMatrix=mesh.instanceMatrix;far.instanceColor=mesh.instanceColor;
        far.frustumCulled=false;far.name='台口灯具 · 远景';
        opticLOD.addLevel(far,59,.025);
      }
    }else root.add(mesh);
    b.mt=b.cs=null;
  }
  for(const [id,b]of Object.entries(surfaces)){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(b.p,3));
    g.setAttribute('color',new T.Float32BufferAttribute(b.color,3));
    if(b.uv.length)g.setAttribute('uv',new T.Float32BufferAttribute(b.uv,2));
    g.setIndex(b.ix);
    const mat=materials[id];
    if(mat.isMeshPhongMaterial)g.computeVertexNormals();
    const ob=new T.Mesh(g,mat);ob.name='场馆面层 · '+id;root.add(ob);
    if(id==='mirror')installMirror(ob);
    b.p=b.ix=b.color=b.uv=null;
  }
  const sticks=makeDots(audience,true),dots=makeDots(halo,false);
  // Rigid channels store immutable rest transforms. Only touch the buffers of
  // banks whose pan / tilt moved, even during a running musical cue.
  const dotArray=dots.geometry.attributes.position;
  for(const m of motions){
    m.blocks=m.blocks.map(([b,i])=>[b.mesh.instanceMatrix,i,new T.Matrix4().fromArray(b.mesh.instanceMatrix.array,i)]);
    m.dots=m.dots.map(i=>[i,new T.Vector3().fromArray(dotArray.array,i)]);
  }
  const turn=new T.Matrix4(),tip=new T.Matrix4(),world=new T.Matrix4(),pt=new T.Vector3(),dirty=new Set();
  function steer(){
    for(const m of motions){
      const state=field[m.lane];if(!state.changed)continue;
      const resting=state.pan===0&&state.tilt===0;
      turn.makeRotationZ(state.pan*rad);
      if(m.axis){
        const sign=m.inverted?-1:1,elev=Math.atan(.68);
        const end=sign*Math.max(2*rad,Math.min(82*rad,elev+sign*state.tilt*rad));
        turn.multiply(tip.makeRotationAxis(m.axis,sign*elev-end));
      }
      pt.copy(m.pivot).applyMatrix4(turn).negate().add(m.pivot);
      turn.setPosition(pt);
      for(const [buffer,i,rest] of m.blocks){
        (resting?rest:world.multiplyMatrices(turn,rest)).toArray(buffer.array,i);dirty.add(buffer);
      }
      for(const [node,rest] of m.objects){
        if(resting)node.matrix.copy(rest);else node.matrix.multiplyMatrices(turn,rest);
        node.matrixWorldNeedsUpdate=true;
      }
      for(const [i,rest]of m.dots){
        (resting?rest:pt.copy(rest).applyMatrix4(turn)).toArray(dotArray.array,i);dirty.add(dotArray);
      }
    }
    for(const attr of dirty)attr.needsUpdate=true;
    dirty.clear();
  }
  const audienceCount=audience.p.length/3;
  for(const b of [audience,halo])b.p=b.seed=null;
  root.updateMatrixWorld(true);
  for(const o of root.children)o.matrixAutoUpdate=false;
  const u=uniforms;
  function update(s){
    if(s.a)u.uA.value.copy(s.a);if(s.b)u.uB.value.copy(s.b);
    wantMirror=s.reflections!==false;
    if(syncDesk(s.desk)){forceMirror=true;steer();}
    u.air.value=desk.haze;u.crowdLevel.value=s.crowd===false?0:desk.boost;
    const override=colourCode(s.desk?.crowdColor);
    if(override)u.audienceTint.value.set(s.desk.crowdColor);
    else if(s.audienceColor?.isColor)u.audienceTint.value.copy(s.audienceColor);
    u.chooseAudience.value=override||s.audienceColor?.isColor?1:0;
    const key=[s.art,s.prevArt,s.screens,s.screenGain,s.lights,s.crowd,s.desk?.crowdColor,wantMirror].join('|');
    forceMirror=forceMirror||key!==mirrorRequest;
    if(u.now.value===s.time)forceMirror=true;
    mirrorRequest=key;
    const lit=s.lights!==false,level=lit?(s.power??.7):0;
    u.now.value=s.time||0;u.motion.value=s.rate??.5;
    u.power.value=level;u.bright.value=lit?1:0;
    u.lift.value=s.lift||0;u.gap.value=s.gap||0;u.yaw.value=s.yaw||0;u.flip.value=s.flip??1;
    u.mapA.value=s.venueMap||null;u.mapB.value=s.venueMap2||u.mapA.value;
    u.mapMix.value=s.venueMix||0;u.mapOn.value=u.mapA.value?1:0;
    u.screenGain.value=s.screens===false?0:(s.screenGain??1);
    sticks.visible=s.crowd!==false&&desk.boost>0;dots.visible=lit;
    const main=u.uA.value,accent=u.uB.value;
    materials.strip.color.copy(main).lerp(accent,.112).multiplyScalar(lit?.214+.931*level:.005);
    materials.strip2.color.copy(accent).lerp(main,.45).multiplyScalar(lit?.32+.884*level:.006);
    materials.lamp.color.copy(main).lerp(accent,.084).multiplyScalar(lit?.74+3.2*level:.002);
    materials.lamp2.color.copy(accent).lerp(main,.127).multiplyScalar(lit?.79+2.93*level:.003);
    materials.strip.userData.drive.value=lit?.214+.931*level:0;
    materials.strip2.userData.drive.value=lit?.32+.884*level:0;
    materials.lamp.userData.drive.value=lit?.74+3.2*level:0;
    materials.lamp2.userData.drive.value=lit?.79+2.93*level:0;
  }
  update({});
  return {update,lampRows,root,audienceCount,reflectionStats};
}

