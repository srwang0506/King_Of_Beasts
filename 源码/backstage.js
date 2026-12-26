// Cabinet coordinates are measured from the spindle, local +Z faces the audience.
// Ten die-cast modules per leaf. Three independent visibility ranges limit overdraw.
function makeCases(scene){
 const sets=[],mat=new T.MeshPhongMaterial({vertexColors:true,specular:0x6e7380,shininess:36})
 const diode=new T.MeshBasicMaterial({vertexColors:true})
 let arrays,rot=new T.Matrix4(),spin=new T.Quaternion(),up=V(0,1,0),unit=V(1,1,1)
 const boxg=new T.BoxGeometry(),cg=new T.CylinderGeometry(1,1,1,9),fine=new T.CylinderGeometry(1,1,1,20)
 const col=new T.Color(),v=V(),p=V(),n=V(),nx=new T.Matrix3()
 const black=0x101419,case0=0x282d36,rubber=0x0f131b,metal=0x606974,satin=0xa1a6ac,bronze=0x967045,blue=0x103e78,wire=0x14151a,yellow=0xffb322
 function part(geo,mt,c){
   const {position,normal}=geo.attributes,A=arrays[0],B=arrays[1],C=arrays[2],D=arrays[3],base=A.length/3
   col.setHex(c);nx.getNormalMatrix(mt)
   for(let j=0;j<position.count;j++){
    p.fromBufferAttribute(position,j).applyMatrix4(mt);n.fromBufferAttribute(normal,j).applyNormalMatrix(nx)
    A.push(p.x,p.y,p.z);B.push(n.x,n.y,n.z);C.push(col.r,col.g,col.b)
   }
   if(geo.index)for(let i of geo.index.array)D.push(i+base)
   else for(let i=0;i<position.count;i++)D.push(i+base)
 }
 function box(x,y,z,a,b,d,c,r=0){
    rot.makeRotationZ(r);rot.scale(v.set(a,b,d));rot.setPosition(x,y,z);part(boxg,rot,c)
 }
 function rod(a,b,r,c,h=false){
   v.subVectors(b,a);let l=v.length();spin.setFromUnitVectors(up,v.normalize())
   rot.makeRotationFromQuaternion(spin);rot.scale(v.set(r,l,r));rot.setPosition(v.addVectors(a,b).multiplyScalar(.5))
   part(h?fine:cg,rot,c)
 }
 function chord(points,d,c){
   let line=new T.CatmullRomCurve3(points.map(x=>V(...x)))
   let t=new T.TubeGeometry(line,15,d,6,false);part(t,rot.identity(),c);t.dispose()
 }
 function bolt(x,y,z,c,r=.017,l=.024){rod(V(x,y,z),V(x,y,z-l),r,c)}
 function build(group,func,m=mat,count=140){
  arrays=[[],[],[],[]];func()
  let g=new T.BufferGeometry()
  for(let [i,k] of ['position','normal','color'].entries())g.setAttribute(k,new T.Float32BufferAttribute(arrays[i],3))
  g.setIndex(arrays[3]);g.computeBoundingSphere()
  let inst=new T.InstancedMesh(g,m,count);inst.name=group;inst.frustumCulled=false
  inst.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(inst);sets.push(inst)
  return inst
 }
 const chassis=build('LED · 滑轨和边框',()=>{
   for(let d of [-1,1]){
    box(d*1.358,0,-.189,.054,7.462,.128,metal)
    box(d*1.38,0,.014,.018,7.465,.25,case0)
    box(d*.774,0,-.242,.073,7.413,.098,case0)
   }
   for(let k=-2.5;k<3;k++)box(0,k*1.476,-.218,2.716,.057,.127,metal)
   rod(V(0,-3.78,-.264),V(0,3.78,-.264),.079,metal)
   for(let y of [-3.58,3.58]){
     box(0,y,-.213,1.064,.182,.213,black)
     rod(V(0,y-.14,-.262),V(0,y+.14,-.262),.163,bronze)
   }
 })
 const detail=build('LED · 压铸后箱和动力总成',()=>{
  for(let side of [-1,1])for(let k=-2;k<=2;k++){
   let x=side*.703,y=k*1.48
   box(x,y,-.18,1.24,1.403,.083,black)
   for(let d of [-1,1]){
      box(x+d*.533,y,-.236,.032,1.39,.079,metal)
      box(x+d*.465,y,-.228,.019,1.337,.05,case0)
      box(x,y+d*.647,-.239,1.083,.044,.055,metal)
      box(x+d*.31,y,-.24,.036,1.25,.065,case0)
      box(x+d*.615,y+.31,-.269,.084,.225,.1,metal)
      box(x+d*.615,y+.29,-.329,.067,.108,.05,bronze)
      box(x+d*.408,y+.12,-.261,.09,.524,.082,case0)
      for(let i=0;i<4;i++)box(x+d*.408,y+.322-i*.134,-.302,.053,.075,.016,black)
   }
   box(x,y,-.28,.57,1.04,.131,case0)
   box(x,y+.014,-.352,.516,.94,.027,metal)
   box(x,y+.014,-.37,.501,.923,.021,rubber)
   for(let i=0;i<8;i++)box(x,y+.41-i*.038,-.392,.41,.014,.036,case0)
   box(x,y-.24,-.399,.434,.126,.042,case0)
   for(let d of [-1,1]){
    bolt(x+d*.126,y-.247,-.415,d>0?blue:bronze,.049,.069)
    bolt(x+d*.126,y-.247,-.481,black,.032,.069)
   }
  }
  for(let y of [3.54,-3.54]){
    box(0,y,-.39,.514,.323,.267,rubber)
    box(0,y,-.515,.454,.266,.083,case0)
    for(let k=0;k<7;k++)box(0,y-.104+k*.033,-.563,.4,.013,.033,metal)
  }
  for(let k=0;k<6;k++)box(.069,3.37-k*1.32,-.276,.096,.045,.108,bronze)
 })
 const micro=build('LED · 防护网、快锁、跳线及散热鳍片',()=>{
  for(let s of [-1,1])for(let k=-2;k<=2;k++){
   let x=s*.702,y=k*1.48
   for(let d of [-1,1]){
     for(let a of [-1,1]){
       bolt(x+d*.525,y+a*.635,-.273,satin,.024)
       bolt(x+d*.22,y+a*.416,-.391,metal,.012)
     }
     box(x+d*.385,y-.36,-.299,.034,.189,.059,metal)
     box(x+d*.385,y-.443,-.327,.064,.043,.023,yellow)
     box(x+d*.385,y-.264,-.327,.074,.053,.025,black)
   }
   let Y=y-.034
   bolt(x,Y,-.385,case0,.148,.024)
   for(let a=0;a<6;a++){
    let b=TAU*a/6
    box(x+.07*sin(b),Y+.07*cos(b),-.417,.063,.122,.012,black,.45-b)
   }
   for(let r of [.052,.113,.145]){
    let g=new T.TorusGeometry(r,.005,4,24);part(g,rot.makeTranslation(x,Y,-.437),metal);g.dispose()
   }
   box(x,Y,-.435,.29,.01,.01,satin)
   box(x,Y,-.435,.01,.29,.01,satin)
   bolt(x,Y,-.432,metal,.027)
   box(x-.1,y-.383,-.396,.128,.037,.015,satin)
   for(let j=0;j<9;j++)box(x-.153+.013*j,y-.383,-.408,j%2?.003:.007,.026,.006,black)
   let p=x+.125*s
   chord([[p,y-.25,-.54],[p+s*.04,y-.43,-.72],[x+s*.24,y-.62,-.676],[x+s*.485,y-.604,-.426],[x+s*.49,y-.32,-.36]],.018,wire)
   p=x-.125*s
   chord([[p,y-.25,-.54],[p-s*.08,y-.48,-.61],[x-s*.39,y-.54,-.517],[s*.172,y-.37,-.36],[s*.16,y+.07,-.32]],.013,black)
  }
  for(let k=0;k<13;k++){
    let y=-3.4+k*.54
    for(let d of [-1,1])bolt(d*1.347,y,-.258,satin,.017,.023)
  }
  for(let a=0;a<12;a++){
    let f=TAU*a/12;bolt(.164*cos(f),3.54+.088*sin(f),-.581,bronze,.011)
  }
 },mat,10)
 const status=build('LED · 信号及电源指示灯',()=>{
   for(let s of [-1,1])for(let k=-2;k<=2;k++){
     let x=s*.702,y=k*1.48
     box(x+.152,y-.389,-.393,.013,.013,.026,0x45ee9e)
     box(x+.192,y-.389,-.393,.013,.013,.026,0xff8225)
   }
 },diode)
 const drops=build('吊点 · 双钢缆与安全索',()=>{
  for(let x of [-.22,.22])rod(V(x,0,0),V(x,1,0),.027,metal)
  rod(V(0,0,0),V(0,1,0),.051,black)
 },mat,70)
 const yoke=build('电动吊机 · 抱闸、钢索滑轮及耳板',()=>{
  box(0,-.44,0,.114,.788,.151,metal)
  box(0,-.27,0,.686,.35,.36,rubber)
  for(let d of [-1,1]){
    box(d*.285,-.32,0,.06,.59,.491,case0)
    rod(V(d*.31,-.216,0),V(d*.37,-.216,0),.16,metal,true)
    rod(V(d*.37,-.216,0),V(d*.398,-.216,0),.081,bronze)
  }
  box(0,-.31,.187,.282,.137,.012,yellow)
  for(let j=-2;j<=2;j++)box(j*.055,-.31,.2,.023,.137,.012,black,.22)
 },mat,70)
 const mx=new T.Matrix4(),aux=new T.Matrix4(),eye=V(),near=[]
 let work=0
 return {
  begin(){for(let obj of sets)obj.count=0;near.length=0;work=0},
  add(o,cell,camera){
    const d2=o.position.distanceToSquared(camera.position)
    mx.makeRotationFromQuaternion(o.quaternion)
    mx.scale(v.set(o.scale.x/2.807,1,1));mx.setPosition(o.position)
    chassis.setMatrixAt(chassis.count++,mx)
    const dir=eye.subVectors(camera.position,o.position).applyQuaternion(spin.copy(o.quaternion).invert())
    if(d2<36*36&&dir.z<1.8){
      detail.setMatrixAt(detail.count++,mx);status.setMatrixAt(status.count++,mx)
      if(d2<11*11)near.push([d2,mx.clone()])
    }
    if(cell.b){
      let top=o.position.y+3.745
      aux.makeRotationY(cell.theta);aux.scale(v.set(1,Math.max(.1,33.9-top),1))
      aux.setPosition(cell.x,top,cell.z);drops.setMatrixAt(drops.count++,aux)
      aux.makeRotationY(cell.theta);aux.setPosition(cell.x,top+.74,cell.z);yoke.setMatrixAt(yoke.count++,aux)
    }
  },
  finish(){
    near.sort((a,b)=>a[0]-b[0]);for(let [,m] of near.slice(0,10))micro.setMatrixAt(micro.count++,m)
    for(let o of sets){o.visible=o.count>0;o.instanceMatrix.needsUpdate=true}
  }
 }
}
