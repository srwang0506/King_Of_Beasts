const fs=require('fs');process.chdir(__dirname)
;(async()=>{
const b=await require('playwright').chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--use-angle=metal','--enable-gpu']})
try{
const p=await b.newPage()
let data=await p.evaluate(frag=>{
 const c=document.createElement('canvas');c.width=2048;c.height=452
 let g=c.getContext('webgl2'),r=g.createProgram()
 for(let [type,src] of [[g.VERTEX_SHADER,'#version 300 es\nvoid main(){gl_Position=vec4(gl_VertexID==0?3.:-1.,gl_VertexID==1?3.:-1.,0.,1.);}'],[g.FRAGMENT_SHADER,frag]]){
 let m=g.createShader(type);g.shaderSource(m,src);g.compileShader(m);if(!g.getShaderParameter(m,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(m));g.attachShader(r,m)}
 g.linkProgram(r);g.useProgram(r);g.drawArrays(g.TRIANGLES,0,3)
 return c.toDataURL('image/jpeg',.965)
},fs.readFileSync('vortex.glsl','utf8'))
fs.writeFileSync('漩涡.jpg',Buffer.from(data.split(',')[1],'base64'))
}finally{await b.close()}
})()
