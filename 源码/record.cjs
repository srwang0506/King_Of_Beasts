const fs=require('fs'),path=require('path'),{chromium}=require('playwright')
;(async()=>{
const dir=process.env.PACKDIR||'.'
const browser=await chromium.launch({executablePath:process.env.FAST?"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome":require('child_process').execSync('ls -1d $HOME/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-mac-arm64/chrome-headless-shell | tail -1').toString().trim(),args:process.env.FAST?['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist']:['--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
const page=await browser.newPage({viewport:{width:+process.env.W||1360,height:+process.env.H||800},acceptDownloads:true})
page.on('console',m=>console.log('console',m.text().slice(0,700)));page.on('pageerror',e=>console.log('error',e))
page.setDefaultTimeout(90000)
await page.goto(require('url').pathToFileURL(path.resolve(dir,'录制.html')).href)
await page.waitForSelector('#loader',{state:'hidden'});console.log(await page.evaluate(()=>{let gl=document.querySelector('canvas').getContext('webgl2');return gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}))
let sleep=async(t)=>page.waitForTimeout(t)
let click=async q=>page.evaluate(q=>document.querySelector(q).click(),q)
let snap=async(name,ms=90)=>{await sleep(ms);await page.screenshot({path:name+'.png'});console.log('saved',name,await page.locator('#label').innerText())}
let song=async n=>{await click('#list');await click('[data-n="'+(n-1)+'"]')}
let cue=async n=>click('[data-cue="'+(n-1)+'"]')
let cam=async c=>click('[data-cam="'+c+'"]')
let download=async(id,fn)=>{const [file]=await Promise.all([page.waitForEvent('download'),click(id)]);await file.saveAs(fn);console.log('saved',file.suggestedFilename(),fs.statSync(fn).size)}
await page.evaluate(()=>document.querySelector('#tip').classList.remove('show'))
let kind=process.argv[2]||'first'
if(kind==='first'){
 await snap('shot')
 await click('#control')
 await snap('drawer')
 await click('#control')
 await song(14);await cue(11);await snap('cage')
 await song(22);await cue(8);await cam('south');await snap('snow',1050)
 await song(5);await cue(6);await cam('lion');await snap('lift')
}
else await eval('(async()=>{'+fs.readFileSync(kind,'utf8')+'})()')
} finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
