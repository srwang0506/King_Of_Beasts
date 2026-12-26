"""Reduce a single silent 96x54 RGB camera view to lighting observations. No source pictures in the output."""
from pathlib import Path
import json,numpy as np,os,time,sys
from scipy.ndimage import gaussian_filter1d as smooth
root=Path(__file__).resolve().parent
os.chdir(root);store=root/'ingest';result=root/'measured';result.mkdir(exist_ok=True)
show=json.loads((root.parent/'show.json').read_text())
def norm(c):
 return c/np.maximum(np.max(c,-1,keepdims=True),.001)
def clamp(q):return np.clip(q,0.,1.)
def quality(i):
 if i in (6,25,30,37,39,41):return .45
 if i in (7,8,12,13,17,21,22,23,24,26,27,28,29,31,35,36,38):return .7
 return .94
def extract(a):
 # Avoid subtitles/corner watermarks. Accumulate moment and colour per 8x8 cell.
 u=a[:,2:50].astype(np.float32)*(1./255)
 r,g,b=u[...,0],u[...,1],u[...,2]
 m=np.maximum(np.maximum(r,g),b);v=np.minimum(np.minimum(r,g),b)
 l=.54*m+.22*g+.16*r+.08*b
 sat=m-v
 def cells(x):
  return x.reshape(len(u),6,8,12,8).mean(axis=(2,4))
 # Reject warm skin-coloured glints near the centre, retain red concert washes.
 cut=np.where((r>b*1.15)&(r>g*1.045)&(g>b)&(g>r*.5)&(b>r*.29)&(r>.24),.26,1.).astype('f')
 strength=(.027+m)*(.14+sat*3.2)*cut
 spec=cells(l*l)
 base=cells(l)
 flares=cells(l**5)
 chroma=np.stack([cells(c*strength) for c in [r,g,b]],-1)
 return np.concatenate([chroma,base[...,None],spec[...,None],flares[...,None]],axis=-1)
def process(i):
 path=store/('%02d.json'%i);raw=store/('%02d.rgb'%i)
 meta=json.loads(path.read_text())
 f=np.memmap(raw,mode='r',dtype=np.uint8,shape=(meta['frames'],54,96,3))
 obs=np.concatenate([extract(f[k:k+144]) for k in range(0,len(f),144)])
 # Three independent strips. Centre columns are less reliable for lighting colour during close-ups.
 cols=np.array([.55,.94,1,1,.75,.38,.38,.75,1,1,.94,.55],dtype='f')
 def get_color(rows):
  x=obs[:,rows,:,:3]*cols[None,None,:,None]
  col=x.sum((1,2));col=smooth(col,2.,axis=0,mode='nearest')
  neutral=col.mean(-1,keepdims=True)
  color=norm(np.maximum(0.,col-.115*neutral)+.008)
  return color
 up=get_color(slice(0,3)); down=get_color(slice(4,6));mid=get_color(slice(1,5))
 band=obs[...,3];rms=np.sqrt(obs[...,4]);peak=obs[...,5]**.2
 field=clamp(.72*rms+.19*peak+.17*band)
 avg=field.mean((1,2))
 rim=field[:,:,[0,1,10,11]].mean((1,2))
 central=field[:,1:5,3:9].mean((1,2))
 bright=field.max((1,2))
 # Tone-preserving exposure, avoiding division by a moving camera's instantaneous white point.
 energy=avg*.56+rim*.24+.12*bright+.08*central
 power=clamp(1-np.exp(-np.maximum(0.,energy-.012)*4.1))
 led=clamp(1-np.exp(-np.maximum(.0,.72*central+.19*avg+.09*bright-.01)*4.0))
 # A strong central-weighted composition is often a close-up or a moving source. Deweight it.
 conf=quality(i)*np.ones_like(power)
 conf*=1-.53*clamp((central-1.5*rim-.12)*2.4)
 conf*=1-.18*clamp((bright-.7)*4.)
 conf=np.where((avg<.022)&(bright<.092),.87,conf)
 # Lighting pulses are damped over ~3 source frames. Reconstruct 24 Hz from all observations at original speed.
 topo=field[:,:3].mean(axis=1)
 bottom=field[:,3:].mean(axis=1)
 def roll(x):return smooth(x,1.25,axis=0,mode='nearest')
 z=np.hstack((up,down,power[:,None],led[:,None],conf[:,None],mid,topo,bottom))
 fdata=clamp(roll(z))
 rate=meta['fps'];n=meta['length']*24
 at=np.minimum(np.arange(n)*rate/24.,len(z)-1)
 lo,hi=np.floor(at).astype(int),np.ceil(at).astype(int)
 q=(at-lo).astype('f')[:,None]
 at24=(fdata[lo]*(1-q)+fdata[hi]*q)
 encoded=np.uint8(np.rint(255*at24))
 np.savez_compressed(result/('%02d.npz'%i),control=encoded,source=np.uint8(np.rint(255*clamp(z[:,:12]))))
 print('sampled',i,meta['frames'],n,np.round(np.quantile(power,[0,.5,1]),2),flush=True)
def publish(draft=False):
 data=[];log=[];allsource=[]
 for x in show:
  i=x['id'];q=result/('%02d.npz'%i)
  if not q.is_file():
   if not draft:return
   data.append(np.zeros((x['duration']*24,36),dtype='u1'));continue
  with np.load(q) as f:
   data.append(f['control']);allsource.append(f['source'])
  meta=json.loads((store/('%02d.json'%i)).read_text())
  log.append(dict(**meta,targetStart=1+24*x['start'],targetEnd=24*(x['start']+x['duration']),pad=round(x['duration']-meta['frames']/meta['fps'],4)))
 a=np.concatenate(data)
 assert a.shape==(282672,36)
 prefix='demo' if draft else ''
 a[:,:12].copy().tofile(prefix+'meter.bin')
 a[:,12:].copy().tofile(prefix+'field.bin')
 np.concatenate(allsource).tofile(prefix+'source.bin')
 Path(prefix+'index.json').write_text(json.dumps(log,ensure_ascii=False,indent=2))
 print('WROTE',prefix,len(log),sum(x['frames'] for x in log),flush=True)
if __name__=='__main__':
 auto='--watch'in sys.argv
 while True:
  todo=[x['id'] for x in show if (store/('%02d.json'%x['id'])).is_file() and not (result/('%02d.npz'%x['id'])).is_file()]
  for i in todo:process(i)
  if todo:publish(True)
  if len(list(result.glob('??.npz')))==41:publish();break
  if not auto:break
  time.sleep(3)
