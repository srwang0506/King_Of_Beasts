// The show clock follows every programme from the opening frame to the closing frame.
// Decouple the procedural light oscillators from the sped-up timeline to avoid strobing.
const filmCues=[
 'hero',
 'south sw',
 'north hero front',
 'sw east ne',
 'hero south nw',
 'gold south',
 'sw front hero',
 'north lion flank hero',
 'sw south',
 'ne front sw',
 'air hero front',
 'sw north',
 'hero south nw front',
 'ne front hero',
 'sw east south',
 'nw hero south',
 'air sw north',
 'hero front ne',
 'sw air front',
 'north hero east sw',
 'south nw hero',
 'front floor hero',
 'north sw',
 'ne south hero',
 'bear',
 'nw front',
 'hero drum sw',
 'south piano sw front piano hero',
 'north air sw',
 'hero gold ne haloRig south lamp floor bear nw rack sw front hero',
 'south sw north',
 'hero port nw',
 'air',
 'front sw',
 'nw south hero',
 'ne front sw',
 'roof',
 'south nw hero',
 'north',
 'air hero south sw east front ne',
 'front'
].map(row=>row.split(' '))
const filmAt=[...shows.map(row=>Math.round(row.start*14400/totalTime)),14400]
const filmSplices={
  3:[82,211],8:[84,178,245],13:[89,189,305],14:[86,175],18:[83,196],22:[91,164],
  27:[75,124],28:[72,173,276,400,481],30:[105,184,274,362,449,552,653,743,835,922,1010,1127],
  32:[109,230],40:[82,175,243,351,437,526]
}
let filmCanvas,ink10,projection,filmLabels=[],hasPrepared=false
function filmSetup(){
 if(hasPrepared)return
 hasPrepared=true
 cancelAnimationFrame(raf);setPlay(false);stopReel();stopMotion()
 document.body.classList.add('minimal');panel('');resize()
 if(shows.length!==41||filmCues.length!==41||schedule.length!==594||totalTime!==11778)throw Error('timeline')
 for(let [i,v] of filmCues.entries()){
    for(let id of v)if(!cameras[id])throw Error('bad camera '+id)
    let p=filmSplices[i+1]||Array.from({length:v.length-1},(_,k)=>(k+1)*shows[i].duration/v.length)
    if(p.length!==v.length-1)throw Error('edit '+i)
    filmSplices[i+1]=[0,...p,shows[i].duration]
 }
 // Low-pass each sensor in the source time domain before sampling. Never mix across songs.
 const smoothReadings=(raw,n)=>{
   const filtered=new Uint8Array(raw.length)
   for(let row of shows){
     const a=row.start*24,b=a+row.duration*24
     const totals=new Float64Array(n)
     for(let k=a;k<a+28;k++)for(let c=0;c<n;c++)totals[c]+=raw[n*k+c]
     for(let j=a;j<b;j++){
       const count=Math.min(b,j+28)-Math.max(a,j-27)
       for(let c=0;c<n;c++){
        filtered[j*n+c]=Math.round(totals[c]/count)
        if(j-27>=a)totals[c]-=raw[n*(j-27)+c]
        if(j+28<b)totals[c]+=raw[n*(j+28)+c]
       }
     }
   }
   return filtered
 }
 meter=smoothReadings(smoothReadings(meter,12),12);field=smoothReadings(field,24)
 const W=renderer.domElement.width,H=renderer.domElement.height
 if(W!==1920||H!==1080)throw Error('render size '+W+'x'+H)
 filmCanvas=document.createElement('canvas');filmCanvas.width=W;filmCanvas.height=H
 ink10=filmCanvas.getContext('2d',{alpha:false})
 projection=ink10.createLinearGradient(0,810,0,1080)
 projection.addColorStop(0,'rgba(1,3,9,0)');projection.addColorStop(.59,'rgba(1,3,9,.42)');projection.addColorStop(1,'rgba(1,3,9,.74)')
 // Cache the bilingual lower-third as a separate layer. It clears after each opening.
 for(let [idx,tr] of shows.entries()){
    let label=document.createElement('canvas');label.width=1040;label.height=188
    let ctx=label.getContext('2d')
    let name=display(tr).replace('Opening','开场').replace('Ending','谢幕')
    ctx.shadowColor='rgba(0,0,0,.9)';ctx.shadowBlur=8
    ctx.fillStyle='#ffdda9';ctx.font='600 18px Menlo,monospace'
    ctx.fillText(pad(idx+1)+' / 41',94,62)
    ctx.fillStyle='#dfc296';ctx.fillRect(79,47,3,88)
    ctx.font='600 47px "PingFang SC","Microsoft Yahei",sans-serif'
    ctx.fillStyle='#ffffff';ctx.fillText(name,94,128)
    filmLabels.push(label)
 }
}
function paintTimeline(frameNo){
 let idx=0;while(frameNo>=filmAt[idx+1])idx++
 const tr=shows[idx],span=filmAt[idx+1]-filmAt[idx],fr=frameNo-filmAt[idx]
 const t=fr*(tr.duration-1/24)/(span-1)
 time=tr.start+t
 const splits=filmSplices[idx+1]
 let k=0;while(t>=splits[k+1])k++
 let u=clamp((t-splits[k])/(splits[k+1]-splits[k])),v=.67*u+.33*smooth(u),id=filmCues[idx][k]
 const tight=['gold','bear','lion','flank','rack','piano','drum','lamp','haloRig','roof'].includes(id)
 view=id
 let s=stageFrame()
 // Measured colour, LED changes, reveal, blackout and mechanics follow the entire timebase.
 s.time=frameNo/24*1.38;s.phase*=.093
 let [_,x,y,z,tx,ty,tz,fov]=cameras[id]
 if(id==='sw'){x=-59;y=29;z=79;fov=46}
 if(id==='rack'){y+=s.lift-.5*s.gap;ty+=s.lift-.5*s.gap}
 if(id==='front'&&tr.id===41){ty=17.45;fov=40}
 if(id==='lion'){x=2.4;y=7.44;z=13.4}
 if(id==='flank'){z=6.3;x=13}
 const sign=(idx+k)%2?1:-1
 let arc=sign*(v-.5)*(id==='air'?.45:tight?.119:.159)
 const scale=1+(v-.5)*((idx+3*k)%4<2?-1:1)*(tight?.061:.103)
 const tilt=(tight?.17:2.25)*(v-.5)
 camera.position.set(x-tx,y-ty,z-tz).applyAxisAngle(V(0,1,0),arc).multiplyScalar(scale).add(V(tx,ty+tilt,tz))
 camera.lookAt(tx,ty,tz);camera.fov=fov;camera.updateProjectionMatrix();camera.updateMatrixWorld(true)
 s.view=id
 venue.update(s);updateProps(s);updateLED(s,camera);updateTitle(s);updateLighting(s,camera)
 quad.material.uniforms.lit.value=1;quad.material.uniforms.bloom.value=.86
 renderer.setRenderTarget(buffer);renderer.render(scene,camera)
 renderer.setRenderTarget(null);renderer.render(quad,quadCamera)
 let gx=ink10
 gx.drawImage(renderer.domElement,0,0)
 let alpha=smooth((fr+1)/9)*smooth((Math.min(90,span-2)-fr)/14)
 if(alpha>.001){
   gx.globalAlpha=alpha;gx.fillStyle=projection;gx.fillRect(0,810,1920,270)
   gx.drawImage(filmLabels[idx],0,852+Math.round((1-alpha)*9));gx.globalAlpha=1
 }
 const curtain=1-Math.min(smooth(frameNo/16),smooth((14399-frameNo)/19))
 if(curtain>.001){gx.fillStyle='rgba(0,0,0,'+curtain+')';gx.fillRect(0,0,1920,1080)}
 return locate(time)
}
window.renderChapter=async(i,start,end)=>{
 filmSetup()
 const chunks=[];let fail=null,ids=new Set()
 const enc=new VideoEncoder({output(chunk){let bytes=new Uint8Array(chunk.byteLength);chunk.copyTo(bytes);chunks.push(bytes)},error(e){fail=e}})
 enc.configure({codec:'avc1.64002a',width:1920,height:1080,framerate:24,bitrate:12500000,latencyMode:'realtime',avc:{format:'annexb'}})
 for(let n=start;n<end;n++){
   ids.add(paintTimeline(n))
   let vf=new VideoFrame(filmCanvas,{timestamp:Math.round((n-start)*1e6/24)})
   enc.encode(vf,{keyFrame:(n-start)%48===0});vf.close()
   if(fail)throw fail
   if(enc.encodeQueueSize>=7)await enc.flush()
 }
 await enc.flush();enc.close()
 if(chunks.length!==end-start)throw Error('encoder dropped frames '+chunks.length)
 if(ids.size!==shows[i].cues.length)throw Error('missing cues '+i+' '+ids.size+' expected '+shows[i].cues.length)
 const size=chunks.reduce((a,c)=>a+c.length,0)
 const full=new Uint8Array(size);let at=0
 for(let bytes of chunks){full.set(bytes,at);at+=bytes.length}
 // Transfer in slices. Longest chapter is just over a minute.
 window.payload=full
 return {size,count:chunks.length,cues:ids.size,first:start,end}
}
window.readChunk=(a,b)=>new Promise((ok,bad)=>{
 let r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=bad
 r.readAsDataURL(new Blob([window.payload.subarray(a,b)]))
})

