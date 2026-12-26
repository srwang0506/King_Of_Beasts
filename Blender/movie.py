"""Encode a silent master directly from Blender. Only one frame is staged on disk.
The programme table, artwork and mechanisms come from the opened .blend.
"""
import bpy,sys,json,os,shutil,subprocess,hashlib,re,fcntl
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
root=Path(__file__).resolve().parent
trial='--trial' in args
base=root/'_test' if '--mock' in args else root
source=base/'万兽之王_纯舞台.blend'
binpath=Path.home()/'.cache/cv-p10/venv/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v7.1'
encoder=str(binpath) if binpath.exists() else shutil.which('ffmpeg')
if not encoder:raise RuntimeError('未找到 FFmpeg。请检查 movie.py 中的路径。')
fps=24;w,h,ss=(384,192,1) if trial else (1920,960,6)
output=root/'_test'/'电影测试' if trial or '--mock' in args else root/'全场视频'
output.mkdir(parents=True,exist_ok=True)
lock=(output/'.render.lock').open('a')
try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:raise RuntimeError('此目录已有渲染任务正在执行。')
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
sc=bpy.context.scene
cams={int(o.name[:2]):o for o in sc.objects if o.type=='CAMERA'}
show=json.loads(bpy.data.texts['show.json'].as_string())
assert len(cams)==27 and len(show)==41 and sc.frame_end==282672
r=sc.render;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=3
r.fps=fps;r.use_persistent_data=True;sc.cycles.samples=ss
# No compositor handlers and no persisted user settings.
if not trial and '--cpu' not in args:
    try:
        pref=bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type='METAL';pref.refresh_devices()
        if any(d.type=='METAL' for d in pref.devices):
            for d in pref.devices:d.use=(d.type=='METAL')
            sc.cycles.device='GPU'
    except (AttributeError,RuntimeError,TypeError) as fail:print('使用 CPU',fail)
def automatic(s,start,n):
    midpoint=start+.5*n
    cue=next(q for q in reversed(s['cues']) if q['t']<=midpoint)
    i=s['id'];k=start//10
    if i==1 and start in (20,60):return 17 if start==20 else 23
    if i==41 and ((start<18 and start+n>8.8) or start+n>92.6):
        return 12 if start==110 else 1
    if i==28 and k%5 in (1,4):return 18 if k%5==1 else 21
    if i==27 and k%4==1:return 20
    if cue['lion']>.92 and k%3==0 and start>=cue['t']+cue['fade']:
        after=[q for q in s['cues'] if start<q['t']<start+n]
        if all(q['lion']>.92 for q in after):return 6
    if cue['yaw']>=35 and k%3!=0:return 26
    if cue['art']=='白笼' and k%2==0:return 1
    if cue['flip']>.73 and k%4==0:return 16
    pool=[1,12,2,7,13,19,14,10,5,2,9,1,11,12]
    return pool[(3*i+k)%len(pool)]
def plan():
    if trial:return [(5,1+round((show[4]['start']+126)*fps),2,12),(14,1+round((show[13]['start']+164)*fps),2,2)]
    result=[]
    for s in show:
        for t in range(0,s['duration'],10):
            count=min(10,s['duration']-t)
            result.append((s['id'],1+round((s['start']+t)*fps),count*fps,automatic(s,t,count)))
    assert sum(v[2] for v in result)==sc.frame_end
    return result
clips=plan();required_frames=sum(ch[2] for ch in clips)
signature=hashlib.sha256()
with source.open('rb') as reader:
    for batch in iter(lambda:reader.read(1048576),b''):signature.update(batch)
signature.update(json.dumps([w,h,ss,clips]).encode())
runid=signature.hexdigest()[:12]
work=output/('续渲_'+runid)
def count_frames(filename):
    cp=subprocess.run([encoder,'-v','error','-nostats','-progress','pipe:1','-i',str(filename),'-map','0:v:0','-c:v','copy','-f','null','-'],capture_output=True,text=True)
    counts=re.findall(r'^frame=(\d+)',cp.stdout,re.M)
    return int(counts[-1]) if not cp.returncode and counts else -1
def ensure_room(required):
    free=shutil.disk_usage(output).free
    if free<required:
        raise RuntimeError('空间不足，本次已完成的分片会保留。剩余 %.2f GiB，预计至少需要 %.2f GiB。'%(free/2**30,required/2**30))
def sizedump(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def say(*text):print('FILM',*text,flush=True)
def publish():
    name='四帧测试' if trial else '万兽之王_纯舞台_全场'
    final=output/(name+'.mp4')
    receipt=output/(name+'.json')
    if receipt.exists() and json.loads(receipt.read_text())['id']==runid and final.exists() and count_frames(final)==required_frames:
        say('已完成',final);return
    if final.exists():
        final=output/(name+'_'+runid+'.mp4');receipt=final.with_suffix('.json')
        if final.exists():
            if receipt.exists() and json.loads(receipt.read_text())['id']==runid and count_frames(final)==required_frames:
                say('已完成',final);return
            raise RuntimeError('已有同名视频且校验不一致。旧视频已保留。')
    files=[work/f'P{ch[0]:02d}_{ch[1]:06d}.mp4' for ch in clips]
    # At 5.9 Mbit/s one 10-second chunk is at most about 8 MB including VBV.
    # Reserve headroom for metadata and a temporary stream-copy output.
    def maxsize(n):return int(805000*(1.12+n/fps))
    reserve=1024**3 if not trial else 50*1024**2
    journal=work/'已完成.json'
    old=json.loads(journal.read_text()) if journal.exists() else {}
    good={p.name:old[p.name] for p in files if p.is_file() and p.name in old and old[p.name]==sizedump(p)}
    pending=sum(maxsize(ch[2]) for p,ch in zip(files,clips) if p.name not in good)
    actual=sum(p.stat().st_size for p in files if p.name in good)
    say(f'总计 {len(clips)} 段，已有 {len(good)} 段通过续渲检查。')
    ensure_room(2*pending+actual+reserve)
    if '--check' in args:say('磁盘与工程检查通过。');return
    work.mkdir(exist_ok=True)
    frame=work/'current.png'
    partial=work/'pending.mp4'
    for i,(p,(song,start,n,cam)) in enumerate(zip(files,clips),1):
        if p.name in good:continue
        ensure_room(2*pending+actual+reserve)
        say(f'{i}/{len(files)}  P{song:02d}  帧 {start} — {start+n-1}  机位 {cam:02d}')
        sc.camera=cams[cam]
        cmd=[encoder,'-v','error','-y','-f','image2pipe','-framerate',str(fps),'-c:v','png','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-threads','3','-b:v','5400k','-maxrate','5900k','-bufsize','5900k','-pix_fmt','yuv420p','-g','48','-bf','0','-video_track_timescale','24000',str(partial)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
            try:
                for f in range(start,start+n):
                    sc.frame_set(f);r.filepath=str(frame)
                    bpy.ops.render.render(write_still=True)
                    ff.stdin.write(frame.read_bytes())
            finally:ff.stdin.close()
        if ff.returncode or count_frames(partial)!=n:raise RuntimeError('分片校验未通过。再次运行将从该段开始。')
        partial.replace(p);good[p.name]=sizedump(p)
        tmp=journal.with_suffix('.pending')
        tmp.write_text(json.dumps(good),encoding='utf-8');tmp.replace(journal)
        actual+=p.stat().st_size;pending-=maxsize(n)
        if trial and '--part1' in args:
            say('断点测试，第一片完成。');return
    frame.unlink(missing_ok=True)
    ensure_room(actual+reserve)
    index=work/'playlist.ffconcat'
    index.write_text('ffconcat version 1.0\n'+''.join(f"file '{p.name}'\nduration {ch[2]/fps:.9f}\n" for p,ch in zip(files,clips)),encoding='utf-8')
    temp=work/'merged.mp4'
    subprocess.run([encoder,'-v','error','-y','-f','concat','-safe','1','-i',str(index),'-map','0:v:0','-c:v','copy','-an','-movflags','+faststart',str(temp)],check=True)
    n=count_frames(temp)
    if n!=required_frames:raise RuntimeError(f'拼接帧数 {n} 与计划 {required_frames} 不符，已保留分片。')
    temp.replace(final)
    receipt.write_text(json.dumps(dict(id=runid,frames=n,fps=fps,size=[w,h],samples=ss,segments=clips),indent=1),encoding='utf-8')
    # Only delete shards generated by this build, after the published master is verified.
    for p in files:p.unlink()
    journal.unlink();index.unlink()
    if not any(work.iterdir()):work.rmdir()
    say('完整视频已校验',n,'帧',final)
publish()

