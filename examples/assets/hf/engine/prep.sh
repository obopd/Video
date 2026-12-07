#!/usr/bin/env bash
# Rebuilds clip*.mp4 and vo*f.wav from the Higgsfield downloads (raw*.mp4, vo*.mp3):
# trims the narration's silence, speeds it up 8%, slows each 5 s clip (motion-interpolated) to fit its line,
# and burns in the stroke labels.
set -euo pipefail
cd "$(dirname "$0")"
FB=/usr/share/fonts/opentype/inter/Inter-SemiBold.otf; FL=/usr/share/fonts/opentype/inter/Inter-Light.otf
labels=("" "" "1|INTAKE" "2|COMPRESSION" "3|POWER" "4|EXHAUST" "" "")
for i in 0 1 2 3 4 5 6 7; do
  ffmpeg -loglevel error -y -i vo$i.mp3 -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=1.08" -ar 48000 vo${i}f.wav
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 vo${i}f.wav)
  T=$(python3 -c "print(round($d+0.6,3))"); F=$(python3 -c "print($T/5.0)")
  lab=${labels[$i]}; dt=""
  if [ -n "$lab" ]; then n=${lab%%|*}; w=${lab##*|}
    dt=",drawtext=fontfile=$FL:text='$n':fontcolor=white@0.85:fontsize=64:x=96:y=h-210:alpha='min(1,max(0,(t-0.3)/0.4))',drawbox=x=170:y=ih-200:w=3:h=56:color=white@0.7:t=fill:enable='gte(t,0.3)',drawtext=fontfile=$FB:text='$w':fontcolor=white:fontsize=56:x=196:y=h-200:alpha='min(1,max(0,(t-0.45)/0.4))'"
  fi
  ffmpeg -loglevel error -y -i raw$i.mp4 -vf "setpts=$F*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1920:1080:flags=lanczos$dt" -t $T -an -c:v libx264 -crf 17 -pix_fmt yuv420p clip$i.mp4
done
