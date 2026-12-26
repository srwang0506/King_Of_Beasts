# -*- coding: utf-8 -*-
"""在 Blender 后台导入网页中控导出的版本 6 工程。仅写入新副本。"""
import copy
import json
import math
import re
import runpy
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILDER = HERE if (HERE / "build.py").is_file() else HERE.parent / "blend"
DATA = BUILDER.parent
FPS, FRAMES = 24, 282672
RANGES = dict(power=(0,1), rate=(0,1), density=(0,1), lift=(-4,2),
              gap=(0,3), yaw=(0,84), flip=(0,1), lion=(0,1), fade=(0,15))
PATTERNS = "fan cross column halo wave tunnel sweep crown laser arch rain hush".split()
EFFECTS = "none snow petals dust sparks embers mist confetti stars rain".split()
FIELDS = ("a","b","art","pattern","fx",*RANGES,"manualTone")

def require(value, why):
    if not value:
        raise ValueError(why)

def number(value, lo, hi):
    return type(value) in (int,float) and math.isfinite(value) and lo <= value <= hi

def frame(track, cue):
    # 与 sequence.py 的帧号一致。字节数组从第 0 帧开始计数。
    return round(FPS * (track["start"] + cue["t"]))

def convert(project, base, arts):
    require(isinstance(project, dict) and project.get("version")==6,
            "请在网页中控台导出第 6 版工程 JSON。")
    require(project.get("fps",FPS)==FPS and project.get("total",FRAMES)==FRAMES,
            "工程的帧率或全场长度不匹配。")
    shows = copy.deepcopy(project.get("shows",base))
    require(isinstance(shows,list) and len(shows)==len(base)==41,"需要完整的 41 段节目。")
    for i,(tr,src) in enumerate(zip(shows,base),1):
        require(all(tr.get(k)==src[k] for k in ("id","start","duration")),f"第 {i} 段位置或时长不同。")
        require(isinstance(tr.get("cues"),list) and tr["cues"],f"第 {i} 段缺少提示。")
        for k in ("title","design","evidence"):
            tr[k]=src[k]
        for c in tr["cues"]:
            require(number(c.get("t"),0,tr["duration"]),f"第 {i} 段提示时间无效。")
    # 导出的 shows 已含插入项。只补齐精简快照缺少的项目，再按全场索引应用编辑。
    for j,t in project.get("extra",[]):
        require(type(j) is int and 0<=j<41 and number(t,0,shows[j]["duration"]),"新增提示位置无效。")
        tr=shows[j]
        seq=tr["cues"]
        if any(c["t"]==t for c in seq):
            continue
        ix=next((k for k,c in enumerate(seq) if c["t"]>t),len(seq))
        require(ix>0,"新增提示不能早于段首。")
        seq.insert(ix,dict(seq[ix-1],t=t,custom=True,name=f"自编 · {t:.3f} 秒",fade=0))
    items=[(tr,c) for tr in shows for c in tr["cues"]]
    require(len(items)<=2048,"超过网页支持的 2048 条提示。")
    for i,patch in project.get("edits",[]):
        require(type(i) is int and 0<=i<len(items) and isinstance(patch,dict),"提示编辑索引无效。")
        items[i][1].update({k:patch[k] for k in FIELDS if k in patch})
    windows=[]
    last=-1
    for i,(tr,c) in enumerate(items):
        note=f"第 {tr['id']} 段，第 {i+1} 个全场提示"
        a=frame(tr,c)
        require(last<a<(tr["start"]+tr["duration"])*FPS and
                (tr["cues"][0] is not c or c["t"]==0),note+"的帧号重复或超出范围。")
        last=a
        require(c.get("art") in arts and c.get("pattern") in PATTERNS and c.get("fx") in EFFECTS,
                note+"的母屏、灯阵或特效无效。")
        for k in ("a","b"):
            require(isinstance(c.get(k),str) and re.fullmatch("#[0-9a-fA-F]{6}",c[k]),note+"颜色无效。")
        for k,(lo,hi) in RANGES.items():
            require(number(c.get(k),lo,hi),note+"超出范围的参数为 "+k)
        require(type(c.get("manualTone",False)) is bool,note+"手动灯色标记无效。")
        require(isinstance(c.get("name"),str),note+"缺少名称。")
        c.pop("desk",None)
        if c.get("manualTone"):
            b=frame(*items[i+1]) if i+1<len(items) else FRAMES
            windows.append((a,b))
    return shows,windows

def prepare(filename,stage):
    base=json.loads((DATA/"show.json").read_text(encoding="utf-8-sig"))
    project=json.loads(filename.read_text(encoding="utf-8-sig"))
    shows,windows=convert(project,base,{p.stem for p in (DATA/"art").glob("*.jpg")})
    meter=bytearray((DATA/"meter.bin").read_bytes())
    require(len(meter)==FRAMES*12,"原始测光文件长度不匹配。")
    for a,b in windows:
        meter[a*12+8:b*12:12]=bytes(b-a)
    (stage/"meter.bin").write_bytes(meter)
    (stage/"show.json").write_text(json.dumps(shows,ensure_ascii=False),encoding="utf-8")
    for k in ("field.bin","brand.json","branding/ADON-巡演主海报.jpg"):
        (stage/k).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(DATA/k,stage/k)
    shutil.copytree(DATA/"art",stage/"art")
    print(f"41 段，{sum(len(t['cues']) for t in shows)} 条提示，其中 {len(windows)} 条手动灯色。",flush=True)

def main(filename):
    require(filename.is_file(),"找不到要导入的中控 JSON。")
    with tempfile.TemporaryDirectory(dir=HERE,prefix=".中控临时-") as tmp:
        stage=Path(tmp)
        prepare(filename,stage)
        argv=sys.argv
        try:
            sys.argv=[str(BUILDER/"build.py"),"--","--data",str(stage)]
            runpy.run_path(str(BUILDER/"build.py"),run_name="__main__")
        finally:
            sys.argv=argv
        blend=stage/"万兽之王_纯舞台.blend"
        require(blend.is_file() and blend.stat().st_size>0,"构建未生成 Blender 工程。")
        dest=HERE/("万兽之王_中控副本_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".blend")
        require(not dest.exists(),"副本名称冲突，请重新运行。")
        blend.rename(dest)
        print("中控副本已生成\n"+str(dest),flush=True)

if __name__=="__main__":
    argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
    require(len(argv)==1,"请通过“导入中控编排.command”选择导出的 JSON 文件。")
    main(Path(argv[0]).expanduser().resolve())
