#!/bin/bash
# build + check sheet for each named cast member
D=/home/claude/madeira-books/tools/previz/characters
cd /tmp
for n in "$@"; do
  timeout 900 python3 -I $D/char.py $n /home/claude/work/cast/blend/$n.blend > /tmp/build_$n.log 2>&1 || { echo "BUILD FAIL $n"; grep -v EGL /tmp/build_$n.log | tail -5; continue; }

  timeout 900 python3 -I $D/cast_sheet.py /home/claude/work/cast/blend/$n.blend /home/claude/work/cast/${n}_sheet.png ${ENGINE:+--engine $ENGINE} > /tmp/sheet_$n.log 2>&1 && echo "ok $n" || echo "SHEET FAIL $n"
done
