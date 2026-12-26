const fs=require('fs'),esbuild=require('esbuild'),path=require('path')
process.chdir(path.join(__dirname,'..'))
const load=k=>fs.readFileSync(k,'utf8')
const inline=k=>fs.readFileSync(k).toString('base64')
const zip=require('zlib')
const file=k=>fs.readFileSync(k)
const data={logo:JSON.parse(load('../brand.json')).contours,poster:'data:image/jpeg;base64,'+inline('../branding/ADON-巡演主海报.jpg'),index:JSON.parse(load('../index.json')),tracks:zip.gzipSync(Buffer.concat([file('../meter.bin'),file('../field.bin')])).toString('base64'),show:JSON.parse(load('../show.json')),model:JSON.parse(load('models.json')),binary:inline('models.gz'),pics:{}}
for(const name of fs.readdirSync('../art'))if(name.endsWith('.jpg')&&!name.startsWith('.'))data.pics[name.slice(0,-4)]='data:image/jpeg;base64,'+inline('../art/'+name)
let code=esbuild.buildSync({stdin:{contents:"import * as THREE from 'three';import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';\n"+['venue.js','backstage.js','stage.js','lights.js','live.js','desk.js','app.js','十分钟版/cut.js'].map(load).join('\n'),resolveDir:__dirname},write:false,format:'iife',bundle:true,minify:true,target:'es2020'}).outputFiles[0].text
let html=load('ui.html').replace('/*STYLE*/',()=>load('ui.css')+'\n'+load('desk.css')).replace('/*APP*/',()=>('window.PACK='+JSON.stringify(data)+';\n'+code).replaceAll('</script','<\\/script'))
fs.writeFileSync('十分钟版/film.html',html)
console.log('size',html.length,'../art',Object.keys(data.pics).length,'songs',data.show.length)

const {chromium}=require('playwright')
const {execFileSync}=require('child_process')
const {pathToFileURL}=require('url')
fs.mkdirSync('十分钟版/shots',{recursive:true})
require('./chapters/chapters.cjs')
;(async()=>{
 const browser=await chromium.launch({
  executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist']})
 try{
  const page=await browser.newPage({viewport:{width:1920,height:1080}})
  page.on('pageerror',error=>console.error(error))
  await page.goto(pathToFileURL(path.resolve('十分钟版/film.html')).href)
  await page.waitForSelector('#loader',{state:'hidden',timeout:90000})
  await page.evaluate(()=>document.querySelector('#tip').classList.remove('show'))
const show=JSON.parse(fs.readFileSync('../show.json','utf8'))
const boundaries=[...show.map(s=>Math.round(s.start*14400/11778)),14400]
for(let i=+(process.env.FIRST||1)-1; i<(+process.env.LAST||41);i++){
 const dest='十分钟版/shots/'+String(i+1).padStart(2,'0')
 if(fs.existsSync(dest+'.h264')&&fs.existsSync(dest+'.json')&&JSON.parse(fs.readFileSync(dest+'.json')).size===fs.statSync(dest+'.h264').size)continue
 const began=Date.now(),start=boundaries[i],end=boundaries[i+1]
 const m=await page.evaluate(([i,s,e])=>window.renderChapter(i,s,e),[i,start,end])
 if(m.count!==end-start||m.cues!==show[i].cues.length)throw Error(i)
 const fd=fs.openSync(dest+'.part','w')
 try{for(let a=0;a<m.size;a+=1<<21){
   const bytes=await page.evaluate(a=>window.readChunk(a,a+(1<<21)),a)
   fs.writeSync(fd,Buffer.from(bytes,'base64'))
 }}finally{fs.closeSync(fd)}
 if(fs.statSync(dest+'.part').size!==m.size)throw Error('size')
 fs.renameSync(dest+'.part',dest+'.h264')
 fs.writeFileSync(dest+'.json',JSON.stringify(m))
 await page.evaluate(()=>window.payload=null)
 console.log('done',i+1,show[i].title,m.end,m.cues,m.size,((Date.now()-began)/1e3).toFixed(1),new Date().toISOString())
}

 } finally { await browser.close() }
 execFileSync('python3',['十分钟版/assemble.py'],{stdio:'inherit'})
})().catch(error=>{console.error(error);process.exitCode=1})
