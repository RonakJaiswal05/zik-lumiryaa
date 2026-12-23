#!/bin/bash
# Checks a finished film in motion.  bash check_film.sh <product> <desk|phone> <folder for the pictures>
# Prints for both backgrounds: format, evenness of the movement (raw frames and film), background, loop seam.
K="$(cd "$(dirname "$0")/../nightcream_film" && pwd)"; P=$1; F=$2; O=$3; mkdir -p "$O"; cd "$O" || exit 1
Y="signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-"; num(){ grep -o "YAVG=.*" | cut -d= -f2; }
jump='NR>1&&!(skip&&(NR%25==0||NR%25==1)){v=$1;if(n++){d=v-p;if(d<0)d=-d;if(d>j){j=d;at=NR}}p=v;if(min==""||v<min)min=v;if(v>max)max=v}END{printf "%s: %.2f to %.2f, biggest jump %.2f at %d\n",t,min,max,j,at}'
raw(){ ffmpeg -v error -framerate 25 -start_number $1 -i "$K/out/$P/$F/f_%04d.png" -frames:v $2 -vf "scale=iw/2:-1:flags=area,format=rgba,premultiply=inplace=1,format=gray,tblend=all_mode=difference,$Y" -f null - | num | awk -v t="raw frames from $1" "$jump"; }
one(){ f="$K/out/site/lumiryaa_${P}_$F$1.mp4"; echo "== $(basename $f) $(stat -c %s "$f")"
  ffprobe -v error -select_streams v -show_entries stream=codec_name,width,height,pix_fmt,color_space,r_frame_rate,duration,nb_frames -of csv=p=0 "$f"
  ffmpeg -v error -i "$f" -vf "format=gray,tblend=all_mode=difference,$Y" -f null - | num | awk -v t="film (keyframes left out)" -v skip=1 "$jump"
  ffmpeg -v error -i "$f" -vf "crop=200:200:60:60,format=gray,$Y" -f null - | num | awk '{if(m==""||$1<m)m=$1;if($1>x)x=$1}END{printf "background %.2f to %.2f\n",m,x}'
  echo "last to first frame $(ffmpeg -v error -i "$f" -i "$f" -filter_complex "[0]select='eq(n,199)',setpts=0,format=gray[a];[1]select='eq(n,0)',setpts=0,format=gray[b];[a][b]blend=all_mode=difference,$Y" -frames:v 1 -f null - | num)"
  ffmpeg -v error -y -i "$f" -vf "select='eq(n,0)+eq(n,13)+eq(n,25)+eq(n,50)+eq(n,125)+eq(n,150)+eq(n,188)',${CROP:-crop=700:1000:610:60},scale=400:-1,tile=7x1" -frames:v 1 "${P}_$F${1}_sheet.png"; }
raw 0 51 > r1.txt & raw 150 50 > r2.txt & one "" > r3.txt & one _banner > r4.txt & wait; cat r1.txt r2.txt r3.txt r4.txt
