// Scene memories contain only show parameters. Monitor, blackout and solo stay local.
const dirs=['南','东','北','西'],layers=['顶架','台口','内环'],banks=['#83c6fc','#eac594','#b19bea']
const channels=Array.from({length:12},(_,i)=>layers[i>>2]+' · '+dirs[i%4])
const zones=['上南','上东','上北','上西','下南','下东','下北','下西','东南角','东北角','西北角','西南角','台口']
const group0=()=>({gain:1,pan:0,tilt:0,width:1,color:null,mute:false})
const wall0=()=>({gain:1,art:null})
const desk0=()=>({groups:channels.map(group0),walls:zones.map(wall0),haze:1,crowdColor:null,crowdGain:1,foxAngle:0,fxRate:1,legs:true,drums:true,piano:0,bloom:1})
const defaultDesk=desk0(),cacheName='EVOLUTION-6-LOUYANG-R2'
let selected=new Set([0]),solo=new Set(),multi=false,wallIndex=0,master=1,dark=false,held=null,liveIndex=-1,storing=false,slot=-1,clipboard=null
let slots=Array(8).fill(null),historyBefore=[],historyAfter=[],savedVersion='',saveTimer,readyDesk=false,sliders={}
const docked=()=>document.body.classList.contains('studio')&&innerWidth>950&&!document.body.classList.contains('minimal')
function toggleStudio(){
 document.body.classList.toggle('studio')
 $('cinema').querySelector('span').textContent=document.body.classList.contains('studio')?'全景':'中控台'
 panel('');resize()
}
const ctl=()=>cur().desk||defaultDesk
const targetDesk=()=>cur().desk??=desk0()
const focusIndex=()=>[...selected][0]
const groupSel=()=>ctl().groups[focusIndex()]
const numList=['power','rate','density','lift','gap','yaw','flip','lion','fade']
const settings=['art','a','b','pattern','fx',...numList]
const dialSpec={haze:[0,2],crowdGain:[0,2],foxAngle:[-180,180],fxRate:[.1,3],piano:[0,2],bloom:[0,2]}
const groupSpec={gain:[0,2],pan:[-60,60],tilt:[-60,60],width:[.2,2.5]}
const isColor=c=>typeof c==='string'&&/^#[0-9a-f]{6}$/i.test(c)
function check(b){if(!b)throw new Error('数据与当前舞台不匹配')}
function inRange(q,limits){let v={};for(let [k,[lo,hi]] of Object.entries(limits)){check(Number.isFinite(q[k])&&q[k]>=lo&&q[k]<=hi);v[k]=q[k]}return v}
function cleanPatch(q){
 check(q&&isColor(q.a)&&isColor(q.b)&&Object.hasOwn(PACK.pics,q.art)&&Object.hasOwn(names,q.pattern)&&Object.hasOwn(fxNames,q.fx))
 check(typeof q.art==='string'&&typeof q.pattern==='string'&&typeof q.fx==='string')
 const v=inRange(q,{power:[0,1],rate:[0,1],density:[0,1],lift:[-4,2],gap:[0,3],yaw:[0,84],flip:[0,1],lion:[0,1],fade:[0,15]})
 for(let k of ['a','b','art','pattern','fx'])v[k]=q[k]
 if(q.manualTone)v.manualTone=true
 if(q.desk){
  const d=q.desk
  check(d.groups.length===12&&d.walls.length===13&&[0,1,2].includes(d.piano)&&(!d.crowdColor||isColor(d.crowdColor)))
  v.desk={...inRange(d,dialSpec),crowdColor:d.crowdColor||null,drums:!!d.drums,legs:!!d.legs,
   groups:d.groups.map(g=>{check(!g.color||isColor(g.color));return {...inRange(g,groupSpec),color:g.color||null,mute:!!g.mute}}),
   walls:d.walls.map(w=>{check(!w.art||typeof w.art==='string'&&Object.hasOwn(PACK.pics,w.art));return {...inRange(w,{gain:[0,2]}),art:w.art||null}})}
 }
 return v
}
const patch=q=>structuredClone(Object.fromEntries([...settings,'desk','manualTone'].filter(k=>k in q).map(k=>[k,q[k]])))
function applyPatch(c,p){delete c.manualTone;delete c.desk;Object.assign(c,patch(p))}
function takeSnapshot(){
 let edits=Array.from(changed,i=>[i,patch(schedule[i].c)])
 let extra=schedule.filter(e=>e.c.custom).map(e=>[e.j,e.c.t]);return JSON.stringify({version:6,extra,edits,slots,held:held?patch(held):null})
}
function historyState(){
 $('undo').disabled=historyBefore.length===0
 $('redo').disabled=historyAfter.length===0
}
function remember(){
 clearTimeout(saveTimer)
 let next=takeSnapshot()
 if(next===savedVersion)return
 if(savedVersion){historyBefore.push(savedVersion);if(historyBefore.length>38)historyBefore.shift()}
 historyAfter=[];savedVersion=next;historyState();saveLocal()
}
function saveLocal(){
 try{localStorage.setItem(cacheName,savedVersion);$('persist').textContent='已保存到本机'}
 catch{$('persist').textContent='请导出保存'}
}
function queueSave(){
 $('persist').textContent='保存中'
 clearTimeout(saveTimer);saveTimer=setTimeout(remember,280)
}
function validateProject(data){
 if(Array.isArray(data)){
   check(data.length===41)
   let edits=[],i=0
   for(let [j,t] of data.entries()){
    let src=PACK.show[j];check(t.id===src.id&&t.cues.length===src.cues.length)
    for(let [n,c] of t.cues.entries()){
     let q=src.cues[n];check(q.t===c.t||j===7&&n===13&&c.t===258)
     let v=cleanPatch(c)
     if([4,7,15].includes(j)&&!c.desk){v.lion=q.lion;v.flip=q.flip;v.fade=q.fade}
     if(settings.some(k=>v[k]!==q[k])||c.desk){
       if(['power','a','b'].some(k=>c[k]!==q[k]))v.manualTone=true
       edits.push([i,v])
     }
     i++
    }
   }
   return {version:6,edits,slots:Array(8).fill(null),held:null}
 }
 check(data.version===6&&Array.isArray(data.edits)&&data.edits.length<=2048&&data.slots.length===8)
 let extra=data.extra||[]
 check(Array.isArray(extra)&&extra.length<=1454)
 let previous=-1
 for(let [n,t] of extra){
    check(Number.isInteger(n)&&n>=0&&n<41&&Number.isFinite(t)&&t>0&&t<PACK.show[n].duration)
    let f=Math.round((PACK.show[n].start+t)*24)
    check(f>previous&&Math.round(t*24)<24*PACK.show[n].duration&&!PACK.show[n].cues.some(c=>Math.round(c.t*24)===Math.round(t*24)))
    previous=f
 }
 return {version:6,extra,edits:data.edits.map(([n,v])=>{check(Number.isInteger(n)&&n>=0&&n<594+extra.length);return [n,cleanPatch(v)]}),
 slots:data.slots.map(m=>{if(!m)return null;check(typeof m.name==='string'&&typeof m.camera==='string'&&Object.hasOwn(cameras,m.camera));return {name:m.name.slice(0,22),camera:m.camera,cue:cleanPatch(m.cue)}}),held:data.held?cleanPatch(data.held):null}
}
function restore(data){
 shows=structuredClone(PACK.show);changed=new Set();slots=data.slots;held=data.held
 for(let [n,t] of data.extra||[])pushCustom(n,t,true)
 scheduleShow()
 for(let [n,q] of data.edits){applyPatch(schedule[n].c,q);changed.add(n)}
 scheduleShow();liveIndex=-1;fresh=true
}
function undoDesk(backward){
 remember()
 let a=backward?historyBefore:historyAfter,b=backward?historyAfter:historyBefore
 if(!a.length)return
 b.push(savedVersion);savedVersion=a.pop();restore(JSON.parse(savedVersion))
 liveIndex=locate(time);historyState();saveLocal();sync(true);drawMem()
 say(backward?'已撤销':'已重做',1050)
}
function commit(rate=false){
 stopReel();liveIndex=locate(time)
 if(!held)changed.add(liveIndex)
 if(rate)scheduleShow()
 fresh=true;refreshDesk();queueSave()
}
function modifyDesk(fn){fn(targetDesk());commit()}
function selectOnly(i,extra=false){
 if(!multi&&!extra)selected=new Set([i])
 else if(selected.has(i)&&selected.size>1)selected.delete(i)
 else selected=new Set([i,...selected])
 if(tab!=='lamp')changeTab('lamp')
 refreshDesk()
}
function setGroup(key,value){modifyDesk(d=>{for(let i of selected)d.groups[i][key]=value})}
function chooseWall(n){
 wallIndex=n;refreshDesk()
}
function monitorTime(){
 if(!readyDesk)return
 const t=clock(time,true)+' · '+pad(frameIndex(time)%24)
 $('onair').querySelector('b').textContent=t
 $('onair').classList.toggle('live',playing)
 $('onair').querySelector('span').textContent=dark?'黑场':held?'手动':playing?'播放中':'监看'
}
function mixDesk(s,p,c,w){
 let a=p.desk||defaultDesk,b=c.desk||defaultDesk
 let d={...b}
 if(a!==b&&w!==1){
  for(let k of ['haze','crowdGain','foxAngle','fxRate','bloom'])d[k]=mix(a[k],b[k],w)
  d.groups=b.groups.map((g,i)=>{
   let x=a.groups[i],gg={...g}
   for(let key of Object.keys(groupSpec))gg[key]=mix(x[key],g[key],w)
   if(x.color&&g.color)gg.color='#'+new T.Color(x.color).lerp(new T.Color(g.color),w).getHexString()
   return gg
  })
 }
 if(solo.size||d.groups.some(q=>q.mute))d.groups=d.groups.map((g,i)=>g.mute||solo.size&&!solo.has(i)?{...g,gain:0}:g)
 s.desk=d;s.prevDesk=a
 return s
}
function mountSlider(id,title,lo,hi,step,parent,get,set,format=x=>Math.round(x*100)+'%'){
 let box=document.createElement('div');box.className='slider'
 box.innerHTML='<label for="'+id+'">'+title+'</label><input id="'+id+'" type="range" min="'+lo+'" max="'+hi+'" step="'+step+'"><output></output>'
 $(parent).append(box)
 let input=$(id);sliders[id]=()=>{let v=get();input.value=v;box.lastElementChild.textContent=format(v)}
 input.oninput=()=>{set(+input.value);sliders[id]()}
}
function drawChannels(){
 let wrap=$('strips')
 for(let [id,title] of [...layers,'总控'].entries()){
   let el=document.createElement('div');el.className='rackUnit';el.style.setProperty('--tape',banks[id]||'#f5f5f5')
   let h=document.createElement('button');h.className='tape';h.textContent=title
   h.title=id===3?'重置输出至 100%':'选中整排'
   h.onclick=()=>{if(id===3){master=1;fresh=true}else{selected=new Set([0,1,2,3].map(x=>id*4+x));changeTab('lamp')}refreshDesk()}
   el.append(h);wrap.append(el)
   for(let i=id*4;i<(id===3?13:id*4+4);i++){
    let div=document.createElement('div')
    div.className='strip';div.id='strip'+i
    let label=i===12?'总输出':channels[i]
    div.innerHTML='<button class="channel" title="'+label+'"><em>'+(i===12?'ALL':pad(i+1))+'</em>'+(i===12?'':dirs[i%4])+'</button><div class="fader"><div class="scale"></div><input type="range" id="f'+i+'" aria-label="'+label+'" min="0" max="'+(i===12?1.5:2)+'" value="1" step=".01"><output></output></div><div class="mutes">'+(i===12?'<button title="复位总控">复位</button>':'<button title="关闭此灯组">M</button><button title="仅保留独亮组">S</button>')+'</div>'
    el.append(div)
    let f=$('f'+i)
    div.firstElementChild.onclick=e=>{if(i<12)selectOnly(i,e.shiftKey);else h.click()}
    f.oninput=()=>{
     if(i===12){master=+f.value;fresh=true;refreshDesk();return}
     if(!selected.has(i))selected=new Set([i])
     for(let k of selected)targetDesk().groups[k].gain=+f.value
     commit()
    }
    f.ondblclick=()=>{f.value=1;f.oninput()}
    let [mute,alone]=div.querySelectorAll('.mutes button')
    mute.onclick=()=>{if(i===12)h.click();else modifyDesk(d=>d.groups[i].mute=!d.groups[i].mute)}
    if(alone)alone.onclick=()=>{solo.has(i)?solo.delete(i):solo.add(i);fresh=true;refreshDesk()}
   }
 }
}
function refreshDesk(){
 if(!readyDesk)return
 const d=ctl(),c=cur(),q=groupSel(),i=locate(time)
 $('cueNo').textContent='CUE '+String(i+1).padStart(3,'0')
 $('editState').textContent=(held?'手动保持':changed.has(i)?'已修改':'跟随编排')+'　'+pad(pos().k+1)+' / '+pad(song().cues.length)
 $('hold').textContent=held?'退出保持':'手动保持';active('hold',!!held)
 $('writeCue').textContent=held?'写入提示':'下一提示 ›'
 $('focusGroup').textContent=selected.size>1?'已选 '+selected.size+' 组':channels[focusIndex()]
 $('aim').style.setProperty('--x',(q.pan+60)/1.2+'%')
 $('aim').style.setProperty('--y',(60-q.tilt)/1.2+'%')
 $('beamTint').value=q.color||c.a;$('crowdTint').value=d.crowdColor||c.b
 active('useProgram',!q.color);active('crowdAuto',!d.crowdColor)
 active('linkChannels',multi);active('allChannels',selected.size===12)
 $('soloHint').textContent=solo.size?solo.size+' 组独亮':''
 $('unSolo').hidden=!solo.size
 for(let k=0;k<=12;k++){
  let root=$('strip'+k),f=$('f'+k),g=d.groups[k],v=k===12?master:g.gain
  f.value=v;root.style.setProperty('--level',(v/+f.max*100)+'%')
  root.style.setProperty('--paint',g?.color||'var(--tape)')
  root.querySelector('output').textContent=Math.round(v*100)+'%'
  root.classList.toggle('picked',selected.has(k))
  if(k===12)continue
  let [mute,alone]=root.querySelectorAll('.mutes button')
  mute.classList.toggle('red',g.mute);alone.classList.toggle('yellow',solo.has(k))
  root.classList.toggle('unlit',g.mute||solo.size>0&&!solo.has(k))
 }
 for(let f of Object.values(sliders))f()
 $('legs').checked=d.legs;$('drums').checked=d.drums;$('grand').value=d.piano
 let wall=d.walls[wallIndex]
 $('wallLabel').textContent=zones[wallIndex]+'　'+(wall.art||'主画面')
 active('wallLink',!wall.art)
 for(let [k,b] of $$('#wallKeys button').entries()){b.classList.toggle('active',wallIndex===k);b.classList.toggle('routed',!!d.walls[k].art||d.walls[k].gain!==1)}
 for(let b of $$('#gallery button'))b.classList.toggle('active',b.dataset.image===wall.art)
 $('cueDelete').disabled=!pos().c.custom;$('pasteCue').disabled=!clipboard
 $('rigPic').style.setProperty('--p',c.lion*34+'px')
 $('rigPic').querySelector('span').textContent=Math.round(c.lion*100)+'%'
 $('rigPic').querySelector('small').textContent='转向 '+Math.round(d.foxAngle)+'°'
 $('label').textContent=(held?'手动保持':pos().c.name)+'　·　'+names[c.pattern]
 populate()
 if(tab==='sheet')for(let [k,b] of $$('#cues button').entries())b.classList.toggle('revised',changed.has(i-pos().k+k))
 livePanel()
}


function drawMem(){
 let wrap=$('banks');wrap.replaceChildren()
 for(let [i,m] of slots.entries()){
   const b=document.createElement('button');b.dataset.slot=i
   b.innerHTML='<small>'+pad(i+1)+'</small><b></b><span></span>'
   b.querySelector('b').textContent=m?m.name:'＋ 保存'
   if(m){
    b.querySelector('span').style.background='linear-gradient(90deg,'+m.cue.a+','+m.cue.b+')'
    b.classList.add('filled');b.title=m.name+' · '+cameras[m.camera][0]
   }
   b.onclick=()=>{if(!m||storing){storeSlot(i);return}remember();applyPatch(cur(),m.cue);angle(m.camera,true);commit(true);remember();say('调入「'+m.name+'」')}
   b.oncontextmenu=e=>{e.preventDefault();storeSlot(i)}
   wrap.append(b)
 }
}
function storeSlot(i){
 slot=i
 $('sceneName').value=slots[i]?.name||display(song())+' · '+pos().c.name
 $('sceneHeading').textContent=(slots[i]?'覆盖场景 ':'保存场景 ')+pad(i+1)
 $('sceneDelete').hidden=!slots[i]
 $('sceneDialog').showModal();$('sceneName').select()
}
function slotDone(){
 $('sceneDialog').close();storing=false;active('slotMode',false);drawMem();remember()
}
function quickScene(data){
 remember();applyPatch(cur(),{...patch(cur()),...data,manualTone:true,desk:desk0()})
 for(let k of ['lights','screens','fxOn'])$(k).checked=true
 commit(true);remember()
}
function setupDesk(){
 drawChannels();setupExtra()
 for(let [id,title] of Object.entries({hero:'全场',lion:'卧狐',gold:'金狮',bear:'青象',air:'俯视',rack:'背箱'})){
  const b=document.createElement('button');b.dataset.target=id;b.textContent=title
  b.onclick=()=>{
   if(id==='lion'&&stageFrame().lion<.72){
    if(held)say('当前为手动保持，请在机械页升起白狐')
    else{setPlay(false);jump(shows[7].start+100)}
   }
   if((id==='gold'||id==='bear')&&!ctl().legs)say('两端兽像已在机械页隐藏')
   angle(id,true)
  }
  $('watchbar').append(b)
 }
 on('cinema',toggleStudio)
 on('go',()=>{let ix=(locate(time)+1)%schedule.length;jump(schedule[ix].abs);setPlay(true)})
 on('black',()=>{dark=!dark;$('black').classList.toggle('cut',dark);$('black').lastChild.textContent=dark?'恢复输出':'黑场';fresh=true;monitorTime()})
 on('undo',()=>undoDesk(true));on('redo',()=>undoDesk(false))
 on('hold',()=>{remember();held=held?null:patch(cur());liveIndex=-1;fresh=true;sync(true);remember();say(held?'手动保持已开启，跨提示生效':'已返回节目编排')})
 on('writeCue',()=>{if(!held){$('nextCue').click();revealCue();return}
   let q=held;held=null;applyPatch(pos().c,q);commit(true);remember();say('已写入当前提示，恢复时间线控制')})
 on('restoreCue',()=>{remember()
   let {j,k,c}=pos(),src=c.custom?schedule[locate(time)-1].c:PACK.show[j].cues.find(q=>q.t===c.t)
   if(held)held=patch(src);else {applyPatch(c,src);if(!c.custom)changed.delete(locate(time))}
   scheduleShow();liveIndex=-1;sync(true);fresh=true;remember()
 })
 on('saveData',()=>{remember();let project={...JSON.parse(savedVersion),name:'万兽之王',fps:24,total:282672,shows};save(new Blob([JSON.stringify(project,null,2)],{type:'application/json'}),'万兽之王-中控工程.json')})
 on('loadData',()=>$('inputFile').click())
 $('inputFile').onchange=async e=>{
   try{
    const f=e.target.files[0];check(f.size<12000000)
    let data=validateProject(JSON.parse(await f.text()))
    remember();restore(data);sync(true);drawMem();remember()
    say('已导入 '+changed.size+' 个修改提示和 '+slots.filter(Boolean).length+' 个场景')
   }catch{say('工程格式或参数不符，原编排已保留')}finally{e.target.value=''}
 }
 on('linkChannels',()=>{multi=!multi;if(!multi)selected=new Set([focusIndex()]);refreshDesk()})
 on('allChannels',()=>{selected=selected.size===12?new Set([0]):new Set(channels.keys());changeTab('lamp')})
 on('unSolo',()=>{solo.clear();fresh=true;refreshDesk()})
 on('bankReset',()=>{solo.clear();master=1;modifyDesk(d=>d.groups.forEach(g=>{g.gain=1;g.mute=false}))})
 on('locateGroup',()=>angle(['south','east','north','west'][focusIndex()%4],true))
 on('resetGroup',()=>modifyDesk(d=>{for(let i of selected)d.groups[i]=group0()}))
 const setXY=e=>{
   let rect=$('aim').getBoundingClientRect()
   let pan=Math.round(clamp((e.clientX-rect.left)/rect.width)*120-60),tilt=Math.round(60-clamp((e.clientY-rect.top)/rect.height)*120)
   modifyDesk(d=>{for(let i of selected)Object.assign(d.groups[i],{pan,tilt})})
 }
 let pad=$('aim')
 pad.onpointerdown=e=>{pad.setPointerCapture(e.pointerId);setXY(e)}
 pad.onpointermove=e=>{if(pad.hasPointerCapture(e.pointerId))setXY(e)}
 pad.ondblclick=()=>modifyDesk(d=>{for(let i of selected)Object.assign(d.groups[i],{pan:0,tilt:0})})
 for(let [key,n] of [['gain','调光'],['pan','水平'],['tilt','俯仰'],['width','束宽']]){
  let deg=['pan','tilt'].includes(key)
  mountSlider('beam'+key,n,...groupSpec[key],deg?1:.01,'aimValues',()=>groupSel()[key],v=>setGroup(key,v),deg?x=>x+'°':undefined)
 }
 for(let col of ['#ff513a','#ffae53','#ffe9c0','#fbfbff','#8ef2cc','#52c9fd','#4569fa','#ac74fc','#f262b6']){
  let b=document.createElement('button');b.title=col;b.style.background=col;b.onclick=()=>setGroup('color',col);$('tints').append(b)
 }
 $('beamTint').oninput=e=>setGroup('color',e.target.value)
 on('useProgram',()=>setGroup('color',null))
 $('crowdTint').oninput=e=>modifyDesk(d=>d.crowdColor=e.target.value)
 on('crowdAuto',()=>modifyDesk(d=>d.crowdColor=null))
 for(let [k,n,key] of [['haze','光雾浓度','airCtrl'],['bloom','光晕强度','airCtrl'],['crowdGain','灯海亮度','crowdCtrl'],['foxAngle','白狐转向','sculptControls'],['fxRate','运动倍率','fxSliders']]){
  let deg=k==='foxAngle'
  mountSlider(k,n,...dialSpec[k],deg?1:.01,key,()=>ctl()[k],x=>modifyDesk(d=>d[k]=x),deg?v=>v+'°':undefined)
 }
 for(let [i,q] of zones.entries()){
   let b=document.createElement('button');b.textContent=q;b.onclick=()=>chooseWall(i);$('wallKeys').append(b)
 }
 for(let key of Object.keys(PACK.pics).filter(q=>!['白笼侧','白笼带'].includes(q))){
  let b=document.createElement('button');b.dataset.image=key
  let image=new Image();image.src=PACK.pics[key];image.loading='lazy';let l=document.createElement('span');l.textContent=key
  b.append(image,l);b.onclick=()=>{$('screens').checked=true;modifyDesk(d=>d.walls[wallIndex].art=key)}
  $('gallery').append(b)
 }
 mountSlider('zoneLevel','分区亮度',0,2,.01,'wallGain',()=>ctl().walls[wallIndex].gain,v=>modifyDesk(d=>d.walls[wallIndex].gain=v))
 on('wallClear',()=>modifyDesk(d=>d.walls=zones.map(wall0)))
 on('wallLink',()=>modifyDesk(d=>d.walls[wallIndex]=wall0()))
 on('wallFocus',()=>angle(wallIndex===12?'south':(wallIndex<8?['south','east','north','west']:['hero','ne','nw','sw'])[wallIndex%4],true))
 $('stage').addEventListener('dblclick',e=>{
   let rect=$('stage').getBoundingClientRect(),ray=new T.Raycaster()
   ray.setFromCamera({x:(e.clientX-rect.left)/rect.width*2-1,y:1-(e.clientY-rect.top)/rect.height*2},camera)
   let hit=ray.intersectObjects(scene.children.filter(x=>x.userData.zone!==undefined),false)[0]
   if(hit){if(!docked()&&innerWidth>950)toggleStudio()
    panel('console');wallIndex=hit.object.userData.zone;changeTab('wall');say('已选择 '+zones[wallIndex])}
 })
 $('rigPic').innerHTML='<svg viewBox="0 0 310 95" width="100%" height="100%"><g fill="none" stroke-width="1"><path d="M20 72 155 91 290 72 155 55Z" stroke="#526576"/><ellipse cx="155" cy="73" rx="85" ry="14" stroke="#536778"/><path d="M120 75V20 M190 75V20" stroke="#749199" stroke-dasharray="3 4"/><g id="elevator"><path d="M89 52v7a66 13 0 0 0 132 0v-7" stroke="#ebbf85" fill="#453423"/><ellipse cx="155" cy="52" rx="66" ry="13" stroke="#efd3a8" fill="#302e2d"/><ellipse cx="155" cy="52" rx="45" ry="9" stroke="#c0a689"/></g></g></svg><span></span><small></small>'
 $('switches').innerHTML='<div class="sec"><label>两端金狮与青象</label><input id="legs" type="checkbox"></div><div class="sec"><label>乐队设备</label><input id="drums" type="checkbox"></div><div class="sec"><label>三角钢琴</label><select id="grand"><option value="0">跟随节目</option><option value="1">上台</option><option value="2">撤下</option></select></div>'
 for(let key of ['drums','legs'])$(key).onchange=e=>modifyDesk(d=>d[key]=e.target.checked)
 $('grand').onchange=e=>modifyDesk(d=>d.piano=+e.target.value)
 for(let [k,v] of [['liftIn',1],['liftOut',0],['liftMid',.5]])on(k,()=>edit('lion',v))
 for(let [k,lift,gap,yaw,flip] of [['closeRig',-4,.04,0,1],['splitRig',2,3,0,0],['turnRig',0,1.8,76,0]])
    on(k,()=>{Object.assign(cur(),{lift,gap,yaw,flip});commit()})
 on('hoistView',()=>angle('hoist',true));on('rigHome',()=>angle('hero',true))
 for(let key of ['lion','flank','backlion','gold','bear','stairs','trap','bracket','rack']){
    let b=document.createElement('button');b.textContent=cameras[key][0]
    b.onclick=()=>{if(['lion','flank','backlion'].includes(key)&&cur().lion<.1){say('升降台位于台下，请使用「升起并近看」')}
     angle(key,true)}
    $('rigCams').append(b)
 }
 for(let [name,fx,color,haze] of [['冰雪','snow','#80bfff',1.14],['星火','sparks','#ff5740',1.24],['飘花','petals','#f28bbf',.8],['星海','stars','#c4efff',.56],['雨夜','rain','#617eea',1.55],['金尘','dust','#fdd482',1.43]]){
   let b=document.createElement('button');b.textContent=name;b.onclick=()=>{
     Object.assign(cur(),{fx,density:.78});$('fxOn').checked=$('crowd').checked=true
     modifyDesk(d=>{d.crowdColor=color;d.haze=haze})};$('vibes').append(b)
 }
 for(let [n,art,a,b,pattern,fx,lion] of [['白狐登台','吊灯','#ff9857','#ffdf89','fan','dust',1],['极地降雪','冰晶','#93d5ff','#9397ff','rain','snow',0],['琥珀焰火','荒原','#ff5d31','#fece63','crown','sparks',0],['青蓝漩涡','漩涡','#66ebe2','#4671f5','tunnel','mist',0]]){
   let button=document.createElement('button');button.textContent=n;button.style.setProperty('--color',a)
   button.onclick=()=>{quickScene({art,a,b,fx,pattern,lion,power:.86,density:.8,lift:1,gap:.08,flip:0,yaw:0,rate:.48});angle(lion?'lion':'hero',true)}
   $('looks').append(button)
 }
 on('storeLook',()=>{changeTab('mem');let empty=slots.indexOf(null);if(empty>=0)storeSlot(empty);else{storing=true;active('slotMode',true);say('请选择覆盖的场景')}})
 on('slotMode',()=>{storing=!storing;active('slotMode',storing);say(storing?'点击一个位置写入当前场景':'已返回调用模式')})
 on('sceneCancel',()=>{slotDone()})
 on('sceneDelete',()=>{slots[slot]=null;slotDone()})
 $('sceneForm').onsubmit=e=>{
   e.preventDefault();let name=$('sceneName').value.trim()
   if(!name)return
   slots[slot]={name,camera:view,cue:patch(cur())};slotDone();say('已存场景 '+String(slot+1).padStart(2,'0'))
 }
 on('copyCue',()=>{clipboard=patch(cur());refreshDesk();say('已复制参数')})
 on('pasteCue',()=>{if(clipboard){applyPatch(cur(),clipboard);commit(true);remember()}})
 on('applyAll',()=>{
  let tr=song();remember();let p=patch(cur())
  for(let [k,c] of tr.cues.entries()){let fade=c.fade;applyPatch(c,p);c.fade=fade;changed.add(locate(time)-pos().k+k)}
  held=null;scheduleShow();sync(true);fresh=true;remember();say('已应用到本曲 '+tr.cues.length+' 条提示，可撤销')
 })
 mountSlider('fade','渐变时长',0,15,.1,'fadeTime',()=>cur().fade,v=>edit('fade',v),x=>x.toFixed(1)+' s')
 on('playCue',()=>{jump(pos().abs);setPlay(true)})
 try{let prev=localStorage.getItem(cacheName);if(prev)restore(validateProject(JSON.parse(prev)))}catch{say('上次缓存未载入，当前使用默认编排')}
 savedVersion=takeSnapshot();historyState();drawMem();readyDesk=true
 window.addEventListener('pagehide',remember)
 document.addEventListener('change',e=>{if(e.target.matches('input[type=range],input[type=color]'))remember()})
}


function pushCustom(n,t,restoreOnly){
 let tr=shows[n],next=tr.cues.findIndex(c=>c.t>t)
 if(next===-1)next=tr.cues.length
 let origin=tr.cues[next-1]
 check(origin&&Number.isInteger(n)&&typeof t==='number'&&Number.isFinite(t)&&t>=0&&t<tr.duration)
 check(Math.round(origin.t*24)<Math.round(t*24)&&Math.round(t*24)<Math.round((tr.cues[next]?.t??tr.duration)*24))
 let cue={...structuredClone(origin),custom:true,name:'自编 · '+clock(t)+' · '+pad(Math.round(t*24)%24),t}
 if(!restoreOnly){applyPatch(cue,held||origin);cue.fade=0}
 tr.cues.splice(next,0,cue)
}
function insertDeskCue(){
 let current=pos(),n=current.j,frame=frameIndex(time),local=(frame-shows[n].start*24)/24
 if(Math.abs(frame-Math.round(current.abs*24))<1){say('这一帧已有提示，直接修改即可');return}
 if(schedule.length>=2048){say('提示数已达 2048');return}
 setPlay(false);remember()
 let key=locate(time)+1
 pushCustom(n,local,false)
 changed=new Set(Array.from(changed,i=>i>=key?i+1:i));changed.add(key)
 scheduleShow();held=null;jump(frame/24);remember();revealCue();say('已插入第 '+(frame+1)+' 帧，默认即时切换')
}
function dropDeskCue(){
 let {j,k,c}=pos()
 if(!c.custom)return
 setPlay(false);remember()
 let key=locate(time);shows[j].cues.splice(k,1);changed.delete(key)
 changed=new Set(Array.from(changed,i=>i>key?i-1:i))
 scheduleShow();jump(time);remember();revealCue();say('已移除自编提示')
}
function revealCue(){
 if(tab==='sheet')$('cues').querySelector('button.active')?.scrollIntoView({block:'nearest'})
}
function setupExtra(){
 on('cueInsert',insertDeskCue);on('cueDelete',dropDeskCue)
 let output=null,stream=null
 function releaseScreen(){
   stream?.getTracks().forEach(t=>t.stop());stream=null
   output=null;$('project').classList.remove('live');$('project').textContent='独立监看'
 }
 on('project',()=>{
   if(output&&!output.closed){output.close();releaseScreen();return}
   if(!$('stage').captureStream)return say('请用支持画布视频输出的浏览器')
   output=window.open('','_blank','popup,width=1200,height=675')
   if(!output){say('请允许本页打开监看窗口');return}
   try{
    const doc=output.document;doc.title='万兽之王 / 舞台监看'
    doc.body.style='background:black;margin:0;overflow:hidden;display:grid;place-items:center;height:100vh'
    let vid=doc.createElement('video');doc.body.append(vid)
    vid.style='width:100vw;height:100vh;object-fit:contain';vid.autoplay=true;vid.muted=true;vid.playsInline=true
    stream=$('stage').captureStream(30);vid.srcObject=stream
    vid.ondblclick=()=>{if(doc.fullscreenElement)doc.exitFullscreen();else doc.body.requestFullscreen?.()}
    output.addEventListener('beforeunload',releaseScreen,{once:true});$('project').classList.add('live');$('project').textContent='关闭监看'
    fresh=true;setTimeout(()=>fresh=true,270)
   }catch{output?.close();releaseScreen();say('未能启动独立监看')}
 })
 window.addEventListener('pagehide',()=>output?.close())
}

