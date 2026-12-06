#!/bin/zsh
# Render the Test & Compare thumbnails: ./render.sh [key ...]  (default: all nine) -> out/<key>.jpg and a contact sheet
cd "${0:A:h}"
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
keys=("$@"); (( $#keys )) || keys=(a1 a2 a3 b1 b2 b3 c1 c2 c3)
mkdir -p out
for v in $keys; do
  "$C" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --window-size=1280,720 --virtual-time-budget=4000 --screenshot="$PWD/out/$v.png" "file://$PWD/tests.html?v=$v" >/dev/null 2>&1
  ffmpeg -loglevel error -y -i out/$v.png -q:v 2 out/$v.jpg && rm out/$v.png
done
