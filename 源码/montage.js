async function cutFilm(i,len=60){
 document.body.classList.add('minimal');panel('');resize()
 cancelAnimationFrame(raf);setPlay(false);stopReel();stopMotion()
 let song=shows[i],cue=song.cues[featureCue[i]-1],id=featureCam[i]

 let origin=song.start+(featureTimes[i+1]??cue.t+cue.fade)
 cue=song.cues.filter(q=>q.t<=origin-song.start).at(-1)
 if(i===7)id='lion'
 if(i===2)id='south'
 if(i===3){id='sw';origin=song.start+98;cue=song.cues[5]}
 if(i===31){id='ne';origin=song.start+212}
 if(i===39){id='hero';origin=song.start+252;cue=song.cues[10]}
 if(i===40){id='front';origin=song.start+102}
 if(i===5)id='gold'
 if(i===24)id='lamp'
 if(i===29)id='plug'
 if(i===36)id='rack'
 if(i===38)id='bear'
 time=origin
 angle(id,true)
 const {x,y,z}=camera.position.clone()
 const W=renderer.domElement.width,H=renderer.domElement.height
 const canvas=document.createElement('canvas');canvas.width=W;canvas.height=H
 const g=canvas.getContext('2d',{alpha:false})
 let chunks=[],error=null
 const enc=new VideoEncoder({output(chunk){let d=new Uint8Array(chunk.byteLength);chunk.copyTo(d);chunks.push(d)},error(err){error=err}})
 enc.configure({codec:'avc1.64002a',width:W,height:H,framerate:24,bitrate:8200000,latencyMode:'realtime',avc:{format:'annexb'}})
 const shade=g.createLinearGradient(0,H*.69,0,H)
 shade.addColorStop(0,'rgba(0,2,7,0)');shade.addColorStop(.53,'rgba(0,2,7,.47)');shade.addColorStop(1,'rgba(1,3,9,.92)')
 const text=display(song)
 for(let j=0;j<len;j++){
    let f=j/len,shift=f-.5
    let tm=origin+j/24
    time=tm
    const s=stageFrame()
    const arc=shift*(i%2?.096:-.096)
    camera.position.set(x,y,z).sub(controls.target).applyAxisAngle(V(0,1,0),arc).multiplyScalar(1.-shift*.051).add(controls.target)
    camera.lookAt(controls.target);camera.updateMatrixWorld(true)
    venue.update(s);updateProps(s);updateLED(s,camera);updateTitle(s);updateLighting(s,camera)
    renderer.setRenderTarget(buffer);renderer.render(scene,camera)
    renderer.setRenderTarget(null);renderer.render(quad,quadCamera)
    g.drawImage(renderer.domElement,0,0)
    g.fillStyle=shade;g.fillRect(0,0,W,H)
    g.save();g.scale(W/1440,W/1440);let h=H*1440/W
    g.fillStyle='#e4c7a2';g.fillRect(56,h-87,4,43)
    g.fillStyle='#fff';g.font='bold 36px "PingFang SC",sans-serif';g.fillText(text,78,h-54)
    let tw=g.measureText(text).width
    g.font='500 16px "PingFang SC",sans-serif';g.fillStyle='#f0f2f6'
    g.fillText((['rack','lamp','plug','fanbox','hoist','gold','bear','lion'].includes(id)?cameras[id][0]+'    /    舞美特写':cue.name+'    /    '+names[cue.pattern]),106+tw,h-58)
    g.fillStyle='#ebcfad';g.font='bold 16px Menlo';g.fillText(pad(i+1)+' / 41',78,h-104)
    g.font='500 15px "PingFang SC",sans-serif';g.fillStyle='#fff';g.textAlign='right'
    g.save();g.filter='brightness(1.45)';g.drawImage(photoMark,1257,h-159,132,108);g.restore()
    for(let b=0;b<41;b++){
      g.fillStyle=b<=i?'#e3c79e':'#ffffff6b';g.fillRect(1056+b*8,h-45,6,2)
    }
    g.restore()
    if(i===0&&j<10||i===40&&j>=len-15){
      g.fillStyle='rgba(0,0,0,'+(i===0?1-j/10:(j-len+16)/15)+')';g.fillRect(0,0,W,H)
    }
    const vf=new VideoFrame(canvas,{timestamp:Math.round(j*1e6/24)})
    enc.encode(vf,{keyFrame:j===0});vf.close()
    if(error)throw error
    if(enc.encodeQueueSize>4)await enc.flush()
 }
 await enc.flush();enc.close()
 if(chunks.length!==len)throw Error('short read '+chunks.length)
 let result=''
 for(let c of chunks)for(let i=0;i<c.length;i+=20000)result+=String.fromCharCode(...c.subarray(i,i+20000))
 return btoa(result)
}
window.cutFilm=cutFilm
