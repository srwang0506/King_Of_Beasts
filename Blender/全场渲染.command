#!/bin/zsh
# 双击运行。控制脚本始终从上次已验证的片段继续。
cd "$(dirname "$0")" || exit 1
blender='/Applications/Blender.app/Contents/MacOS/Blender'
printf '%s\n' '万兽之王  /  纯舞美  ·  41 段静音全场' \
  '1920 × 960，24 帧，H.264，约 5.4 Mbps。输出位于本文件旁的“全场视频”。' \
  '本任务需要长时间计算。按 Ctrl+C 暂停，双击本文件可从上一个完整片段继续。' \
  '程序会检查磁盘余量，在完整视频校验成功后清理临时分片。'
if [[ ! -x "$blender" ]]; then
    printf '%s\n' '找不到 /Applications/Blender.app，请检查安装路径。'
    exit 1
fi
"$blender" -b --factory-startup --python-exit-code 1 -P "$PWD/movie.py" -- "$@"
result=$?
if [[ $result != 0 ]]; then
    printf '%s\n' '任务中止。已验证的分片均保留，可双击继续。'
fi
exit $result

