# 万兽之王 · King of Beasts

[全场十分钟版](https://github.com/srwang0506/King_Of_Beasts/releases/download/v1.0.0/King-of-Beasts-10min.mp4)　·　[41 段速览](https://github.com/srwang0506/King_Of_Beasts/releases/download/v1.0.0/King-of-Beasts-Highlights.mp4)　·　[Blender 工程](https://github.com/srwang0506/King_Of_Beasts/releases/download/v1.0.0/King-of-Beasts.blend)　·　[时间对照表](十分钟版章节表.tsv)

![四面台预演中控与灯光推杆](预览/01_演出中控台.png)

以薛之谦「万兽之王」巡回演唱会为参考的四面台舞美预演。41 段节目共 3 小时 16 分 18 秒，包含 594 个灯光提示。舞台上没有人物，视频均为静音。

## 先试试中控台

克隆仓库或下载 ZIP 并解压，用开启硬件加速的桌面 Chrome 打开根目录里的 [舞台控制台.html](舞台控制台.html)。这个文件内嵌舞台、灯光和测光数据，可以单独离线使用。

- 按空格播放或暂停。上、下键切换节目，左、右键切换灯光提示。点「从头播放」查看开场。
- 拖动画面绕台，滚轮缩放。点「金狮」「青象」「卧狐」看舞台两端与中央升降台。
- 双击 LED 屏试试分屏，或从「机械」调整环幕和翻板。调整满意后写入提示，再导出 JSON 保存。

[完整操作说明](打开说明.txt) · [全场灯光表](全场灯光表.csv) · [源码与重建说明](源码/重建说明.txt)

| 西端金狮 | 中央卧狐 | 东端青象 |
| --- | --- | --- |
| ![金狮](Blender/02_金狮岩台.png) | ![卧狐](Blender/01_动物世界卧狐.png) | ![青象](Blender/03_青象卷鼻.png) |

## 视频与 Blender

三个大文件放在 [v1.0.0 的附件](https://github.com/srwang0506/King_Of_Beasts/releases/tag/v1.0.0) 中，下载源码 ZIP 时需另取附件。私有仓库需要登录获授权的 GitHub 账户。

| 附件 | 内容 | 下载后在工程内的位置 |
| --- | --- | --- |
| [全场十分钟版](https://github.com/srwang0506/King_Of_Beasts/releases/download/v1.0.0/King-of-Beasts-10min.mp4) | 10:00，1080p，24 fps，41 个可跳转章节 | `万兽之王_全场10分钟.mp4` |
| [舞美速览](https://github.com/srwang0506/King_Of_Beasts/releases/download/v1.0.0/King-of-Beasts-Highlights.mp4) | 1:42.5，每段选取 2.5 秒 | `41段舞美速览.mp4` |
| [Blender 主工程](https://github.com/srwang0506/King_Of_Beasts/releases/download/v1.0.0/King-of-Beasts.blend) | Blender 5.0，27 个机位，内嵌贴图 | `Blender/万兽之王_纯舞台.blend` |

使用 Python 3 和已登录的 GitHub CLI 时，可在仓库根目录运行以下命令。脚本会把附件放回对应位置，逐个校验 SHA-256，保留本地修改过的文件。

```sh
python3 下载附件.py
```

仅需要一项时，在命令后加 `blend`、`film` 或 `preview`。打开 Blender 工程后，按 F12 渲染当前机位。中控台导出的 JSON 可以在 macOS 上用 [导入中控编排.command](Blender/导入中控编排.command) 生成新副本。具体参数见 [中控导入说明](Blender/中控导入说明.txt) 与 [Blender 使用说明](Blender/使用说明.txt)。

## 编排依据

十分钟版根据完整的虚拟舞台时间线重新渲染，原段落时长按约 19.63 倍速等比例压缩，另编排 21 个机位和 124 个镜头。导出时对光色变化、扫光和粒子运动做了平滑处理。[十分钟版导出说明](源码/十分钟版/说明.txt)

本项目用于个人舞美预演。参考了洛阳、杭州等场次的公开影像。部分尺寸、雕塑背面、灯位、屏幕及转场为推定。未包含演唱会原片、音轨、官方灯控文件或屏幕母带。海报及视觉素材的权利归相应权利人。

[素材来源](资料/素材来源.txt) · [字标来源](资料/字标来源.md) · [造型核对](资料/造型核对.md) · [测光方法](资料/测光方法.txt)
