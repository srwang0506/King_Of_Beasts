"""Assemble 41 H.264 streams at 24/1. Require exact timing, coverage and chapters."""
from pathlib import Path
import json,os,re,shutil,subprocess as sp
base=Path(__file__).resolve().parent
ff=os.environ.get('FF','ffmpeg')
name='万兽之王_全场10分钟.mp4'
dest=base/name
tmp=base/'assembly.partial.mp4'
meta=base/'chapters'/'chapters.ffmetadata'
qadir=base/'qa'
def chapters(text):
    result=[]
    for block in text.split('[CHAPTER]')[1:]:
        d=dict(line.split('=',1) for line in block.strip().splitlines() if '=' in line)
        factor=24/int(d['TIMEBASE'].split('/')[1])
        result.append((int(d['START'])*factor,int(d['END'])*factor,d['title']))
    return result
def verify(file):
    md=sp.run([ff,'-nostdin','-hide_banner','-i',str(file),'-f','ffmetadata','-'],capture_output=True,text=True,check=True)
    assert 'Duration: 00:10:00.00' in md.stderr and '24 fps' in md.stderr and 'Audio:' not in md.stderr
    ch=chapters(md.stdout)
    assert ch==chapters(meta.read_text()) and len(ch)==41
    pkt=sp.check_output([ff,'-nostdin','-v','error','-xerror','-i',str(file),'-map','0:v:0','-c:v','copy','-hash','adler32','-f','framehash','-'],text=True)
    assert '#tb 0: 1/12288' in pkt and '#dimensions 0: 1920x1080' in pkt
    rows=[line for line in pkt.splitlines() if line and not line.startswith('#')]
    assert len(rows)==14400
    for n,line in enumerate(rows):
        stream,dts,pts,dur,size,ck=line.split(',')
        assert int(dts)==int(pts)==n*512 and int(dur)==512 and int(size)>0,n
    print('MP4 readback ok:',len(rows),'frames,',len(ch),'chapters, 00:10:00.00, H.264 1920x1080, silent.',flush=True)

if __name__=='__main__':
    paths=[]
    total=events=0
    names=chapters(meta.read_text())
    assert len(names)==41
    for n,(a,b,label) in enumerate(names,1):
        path=base/'shots'/f'{n:02d}.h264'
        info=json.loads(path.with_suffix('.json').read_text())
        assert info['size']==path.stat().st_size and info['first']==a==total and info['end']==b and b-a==info['count'],n
        if qadir.is_dir():
            q=json.loads((qadir/f'{n:02d}.json').read_text())
            assert q['size']==info['size'] and q['n']==info['count'],n
            assert not any(6<=total+x<14394 for x in q['black']), (n,q['black'])
            assert len(q['still'])<4,(n,q['still'])
        paths.append(path)
        events+=info['cues']
        total+=info['count']
    assert total==14400 and events==594
    print('Checked source:',total,'frames,',events,'cues',flush=True)
    cmd=[ff,'-v','warning','-nostdin','-xerror','-f','h264','-r','24','-i','pipe:0','-f','ffmetadata','-i',str(meta),'-map','0:v:0','-map_chapters','1','-map_metadata','1','-c:v','copy','-an','-bsf:v','setts=pts=N:dts=N:duration=1','-video_track_timescale','12288','-movie_timescale','24000','-metadata','title=万兽之王 · 四面台全场舞美｜十分钟版','-metadata','comment=虚拟舞台预演｜41 段｜全场 03:16:18 按比例压缩至 10:00｜灯光动态经平滑处理｜无人、静音','-movflags','+faststart','-y',str(tmp)]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for path in paths:
            with path.open('rb') as f:
                shutil.copyfileobj(f,proc.stdin,1024**2)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('ffmpeg failed')
    verify(tmp)
    tmp.replace(dest)
    print(dest,dest.stat().st_size,flush=True)

