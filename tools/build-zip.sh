#!/usr/bin/env bash
# 配布用ZIP（dist/skillsheet-deepdive.zip）を作る。
# ZIPの中身は skillsheet-deepdive/ フォルダ（SKILL.md がその直下）。
set -euo pipefail

cd "$(dirname "$0")/.."
SKILL_DIR=skillsheet-deepdive
OUT=dist/skillsheet-deepdive.zip

test -f "$SKILL_DIR/SKILL.md" || { echo "SKILL.md が見つかりません" >&2; exit 1; }

# description は200文字以内（Claudeのスキルのアップロード条件）
desc=$(sed -n 's/^description: *//p' "$SKILL_DIR/SKILL.md" | head -1)
len=$(printf '%s' "$desc" | python3 -c 'import sys; print(len(sys.stdin.read()))')
if [ "$len" -gt 200 ]; then
  echo "description が ${len} 文字です（200文字以内にしてください）" >&2
  exit 1
fi

mkdir -p dist
rm -f "$OUT"
zip -r -X "$OUT" "$SKILL_DIR" -x '*/__pycache__/*' '*.pyc' '*/.DS_Store' >/dev/null
echo "作成しました: $OUT"
unzip -l "$OUT"
