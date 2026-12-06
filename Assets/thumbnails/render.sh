#!/bin/zsh
# Render collage thumbnails: ./render.sh [key ...]  (default: all)
cd "${0:A:h}"
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
keys=("$@"); (( $#keys )) || keys=(evolution brain plato math)
for v in $keys; do
  "$C" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --window-size=1280,720 --virtual-time-budget=4000 --screenshot="$PWD/$v.png" "file://$PWD/collage.html?v=$v" >/dev/null 2>&1
  ffmpeg -loglevel error -y -i $v.png -q:v 2 $v.jpg
done
