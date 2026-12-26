const fs=require('fs'),esbuild=require('esbuild'),path=require('path')
process.chdir(__dirname)
const load=k=>fs.readFileSync(k,'utf8')
const inline=k=>fs.readFileSync(k).toString('base64')
const zip=require('zlib')
const file=k=>fs.readFileSync(k)
const data={logo:JSON.parse(load('../brand.json')).contours,poster:'data:image/jpeg;base64,'+inline('../branding/ADON-巡演主海报.jpg'),index:JSON.parse(load('../index.json')),tracks:zip.gzipSync(Buffer.concat([file('../meter.bin'),file('../field.bin')])).toString('base64'),show:JSON.parse(load('../show.json')),model:JSON.parse(load('models.json')),binary:inline('models.gz'),pics:{}}
for(const name of fs.readdirSync('../art'))if(name.endsWith('.jpg')&&!name.startsWith('.'))data.pics[name.slice(0,-4)]='data:image/jpeg;base64,'+inline('../art/'+name)
let code=esbuild.buildSync({stdin:{contents:"import * as THREE from 'three';import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';\n"+['venue.js','backstage.js','stage.js','lights.js','live.js','desk.js','app.js',...(process.env.MOVIE?['montage.js']:[])].map(load).join('\n'),resolveDir:__dirname},write:false,format:'iife',bundle:true,minify:true,target:'es2020'}).outputFiles[0].text
let html=load('ui.html').replace('/*STYLE*/',()=>load('ui.css')+'\n'+load('desk.css')).replace('/*APP*/',()=>('window.PACK='+JSON.stringify(data)+';\n'+code).replaceAll('</script','<\\/script'))
fs.writeFileSync(process.env.MOVIE?'录制.html':'../舞台控制台.html',html)
console.log('size',html.length,'../art',Object.keys(data.pics).length,'songs',data.show.length)
