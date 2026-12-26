const $=id=>document.getElementById(id),$$=s=>Array.from(document.querySelectorAll(s)),on=(id,f)=>$(id).onclick=f,active=(id,v)=>$(id).classList.toggle('active',v)
const paths={play:'M6 3.7v16.6L20 12Z',pause:'M6 4h4v16H6ZM14 4h4v16h-4Z',prev:'M5 5h1.5v14H5ZM19 5v14L8 12Z',step:'M19 5l-7 7 7 7M11 5l-7 7 7 7',up:'M5 15l7-7 7 7',down:'M5 9l7 7 7-7',list:'M8 6h13M8 12h13M8 18h13M3 6h.5M3 12h.5M3 18h.5',loop:'M18 2l3 3-3 3M21 5H8a5 5 0 0 0-5 5v2M6 22l-3-3 3-3M3 19h13a5 5 0 0 0 5-5v-2',close:'M6 6l12 12M6 18L18 6',full:'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5',mix:'M5 3v6M5 13v8M12 3v10M12 17v4M19 3v3M19 10v11M2 9h6v4H2ZM9 13h6v4H9ZM16 6h6v4h-6Z',film:'M3 4h18v16H3zM7 4v16M17 4v16M3 9h4M3 15h4M17 9h4M17 15h4M7 12h10',camera:'M3 6h12v12H3ZM15 10l6-3v10l-6-3Z',orbit:'M16 7c4 .8 6 2.5 6 5 0 3-4 5.5-10 5.5S2 15 2 12c0-2.6 3-4.3 7-5.2M6 4l3 2.8-2.5 3M12 3v4m0 10v4',photo:'M3 7h4l2-3h6l2 3h4v13H3ZM16 13a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z',info:'M22 12A10 10 0 1 1 2 12a10 10 0 0 1 20 0M12 11v5m0-9v.5',rec:'M22 12A10 10 0 1 1 2 12a10 10 0 0 1 20 0M17 12A5 5 0 1 1 7 12a5 5 0 0 1 10 0',clean:'M3 3l18 18M7 7a15 15 0 0 0-5 5c6 8 12 8 15 5M11 6c4-1 8 2 11 6l-2.4 2.8M10 10a3 3 0 0 0 4 4'}
Object.assign(paths,{expand:'M8 4H4v4M16 4h4v4m0 8v4h-4M4 16v4h4',undo:'m8 4-5 5 5 5M3 9h11a6 6 0 0 1 0 12h-3',redo:'m16 4 5 5-5 5m5-5H10a6 6 0 0 0 0 12h3',go:'m7 5 8 7-8 7'})
const icon=n=>'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+paths[n]+'" '+(['play','pause','prev'].includes(n)?'style="fill:currentColor;stroke-width:1.25"':'')+'/></svg>'
$$('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon))
const pad=n=>String(n).padStart(2,'0'),clock=(t,long=false)=>{let a=Math.floor(Math.max(0,t));return (long||a>=3600?pad(Math.floor(a/3600))+':':'')+pad(Math.floor(a/60)%60)+':'+pad(a%60)}
const names={fan:'扇面',cross:'交叉',column:'光柱',halo:'光环',wave:'波浪',tunnel:'隧道',sweep:'横扫',crown:'冠冕',laser:'镭射',arch:'穹拱',rain:'垂落',hush:'静光'}
const fxNames={none:'无',snow:'降雪',petals:'花瓣',dust:'金尘',sparks:'火花',embers:'余烬',mist:'薄雾',confetti:'彩纸',stars:'星屑',rain:'细雨'}
let shows=structuredClone(PACK.show),schedule=[],time=1590,playing=false,phase=0,elapsed=0,speed=1,uniformTime=false,loop=false,recording=null,recTime=0,moveCam=false,direct=false,cutPos='',view='hero',saveNow=false,lastRow=-1,lastCue=-1,lastTick=-1,full=false,pane='',tab='lamp',editing=false,freeze=false,mode='live',fresh=true,changed=new Set(),toastTimer,raf
const totalTime=shows.at(-1).start+shows.at(-1).duration,clampTime=t=>clamp(t,0,totalTime-1/24)
// One entry per programme, from the first landings of each lighting state.
const featureCue=[3,7,13,6,7,5,8,6,8,9,8,7,16,11,10,8,8,7,10,15,10,10,7,7,3,6,8,11,8,31,6,13,4,9,4,10,3,6,5,16,3]
const featureTimes={1:72,2:104,3:145,4:219,5:121,8:96,10:155,11:149,14:194,18:162,20:248,22:202,28:307,32:211,40:330,41:99}
const featureCam='hero sw front ne sw east south lion hero sw hero nw north ne hero floor front sw air nw south front ne hero west sw drum piano hero east sw port air front ne hero nw south sw hero port'.split(' ')
let reel=false,reelStart=0
function stopReel(){
 reel=false;$('stopReel').hidden=true
}
function feature(i,all=false){
 let tr=shows[i],k=featureCue[i]-1,q=PACK.show[i].cues[k],from=tr.start+q.t+q.fade
 const points=featureTimes
 from=tr.start+Math.min(tr.duration-10,points[tr.id]??from-tr.start)
 stopMotion();stopReel();panel('');loop=false;active('loop',false)
 jump(from)
 angle(featureCam[i],true)
 if(!all||!i){speed=1;$('speed').textContent='1×'}setPlay(true)
 if(all){
   reel=true;reelStart=from;$('stopReel').hidden=false
   $('stopReel').textContent='亮点连播　'+pad(i+1)+' / 41　×'
 }
}
function scheduleShow(){
 schedule=[]
 for(let [j,tr] of shows.entries())for(let [k,c] of tr.cues.entries()){
   let prev=schedule.at(-1),abs=(tr.start*24+Math.round(c.t*24))/24,dt=prev?abs-prev.abs:0
   let anchor=prev?prev.anchor+dt*(.24+prev.c.rate*1.92):0
   schedule.push({j,k,c,abs,anchor})
 }
}
scheduleShow()
const locate=t=>{let l=0,r=schedule.length;while(r-l>1){let m=(l+r)>>1;if(schedule[m].abs<=t)l=m;else r=m}return l}
const pos=()=>schedule[locate(time)],song=()=>shows[pos().j],cur=()=>held||pos().c
const display=s=>s.title.replace(/^Vcr(\d+)/i,'VCR 0$1').replace(/^Talk(\d+)/i,'Talk 0$1').replace(/Time/,'时刻')
function say(msg,d=2100){clearTimeout(toastTimer);$('toast').textContent=msg;$('toast').hidden=false;toastTimer=setTimeout(()=>$('toast').hidden=true,d)}
function setPlay(v){
 playing=v;lastStamp=performance.now();$('play').querySelector('i').innerHTML=icon(v?'pause':'play');$('play').setAttribute('aria-label',v?'暂停':'播放');monitorTime()
}
function jump(t,hard=true){liveIndex=-1;stopReel();time=clampTime(t);freeze=false;fresh=true;if(hard)cutPos='';sync(true)}
function point(n){const e=schedule[clamp(n,0,schedule.length-1)];jump(e.abs+(playing?0:Math.max(0,Math.min(e.c.fade,(schedule[n+1]?.abs??totalTime)-e.abs-1/24))))}
function track(n,closeAfter=true){
 let tr=shows[(n+shows.length)%shows.length];jump(tr.start+(playing?0:Math.min(tr.cues[0].fade,tr.cues[1].t-1/24)))
 if(closeAfter)panel('');if(!moveCam&&!direct&&['piano','drum','lion','bear','gold','lamp','speaker','rack','fanbox','hoist','plug','bracket','steel','lens','stairs','trap','flank','backlion','haloRig'].includes(view))angle('hero',true)
}
const cameras={
 hero:['东南看台',59,33,91,0,11.5,0,40],south:['南面',0,23,83,0,12.5,0,46],east:['东面',104,21,2,0,12.5,0,37],north:['北面',0,28,-86,0,12.4,0,46],west:['西面',-103,22,-2,0,12.4,0,38],
 sw:['西南看台',-63,22,84,0,12,0,44],ne:['东北看台',69,31,-82,0,12,0,41],nw:['西北看台',-72,36,-82,0,12,0,41],air:['高空俯视',-18,114,105,0,7,0,49],
 floor:['内场',-8,5.4,59,0,15.7,0,55],roof:['灯架',34,28,34,19,30,17,41],lion:['中央白狐',4.8,7.64,12.9,0,6.11,.2,41],flank:['升降台侧面',14.7,7.04,2.9,0,5.7,0,47],backlion:['升降台背面',-10,7.7,-13.85,0,5.28,0,45],haloRig:['内环灯阵',11.39,27.41,8.48,8.58,32.95,9.75,53],gold:['西端金狮',-70,7.77,16,-87,6.58,0,38],bear:['东端青象',72,8.4,17,87,6.6,0,39],drum:['鼓组',19.6,4.69,-2,18,3.75,-5.36,42],piano:['钢琴',-.7,4.7,24.4,-1.3,3.72,21,36],port:['环幕近景',16,17,49,0,16,0,43],rack:['屏幕后箱',2.65,18.4,10.63,1.65,16.6,15.36,47],fanbox:['电源与散热',.33,15.97,12.84,.86,15.82,15.24,45],hoist:['上幕吊机',3.8,29.1,11.54,1.34,27.87,15.4,43],bracket:['音响吊架',34.45,26.88,20.13,31.8,25.91,18.15,45],plug:['线阵跳线',32.68,24.71,16.44,31.8,24.39,18.15,46],steel:['井架锁销',27.59,4.15,15.26,29.4,3.88,11.7,48],lens:['灯具背壳',3.54,3.81,23.84,2.69,3.37,24.86,44],stairs:['东台阶',56.46,4.17,2.89,48.3,1.46,.24,45],trap:['环台踏步',5.4,5.28,6.08,3.84,3.65,4.52,49],a2:['内场斜侧',-34,4.58,46,-4,16,0,62],lamp:['台口摇头灯',.33,3.87,26.04,-.34,3.31,24.86,43],speaker:['线阵音响',36,27,23,25,20,15,45],front:['正面全景',0,24,94,0,16.7,0,46],pit:['舞台内侧',-23,6.5,-9,3,8,7,55]}
let updateTitle,camera,controls,transition=null,scene,renderer,device,screen,pics={},venue,updateProps,updateLighting,updateLED
function stopMotion(){
 moveCam=false;direct=false;active('orbit',false);active('autoCam',false);transition=null;fresh=true
}
function fit(deg){let ratio=camera.aspect,scale=Math.max(1,1.58/ratio);return Math.min(106,Math.atan(Math.tan(deg*PI/360)*scale)*360/PI)}
function angle(id,immediate=false,byAuto=false){
 if(!byAuto)stopMotion()
 $('cams').hidden=true
 let [name,x,y,z,u,v,w,f]=cameras[id];view=id;
 if(['fanbox','rack','hoist'].includes(id)){
    let snap=stageFrame(),h=snap.lift+(id==='hoist'?.5:-.5)*snap.gap
    y+=h;v+=h
 }
 $('cameraName').textContent=name;$$('#watchbar button').forEach(b=>b.classList.toggle('active',b.dataset.target===id))
 $$('#cams button').forEach(b=>b.classList.toggle('active',b.dataset.cam===id))
 let end=V(x,y,z),tar=V(u,v,w),fov=fit(f)
 if(!['air','drum','bear','gold','piano','roof','pit','lion','floor','port','lamp','speaker','rack','fanbox','hoist','plug','bracket','steel','lens','stairs','trap','flank','backlion','haloRig'].includes(view)&&camera.aspect<1.16)end.y+=7
 const A=new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target)),B=new T.Spherical().setFromVector3(end.clone().sub(tar))
 B.theta=A.theta+Math.atan2(sin(B.theta-A.theta),cos(B.theta-A.theta))
 if(immediate||Math.min(A.radius,B.radius)<48||Math.max(A.radius,B.radius)>140){
  transition=null;controls.target.copy(tar);camera.position.copy(end);camera.fov=fov;camera.updateProjectionMatrix();controls.update()
 }else transition={A,B,target0:controls.target.clone(),target1:tar,t0:performance.now(),f0:camera.fov,f1:fov}
 fresh=true
}
function cameraTick(now,dt,s){
 if(direct){
    let idx=Math.floor((s.time-shows[s.song-1].start)/11),key=s.song+'-'+idx
    if(key!==cutPos){
     let seq=['hero','south','sw','north','ne','floor','nw','west','air','east']
     let id=seq[(Math.floor(s.song*2.73)+idx)%seq.length]
     if(s.song===28&&idx%3===0)id='piano'
     if(s.song===27&&idx%3===0)id='drum'
     if(s.lion>.8&&idx%2===0)id='lion'
     if(s.song===2&&idx===4)id='gold'
     angle(id,true,true);cutPos=key
    }
    if(view==='lion'&&s.lion<.22)angle('south',true,true)
 }
 if(transition){
   let {A,B,t0,f0,f1,target0,target1}=transition,t=smooth((now-t0)/820)
   controls.target.lerpVectors(target0,target1,t)
   camera.position.setFromSpherical(new T.Spherical(mix(A.radius,B.radius,t),mix(A.phi,B.phi,t),mix(A.theta,B.theta,t))).add(controls.target)
   camera.fov=mix(f0,f1,t);camera.updateProjectionMatrix()
   if(t>=1)transition=null
 }
 controls.autoRotate=moveCam
 controls.update(Math.min(dt,.08))
}
function save(blob,name){
 let a=document.createElement('a'),u=URL.createObjectURL(blob);a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),30000)
}
function span(){const tr=song();return uniformTime?[0,totalTime]:[tr.start,tr.duration]}
function updateBar(){
 cueTrace()
 let tr=song(),s=uniformTime?shows:tr.cues
 $('segments').innerHTML=s.map((x,j)=>{
  let q=uniformTime?(x.cues.find(z=>z.power>.55)||x.cues[0]):x
  let len=uniformTime?x.duration:(s[j+1]?.t??tr.duration)-x.t
  return '<span style="flex:'+len+';background:linear-gradient(90deg,'+q.a+','+q.b+')"></span>'
 }).join('')
 $('markers').innerHTML=schedule.filter(e=>e.c.custom&&e.abs>=span()[0]&&e.abs<span()[0]+span()[1]).map(e=>'<i style="left:'+((e.abs-span()[0])/span()[1]*100)+'%"></i>').join('');$('spanMode').textContent=uniformTime?'全场':'本曲';$('end').textContent=clock(span()[1],uniformTime)
 $('seek').setAttribute('aria-valuemax',span()[1])
}
function sync(reset=false){
 let i=locate(time),{j,c,k}=schedule[i],row=shows[j],newSong=j!==lastRow
 if(newSong||reset){
   $('title').textContent=display(row);$('currentNum').textContent=pad(j+1);updateBar()
   if(newSong){
    $$('#tracks button').forEach(b=>b.classList.toggle('active',Number(b.dataset.n)===j))
    if(pane==='playlist')scrollActive()
   }
   $('sheetTitle').textContent=pad(j+1)+'　'+display(row)
   $('design').textContent=row.design;$('evidence').textContent=row.evidence
   $('cues').innerHTML=row.cues.map((co,index)=>'<button data-cue="'+index+'"><small>'+clock(co.t)+'</small><i style="background:'+co.a+'"></i>'+co.name+'<span>'+names[co.pattern]+'</span></button>').join('')
 }
 if(i!==lastCue||reset){
   $('swatches').style.background='linear-gradient(100deg,'+c.a+' 0 50%,'+c.b+' 50%)'
   $('label').textContent=c.name+'　·　'+names[c.pattern]
   $$('#cues button').forEach(el=>el.classList.toggle('active',Number(el.dataset.cue)===k))
   $('editState').textContent=(changed.has(i)?'已修改':'跟随编排')+'　'+pad(k+1)+' / '+pad(row.cues.length)
   populate()
 }
 let [base,du]=span(),pct=(time-base)/du*100
 $('past').style.width=pct+'%';$('needle').style.left=pct+'%'
 if(Math.floor(time)!==lastTick||reset){
   $('pos').textContent=clock(time-base,uniformTime)
   $('seek').setAttribute('aria-valuenow',Math.floor(time-base));$('seek').setAttribute('aria-valuetext',$('pos').textContent)
 }
 if(i!==lastCue&&liveIndex!==i)liveIndex=-1;if(i!==lastCue||reset)refreshDesk();lastTick=Math.floor(time);lastRow=j;lastCue=i;livePanel();monitorTime()
}
function menu(filter=''){
 $('tracks').innerHTML=shows.map((tr,i)=>
   (pad(i+1)+display(tr)+tr.title).toLowerCase().includes(filter.toLowerCase().trim())?'<div class="choose"><button data-n="'+i+'" class="'+(i===pos().j?'active':'')+'"><small>'+pad(i+1)+'</small><i style="background:'+(tr.cues.find(c=>c.power>.54)||tr.cues[0]).a+'"></i><strong>'+display(tr)+'</strong><span>'+clock(tr.duration)+'</span></button><button class="feature" title="播放本段亮点" aria-label="'+display(tr)+'亮点" data-feature="'+i+'">亮点</button></div>':''
 ).join('')||'<p>没有匹配的节目</p>'
}
function scrollActive(){const b=$('tracks').querySelector('.active');if(b)$('tracks').scrollTop=b.offsetTop-$('tracks').offsetTop-140}
function panel(which){
 pane=which;$('playlist').hidden=pane!=='playlist';$('console').hidden=pane!=='console'&&!docked();$('cams').hidden=true
 active('list',pane==='playlist');active('control',pane==='console')
 if(pane==='playlist'){$('search').value='';menu();scrollActive()}
 if(pane==='console'||docked()){populate();livePanel()}
 fresh=true
}
function changeTab(t){tab=t;$$('nav button').forEach(b=>b.classList.toggle('active',b.dataset.tab===t));['lamp','wall','mechanism','airFX','mem','sheet','meterPanel'].forEach(k=>$(k).hidden=k!==t);$('console').querySelector('.scroll').scrollTop=0;livePanel();refreshDesk()}
function edit(key,value){
 if(key==='fx'&&value!=='none'&&!cur().density)cur().density=.58
 cur()[key]=value
 if(['a','b','power'].includes(key))cur().manualTone=true
 commit(key==='rate')
}
const ranges=[['power','灯光亮度',0,1,.01,'lightSliders'],['rate','运动速度',0,1,.01,'lightSliders'],['density','粒子密度',0,1,.01,'fxSliders'],['screenGain','画面亮度',0,2,.01,'lumSlider'],['lift','整体升降',-4,2,.01,'stageSliders'],['gap','上下间距',0,3,.01,'stageSliders'],['yaw','百叶角度',0,84,1,'stageSliders'],['flip','台口翻屏',0,1,.01,'stageSliders'],['lion','升降行程',0,1,.01,'sculptControls']]
function setValue(key,x){
 $(key).value=x
 $('v'+key).textContent=key==='lift'||key==='gap'?Number(x).toFixed(2)+' m':key==='yaw'?Math.round(x)+'°':Math.round(x*100)+'%'
}
function populate(){
 const c=cur()
 for(let [key] of ranges)if(key!=='screenGain')setValue(key,c[key])
 $('a').value=c.a;$('b').value=c.b;$('art').value=c.art;$('artPic').src=PACK.pics[c.art]
 for(let [id,key] of [['patterns','pattern'],['effects','fx']])$$('#'+id+' button').forEach(b=>b.classList.toggle('active',b.dataset.val===c[key]))
}
function setup(){
 $('cams').innerHTML=Object.entries(cameras).map(([key,[name]])=>'<button data-cam="'+key+'">'+name+'</button>').join('')
 $('cams').onclick=e=>{let b=e.target.closest('button');if(b)angle(b.dataset.cam)}
 on('cameraButton',()=>{let v=$('cams').hidden;panel('');$('cams').hidden=!v})
 on('orbit',()=>{let v=!moveCam;stopMotion();if(v&&['gold','bear','piano','drum','roof','pit','lamp','speaker','rack','fanbox','hoist','plug','bracket','steel','lens','stairs','trap','flank','backlion','haloRig'].includes(view))angle('hero',true);moveCam=v;active('orbit',v)})
 on('autoCam',()=>{stopReel();let v=!direct;stopMotion();cutPos='';direct=v;active('autoCam',v);if(v)setPlay(true)})
 on('full',()=>{if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen?.().catch(()=>say('请使用浏览器的全屏功能'))})
 on('still',()=>{saveNow=true;fresh=true})
 on('record',record);on('recorder',record)
 on('help',()=>{panel('');$('about').showModal()})
 on('clean',()=>{document.body.classList.add('minimal');panel('');resize();document.body.classList.add('minimal');$('restore').hidden=false})
 on('restore',()=>{document.body.classList.remove('minimal');$('restore').hidden=true;panel('');resize()})
 on('list',()=>panel(pane==='playlist'?'':'playlist'));on('songName',$('list').onclick)
 on('control',()=>{if(!document.body.classList.contains('studio')&&innerWidth>950)toggleStudio();else panel(pane==='console'?'':'console')});on('cueName',()=>{panel('console');changeTab('sheet')})
 $$('[data-close]').forEach(b=>b.onclick=()=>{panel('');$('about').close()})
 on('play',()=>{if(time>=totalTime-.05&&!playing)jump(0);setPlay(!playing)})
 on('next',()=>track(pos().j+1,false));on('back',()=>track(pos().j-1,false))
 on('nextCue',()=>{if(locate(time)===schedule.length-1){jump(0);return}point(locate(time)+1)})
 on('prevCue',()=>point(locate(time)-1));on('spanMode',()=>{uniformTime=!uniformTime;sync(true)})
 on('loop',()=>{stopReel();loop=!loop;active('loop',loop);say(loop?'单曲循环':'全场顺序播放')})
 const speeds=[1,2,4,8,16,32,.5];on('speed',()=>{speed=speeds[(speeds.indexOf(speed)+1)%speeds.length];$('speed').textContent=speed+'×'})
 $('search').oninput=e=>menu(e.target.value);$('tracks').onclick=e=>{let b=e.target.closest('button');if(b){if(b.dataset.feature!=null)feature(Number(b.dataset.feature));else track(+b.dataset.n)}}
 on('showcase',()=>feature(0,true));on('stopReel',()=>{stopReel();setPlay(false)})
 on('locate',()=>{$('search').value='';menu();scrollActive()});on('fromStart',()=>{panel('');loop=false;active('loop',false);jump(0);angle('hero',true);setPlay(true)})
 $('stage').addEventListener('pointerdown',()=>{stopMotion();$('cams').hidden=true;$('tip').classList.remove('show')})
 for(let b of $$('nav button'))b.onclick=()=>changeTab(b.dataset.tab)
 for(let [id,obj,key] of [['patterns',names,'pattern'],['effects',fxNames,'fx']]){
    $(id).innerHTML=Object.entries(obj).map(([val,name])=>'<button data-val="'+val+'">'+name+'</button>').join('')
    $(id).onclick=e=>{let b=e.target.closest('button');if(!b)return
      if(id==='effects'){$('fxOn').checked=true}
      else $('lights').checked=true
      edit(key,b.dataset.val)}
 }
 for(let [key,caption,lo,hi,step,wrap] of ranges){
    $(wrap).insertAdjacentHTML('beforeend','<div class="slider"><label for="'+key+'">'+caption+'</label><input type="range" id="'+key+'" min="'+lo+'" max="'+hi+'" step="'+step+'"><output id="v'+key+'"></output></div>')
    $(key).oninput=()=>{const v=Number($(key).value);setValue(key,v);if(key!=='screenGain')edit(key,v);fresh=true}
 }
 setValue('screenGain',1)
 for(let key of ['lights','fxOn','crowd','screens'])$(key).onchange=()=>fresh=true
 for(let key of ['a','b'])$(key).oninput=()=>edit(key,$(key).value)
 $('art').innerHTML=Object.keys(PACK.pics).filter(x=>!['白笼侧','白笼带'].includes(x)).map(q=>'<option>'+q+'</option>').join('')
 $('art').onchange=()=>{$('screens').checked=true;edit('art',$('art').value)}
 for(let [key,step] of [['artPrev',-1],['artNext',1]])on(key,()=>{let e=$('art');e.selectedIndex=(e.selectedIndex+step+e.length)%e.length;e.onchange()})
 on('focusLift',()=>{edit('lion',1);angle('lion',true)})
 $('cues').onclick=e=>{let b=e.target.closest('button');if(b)point(locate(time)-pos().k+Number(b.dataset.cue))}
 setupSeek();setupLive();setupDesk()
 window.addEventListener('keydown',e=>{
  if($('sceneDialog').open)return
  if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='z'&&!/INPUT|TEXTAREA/.test(e.target.tagName)){e.preventDefault();$(e.shiftKey?'redo':'undo').click();return}
  if(e.metaKey||e.ctrlKey||e.altKey)return
  if(e.key==='Escape'){panel('');$('restore').click();$('about').close();return}
  if($('about').open||/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return
  const action={v:'cinema',g:'go',',':'prevF','.':'nextF',' ':'play',ArrowLeft:'prevCue',ArrowRight:'nextCue',ArrowUp:'back',ArrowDown:'next',f:'full',l:'list',d:'control',h:$('restore').hidden?'clean':'restore',o:'orbit',p:'still','?':'help',c:'cameraButton'}[e.key]
  if(action){e.preventDefault();$(action).click()}
  if(/^[1234]$/.test(e.key))angle(['south','east','north','west'][+e.key-1])
 })
}
function setupSeek(){
 const bar=$('seek'),label=$('scrubLabel')
 let dragging=false,was=false,range
 function seek(e){
   let rect=bar.getBoundingClientRect(),x=clamp((e.clientX-rect.x)/rect.width),[base,len]=dragging?range:span(),t=base+Math.min(len-1/24,x*len),p=schedule[locate(t)]
   label.textContent=clock(t-base,uniformTime)+'　'+(uniformTime?display(shows[p.j]):p.c.name);label.style.left=clamp(x*rect.width,91,rect.width-91)+'px';label.hidden=false
   if(dragging)jump(t)
 }
 bar.onpointerdown=e=>{range=span();dragging=true;was=playing;setPlay(false);bar.setPointerCapture(e.pointerId);seek(e)}
 bar.onpointermove=seek
 bar.onpointerup=bar.onpointercancel=()=>{if(!dragging)return;dragging=false;setPlay(was);label.hidden=true}
 bar.onpointerleave=()=>{if(!dragging)label.hidden=true}
}
function record(){
 if(recording){if(recording.state==='recording')recording.stop();return}
 if(!window.MediaRecorder||!$('stage').captureStream){say('当前浏览器不支持录制，请使用 Chrome');return}
 try{
    const mime=['video/mp4;codecs=avc1.420033','video/webm;codecs=vp9','video/webm'].find(t=>MediaRecorder.isTypeSupported(t))
    let stream=$('stage').captureStream(24),name=display(song()),chunks=[],rec=new MediaRecorder(stream,{mimeType:mime,videoBitsPerSecond:6500000})
    rec.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)}
    rec.onstop=()=>{let size=chunks.reduce((n,x)=>n+x.size,0);if(size)save(new Blob(chunks,{type:rec.mimeType}),name+'-舞美.'+(rec.mimeType.includes('mp4')?'mp4':'webm'));else say('未捕获画面')
     stream.getTracks().forEach(t=>t.stop());recording=null;$('recorder').hidden=true;active('record',false);resize()}
    rec.onerror=()=>say('录制失败，请使用 Chrome 或 Blender 离线渲染')
    rec.start(1000);recording=rec;recTime=performance.now();active('record',true);$('recorder').hidden=false;setPlay(true);say('正在录制舞台画面，最长 5 分钟')
 }catch{say('当前浏览器不支持录制，请使用 Chrome')}
}


let lastStamp=0,buffer,quad,quadCamera
function stageFrame(){
 const i=locate(time),{j,abs,anchor}=schedule[i],c=held||schedule[i].c,p=held||schedule[Math.max(0,i-1)].c
 const w=freeze||held||!c.fade||liveIndex===i?1:smooth((time-abs)/Math.min(c.fade,Math.max(1/24,(schedule[i+1]?.abs??totalTime)-abs-1/24)))
 const s={...c,song:j+1,time,phase:anchor+(time-abs)*(.24+c.rate*1.92),view,blend:w,prevPattern:p.pattern,prevArt:p.art,prevFX:p.fx,oldDensity:p.density,
   a:new T.Color(p.a).lerp(new T.Color(c.a),w),b:new T.Color(p.b).lerp(new T.Color(c.b),w),
   height:renderer.domElement.height,lights:$('lights').checked,screens:$('screens').checked,fxOn:$('fxOn').checked,crowd:$('crowd').checked,
   screenGain:Number($('screenGain').value),venueMap:pics[p.art],venueMap2:pics[c.art],venueMix:w}
 for(const key of ['power','rate','lift','gap','yaw','flip','lion'])s[key]=mix(p[key],c[key],w)
 if(c.fx===p.fx)s.density=mix(p.density,c.density,w)
 if(!s.screens)s.venueMap=s.venueMap2=null
 s.reflections=$('mirror').checked
 return mixDesk(applyMeter(s),p,c,w)
}
function resize(){
 if(recording)return
 let w=$('viewport').clientWidth||innerWidth,h=$('viewport').clientHeight||innerHeight,d=Math.min(window.devicePixelRatio,1.75,2272/Math.max(w,h))
 let width=Math.max(2,2*Math.floor(w*d/2)),height=Math.max(2,2*Math.floor(h*d/2))
 renderer.setSize(width,height,false);buffer.setSize(width,height)
 camera.aspect=w/h;camera.fov=fit(cameras[view][7]);camera.updateProjectionMatrix();fresh=true
}
function setupPost(){
 const half=renderer.extensions.has('EXT_color_buffer_float')
 buffer=new T.WebGLRenderTarget(2,2,{type:half?T.HalfFloatType:T.UnsignedByteType,minFilter:T.LinearMipmapLinearFilter,generateMipmaps:true,samples:2})
 quadCamera=new T.OrthographicCamera(-1,1,1,-1,0,1)
 quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
  depthTest:false,depthWrite:false,uniforms:{base:{value:buffer.texture},lit:{value:1},bloom:{value:1}},
  vertexShader:`varying vec2 tex;
  void main(){tex=uv;gl_Position=vec4(position.xy,0.,1.);}`,
  fragmentShader:`
   varying vec2 tex;uniform sampler2D base;uniform float lit,bloom;
   void main(){
    vec3 col=textureLod(base,tex,0.).rgb;
    vec3 halo=textureLod(base,tex,2.5).rgb*.102+textureLod(base,tex,4.5).rgb*.135+textureLod(base,tex,6.6).rgb*.21;
    vec2 sun=1./vec2(textureSize(base,0));
    vec3 line=vec3(0.);
    for(int k=1;k<=5;k++){
      vec2 span=vec2(sun.x*float(k*k)*.92,0.);
      line+=max(vec3(0.),textureLod(base,tex+span,1.25).rgb-.42)+max(vec3(0.),textureLod(base,tex-span,1.25).rgb-.42);
    }
    col+=line*vec3(.006,.007,.009);
    col=mix(vec3(dot(col,vec3(.2126,.7152,.0722))),col,1.035);
    vec2 q=tex-.5;
    col=(col+bloom*max(vec3(0.),halo-.0017))*(1.-.93*dot(q,q));
    gl_FragColor=vec4(max(vec3(0.),col)*lit,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    float z=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
    gl_FragColor.rgb+=lit>0.?(z-.5)*.011:0.;
   }`}))
 quad.frustumCulled=false
}
function frame(now){
 let dt=clamp((now-lastStamp)*.001,0,.6);lastStamp=now
 if(playing){
   let tr=song();time+=dt*speed
   if(reel&&time>=reelStart+9){
     if(tr.id===shows.length){setPlay(false);stopReel()}else feature(tr.id,true)
   }
   if(loop&&time>=tr.start+tr.duration)time-=tr.duration
   if(time>=totalTime){time=clampTime(totalTime);setPlay(false)}
   sync();fresh=true
 }
 if(recording){
    let wall=(now-recTime)*.001;$('recorder').querySelector('span').textContent=clock(wall)
    if(recording.state==='recording'&&wall>300)recording.stop()
 }
 let s=direct?stageFrame():null
 cameraTick(now,dt,s)
 if(fresh||transition||moveCam||saveNow||recording){
   s=s||stageFrame();s.view=view;fresh=false
   venue.update(s);updateProps(s);updateLED(s,camera);updateTitle(s);updateLighting(s,camera)
   quad.material.uniforms.lit.value=dark?0:master;quad.material.uniforms.bloom.value=s.desk.bloom
   renderer.setRenderTarget(buffer);renderer.render(scene,camera)
   renderer.setRenderTarget(null);renderer.render(quad,quadCamera)
   if(saveNow){
     const name=pad(s.song)+'_'+display(song())+'_'+clock(time-song().start).replaceAll(':','-')+'.png'
     saveNow=false;$('stage').toBlob(blob=>blob?save(blob,name):say('未能保存当前画面'),'image/png')
   }
 }
 raf=requestAnimationFrame(frame)
}
async function startStage(){
 const canvas=$('stage')
 renderer=new T.WebGLRenderer({canvas,powerPreference:'high-performance',antialias:false})
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.03;renderer.outputColorSpace=T.SRGBColorSpace
 scene=new T.Scene();scene.background=new T.Color(0x080e1f);scene.fog=new T.FogExp2(0x0b1121,.0025)
 camera=new T.PerspectiveCamera(40,innerWidth/innerHeight,.08,1100)
 camera.position.set(59,33,91)
 controls=new OrbitControls(camera,canvas)
 controls.enableDamping=true;controls.dampingFactor=.108;controls.maxDistance=179;controls.minDistance=1.35
 controls.maxPolarAngle=PI*.52;controls.autoRotateSpeed=.78;controls.zoomSpeed=1.16
 controls.addEventListener('change',()=>fresh=true)
 await unpackMeters();setupPost();resize();setup();menu();angle(view,true);updateTitle=await prepareMark()
 await Promise.all(Object.entries(PACK.pics).map(async ([id,src])=>{
   let tex=await new T.TextureLoader().loadAsync(src)
   tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());pics[id]=tex
 }))
 venue=makeVenue(T,scene);updateLED=walls(scene,pics);updateLighting=lighting(scene,venue.lampRows);updateProps=await loadInstruments(scene)
 window.addEventListener('resize',()=>{panel(pane);resize()});new ResizeObserver(()=>resize()).observe($('viewport'))
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();setPlay(false);say('图形设备重置，正在恢复…',4000)})
 canvas.addEventListener('webglcontextrestored',()=>{fresh=true})
 panel('');sync(true);setPlay(false);frame(performance.now());$('loader').hidden=true
 $('tip').classList.add('show');setTimeout(()=>$('tip').classList.remove('show'),3000)
}
startStage().catch(err=>{
 console.error(err);$('loader').querySelector('span').textContent='请用支持 WebGL 2 的新版 Chrome 打开，检查是否启用了图形加速。'
})
