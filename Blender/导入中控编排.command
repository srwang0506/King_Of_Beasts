#!/bin/zsh
set -u
here="${0:A:h}"
blender="${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [[ ! -x "$blender" ]]; then
  print -u2 '未找到 Blender。请检查 /Applications/Blender.app 或指定 BLENDER_BIN 路径。'
  exit 1
fi
if (( $# > 0 )); then
  project="$1"
else
  project=$(/usr/bin/osascript -e 'POSIX path of (choose file with prompt "选择网页中控台导出的第 6 版 JSON 工程" of type {"public.json", "json"})') || exit 0
fi
print '将新建带时间戳的 Blender 副本。手动保持和场景记忆需先写入提示。'
"$blender" --background --factory-startup --python-exit-code 1 --python "$here/import_show.py" -- "$project"
result=$?
if (( result != 0 )); then
  print -u2 '导入失败。原工程已保留，请检查终端内的错误信息。'
fi
exit "$result"
