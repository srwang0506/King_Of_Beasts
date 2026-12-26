"""Fetch this release's optional binary assets from the private project."""
from pathlib import Path
import argparse
import hashlib
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
REPO = "srwang0506/King_Of_Beasts"
VERSION = "v1.0.0"
ASSETS = {
    "blend": ("King-of-Beasts.blend", "Blender/万兽之王_纯舞台.blend"),
    "film": ("King-of-Beasts-10min.mp4", "万兽之王_全场10分钟.mp4"),
    "preview": ("King-of-Beasts-Highlights.mp4", "41段舞美速览.mp4"),
}


def checksum(file):
    result = hashlib.sha256()
    with file.open("rb") as f:
        for part in iter(lambda: f.read(1024 * 1024), b""):
            result.update(part)
    return result.hexdigest()


def restore(key, expected):
    asset, name = ASSETS[key]
    path = ROOT / name
    if path.exists() or path.is_symlink():
        if path.is_file() and checksum(path) == expected[name]:
            print(f"已校验 {name}")
            return
        raise SystemExit(f"原位置有不同版本，已保留。请先将它移到别处再重试。\n{path}")
    if not shutil.which("gh"):
        raise SystemExit("请先安装 GitHub CLI 并运行 gh auth login 登录有仓库权限的账户。")
    path.parent.mkdir(exist_ok=True, parents=True)
    print(f"正在下载 {asset}", flush=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as directory:
        subprocess.run(["gh", "release", "download", VERSION, "--repo", REPO,
                        "--pattern", asset, "--dir", directory], check=True)
        tmp = Path(directory) / asset
        if checksum(tmp) != expected[name]:
            raise SystemExit(f"校验失败，未安装 {asset}")
        if path.exists() or path.is_symlink():
            raise SystemExit(f"原位置已出现文件，中止写入 {path}")
        tmp.rename(path)
    print(f"下载并校验完成 {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="下载并验证 GitHub Release 附件，默认下载全部三项。")
    parser.add_argument("which", choices=[*ASSETS, "all"], nargs="?", default="all")
    options = parser.parse_args()
    manifest = (ROOT / "校验.sha256").read_text(encoding="utf-8").splitlines()
    expected = {line[66:]: line[:64] for line in manifest if line}
    for key in ASSETS if options.which == "all" else [options.which]:
        restore(key, expected)
