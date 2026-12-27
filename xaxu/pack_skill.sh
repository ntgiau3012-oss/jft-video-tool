#!/usr/bin/env bash
# ./pack_skill.sh -> ../output/xkld-nhat.skill (gồm hướng dẫn và toàn bộ bộ dựng phim, logo, số liên hệ)
set -euo pipefail; cd "$(dirname "$0")"; T=$(mktemp -d); mkdir -p "$T/xkld-nhat" ../output
cp -r ../.claude/skills/xkld-nhat/. "$T/xkld-nhat/"; git archive HEAD . 2>/dev/null | (mkdir -p "$T/xkld-nhat/xaxu"; tar -x -C "$T/xkld-nhat/xaxu")
O="$PWD/../output/xkld-nhat.skill"; rm -f "$O"; (cd "$T" && python3 -c "import shutil,sys;shutil.make_archive('g','zip','.','xkld-nhat')"); mv "$T/g.zip" "$O"; ls -la "$O"; rm -r "$T"
