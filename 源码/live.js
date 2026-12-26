// Frame-indexed light measurements, also used by the Blender build.
const readBytes=str=>Uint8Array.from(atob(str),c=>c.charCodeAt(0))
let meter,field,photoMark
async function unpackMeters(){
 let raw=readBytes(PACK.tracks);delete PACK.tracks
 let data=new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())
 if(data.length!==282672*36)throw Error('测光数据不完整')
 meter=data.subarray(0,282672*12);field=data.subarray(282672*12)
}
const frameIndex=t=>Math.max(0,Math.min(282671,Math.floor(t*24+.00001)))
function applyMeter(s){
 let i=frameIndex(s.time),j=12*i
 const weight=(+document.getElementById('follow').value/100)*meter[j+8]/255
 const m=(k)=>new T.Color(meter[j+k]/255,meter[j+k+1]/255,meter[j+k+2]/255).convertSRGBToLinear()
 const level=meter[j+6]/255,g=meter[j+7]/255,ink=m(9)
 let changedHere=!!cur().manualTone||!!held,blend=changedHere?0:weight
 s.liveGain=weight;s.level=level;s.imageColor=ink
 s.a.lerp(m(0),.968*blend);s.b.lerp(m(3),.915*blend)
 s.power=mix(s.power,level,blend)
 s.screenGain*=mix(1,1.35*g,blend)
 s.band=field.subarray(i*24,i*24+24);s.strength=blend
 s.trackTime=s.time-shows[s.song-1].start
 const inFrame=frameIndex(s.time)-shows[s.song-1].start*24
 s.credits=s.song===41&&((inFrame>=Math.round(8.8*24)&&inFrame<18*24)||inFrame>=Math.round(92.6*24))
 if(s.credits){s.power*=.18;s.a.set(0x617088);s.b.set(0xd5e5fa)}
 s.audienceColor=new T.Color(0xba1f28)
 if([6,8,14,32].includes(s.song))s.audienceColor.set(0x14b582)
 else if(s.song>=20||[10,11,15].includes(s.song))s.audienceColor.set(0x97bcd7)
 else if(s.song===3||s.song===7)s.audienceColor.set(0x3b7eb9)
 s.audienceColor.lerp(s.a,.14).multiplyScalar(.13+.48*s.power)
 if(!document.body.classList.contains('minimal')){
    let fg='#'+s.a.getHexString(),bg='#'+s.b.getHexString()
    const swatch=$('swatches'),tag=fg+bg
    if(swatch.dataset.mix!==tag){swatch.dataset.mix=tag;swatch.style.background='linear-gradient(100deg,'+fg+' 0 50%,'+bg+' 50%)'}
 }
 return s
}
function cueTrace(){
 if(!meter)return
 const el=$('trace'),w=el.width=1800,h=el.height=52,ctx=el.getContext('2d')
 let [from,len]=span()
 for(let x=0;x<w;x++){
   let index=12*frameIndex(from+x/w*len)
   let max=meter[index+6],min=max
   const end=Math.min(index+12*Math.ceil(24*len/w),meter.length)
   for(let y=index;y<end;y+=12){max=Math.max(max,meter[y+6]);min=Math.min(min,meter[y+6])}
   ctx.fillStyle='rgb('+[0,1,2].map(k=>Math.round((meter[index+k]*.42+meter[index+k+3]*.58)*.91+21)).join(',')+')'
   let d=3+max/255*44
   ctx.globalAlpha=.46+Math.min(.54,(max-min)/90);ctx.fillRect(x,h-d,1,d)
 }
}
function livePanel(){
 const i=frameIndex(time), k=i*12
 const num=String(i+1).padStart(6,'0')
 if($('frameJump')!==document.activeElement)$('frameJump').value=i+1
 $('frameTag').textContent='F '+num
 if(!meter||(pane!=='console'&&!docked())||tab!=='meterPanel')return
 const t=song(),index=t.id-1,m=PACK.index[index]
 $('sourceFrame').textContent=Math.min(m.frames,Math.round((time-t.start)*m.fps)+1)+' / '+m.frames
 $('srcName').textContent=pad(t.id)+'　'+display(t)
 $('sourceJump').href=m.src+'&t='+Math.max(0,Math.floor(time-t.start))
 $('precise').textContent=clock(time,true)+' · '+pad(i%24)
 $('region').textContent='采样权重 '+Math.round(meter[k+8]*100/255)+'%'
 const data=field.subarray(24*i,24*i+24)
 for(let n=0;n<24;n++){
  let a=$('lane'+n)
  a.style.height=(5+.36*data[n])+'%';a.style.background='rgb('+meter.slice(k+(n<12?0:3),k+(n<12?3:6)).join(',')+')'
 }
 const hex=(o)=>'#'+[0,1,2].map(q=>meter[k+q+o].toString(16).padStart(2,'0')).join('').toUpperCase()
 for(let [j,id] of [[0,'cUp'],[3,'cDown'],[9,'cMid']]){$(id).textContent=hex(j);$(id).style.borderLeftColor=hex(j)}
 $('observed').textContent='现场明暗 '+Math.round(100*meter[k+6]/255)+'%　屏幕 '+Math.round(100*meter[k+7]/255)+'%'
 $('noteHere').hidden=!cur().manualTone&&!held
}
function setupLive(){
 for(let i=0;i<24;i++)$(i<12?'barA':'barB').insertAdjacentHTML('beforeend','<i id="lane'+i+'"></i>')
 on('frameTag',()=>{panel('console');changeTab('meterPanel');livePanel()})
 for(let [id,d] of [['frameMinus',-1],['framePlus',1],['prevF',-1],['nextF',1]])on(id,()=>{setPlay(false);jump((frameIndex(time)+d)/24)})
 $('frameJump').onchange=e=>{const f=Number(e.target.value);if(Number.isFinite(f)){e.target.blur();setPlay(false);jump((Math.round(f)-1)/24)}}
 $('frameJump').onkeydown=e=>{if(e.key==='Enter')e.target.blur()}
 $('follow').oninput=e=>{$('followN').textContent=e.target.value+'%';fresh=true;livePanel()}
 $('mirror').onchange=()=>fresh=true
 on('showEnd',()=>{panel('');setPlay(false);jump(shows[40].start+99);angle('port',true)})
 on('brandButton',()=>{$('showEnd').click()})
}
async function prepareMark(){
 const img=new Image();img.src=PACK.poster;await img.decode()
 const plate=document.createElement('canvas');plate.width=1000;plate.height=820;photoMark=plate
 let gx=plate.getContext('2d');gx.save()
 const clip=new Path2D()
 for(let path of PACK.logo)clip.addPath(new Path2D(path))
 gx.clip(clip,'evenodd')
 gx.drawImage(img,447,1535,500,410,0,0,1000,820)
 gx.restore()
 for(let target of document.querySelectorAll('.titleMark')){
   target.width=500;target.height=375
   let context=target.getContext('2d');context.filter='brightness(1.36)';context.drawImage(plate,15,22,990,742,0,0,500,375)
 }
 const ink=plate.getContext('2d')
 ink.globalCompositeOperation='screen';ink.filter='contrast(1.7) brightness(1.4)';ink.drawImage(img,465,1915,460,27,36,760,920,54)
 const board=new T.CanvasTexture(plate);board.colorSpace=T.SRGBColorSpace;board.anisotropy=4
 const title=new T.Group();scene.add(title)
 let lit=new T.MeshBasicMaterial({map:board,transparent:true,alphaTest:.02,depthWrite:false})
 for(let i=0;i<4;i++){
   let theta=PI*.5*i,r=(i%2?34:15.5)+.21
   const ob=new T.Mesh(new T.PlaneGeometry(14.25,11.685),lit)
   ob.rotation.y=theta;ob.position.set(sin(theta)*r,19.55,cos(theta)*r);title.add(ob)
 }
 const corners=[]
 for(let i=0;i<4;i++)for(let sign of [-1,1]){
    let a=PI*.5*i+PI/4,d=sign>0?.725:-2.406
    let m=lit.clone()
    let ob=new T.Mesh(new T.PlaneGeometry(8.75,7.175),m)
    ob.rotation.y=a+(sign<0?PI:0);ob.position.set(Math.sign(sin(a))*55.5+sin(a)*d,10.97,Math.sign(cos(a))*32.5+cos(a)*d)
    corners.push({ob,i});scene.add(ob)
 }
 return s=>{
   title.visible=s.credits&&s.screens;lit.color.setScalar(s.screenGain*3.25);title.position.y=s.lift
   title.children.forEach((o,i)=>o.visible=![i,i+4].some(n=>s.desk.walls[n].art||!s.desk.walls[n].gain))
   for(let {ob,i} of corners){
     let w=s.desk.walls[i+8]
     ob.visible=s.screens&&!w.art&&w.gain>0&&(s.song===1||s.song===2&&s.trackTime<10)
     ob.material.color.setScalar(s.screenGain*w.gain*3.3)
   }
 }
}
