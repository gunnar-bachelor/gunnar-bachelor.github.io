#!/usr/bin/env bash
# Generates placeholder images + videos into static/media using ImageMagick and ffmpeg.
# Safe to delete once you have real content.
set -euo pipefail
cd "$(dirname "$0")/.."
IMG=static/media/img; VID=static/media/video
mkdir -p "$IMG" "$VID"

palettes=(
  "#ff7e5f-#feb47b" "#355c7d-#c06c84" "#0f2027-#2c5364" "#f8b195-#6c5b7b"
  "#134e5e-#71b280" "#ee9ca7-#ffdde1" "#1d2b64-#f8cdda" "#ff512f-#dd2476"
  "#2b5876-#4e4376" "#e1eec3-#f05053" "#c9d6ff-#e2e2e2" "#16222a-#3a6073"
  "#d38312-#a83279" "#3a1c71-#ffaf7b" "#00467f-#a5cc82" "#ffd89b-#19547b"
)
sizes=("1600x1000" "1600x1000" "1000x1300" "1600x900" "1200x1200" "1600x1000")
styles=(soft grain swirl paint soft grain)

n=0
for i in $(seq 1 36); do
  f=$(printf "%s/img-%02d.jpg" "$IMG" "$i")
  [[ -f $f ]] && continue
  pal=${palettes[$(( (i-1) % ${#palettes[@]} ))]}
  size=${sizes[$(( (i-1) % ${#sizes[@]} ))]}
  style=${styles[$(( (i*7) % ${#styles[@]} ))]}
  case $style in
    soft)  fx=(-blur 0x18 -modulate 100,135,100) ;;
    grain) fx=(-blur 0x30 -modulate 95,120,100 -attenuate 0.35 +noise Gaussian) ;;
    swirl) fx=(-blur 0x10 -swirl 220 -modulate 100,140,100) ;;
    paint) fx=(-blur 0x4 -paint 7 -modulate 100,125,100) ;;
  esac
  magick -seed "$i" -size "$size" "plasma:$pal" "${fx[@]}" -strip -interlace Plane -quality 80 "$f"
  n=$((n+1))
done
echo "images: $n new"

# Before/after pair for the restoration post
if [[ ! -f $IMG/restore-before.jpg ]]; then
  cp "$IMG/img-06.jpg" "$IMG/restore-after.jpg"
  magick "$IMG/img-06.jpg" -colorspace gray -modulate 105,60 -level 0%,115% -blur 0x1.5 -attenuate 0.9 +noise Gaussian \
    \( -size 1600x1000 radial-gradient:none-'rgba(40,20,0,0.75)' \) -composite -strip -quality 78 "$IMG/restore-before.jpg"
fi

enc=(-c:v libx264 -pix_fmt yuv420p -preset slow -crf 30 -movflags +faststart -an)
mk() { # name, seconds, lavfi-or-input args...
  local name=$1; shift
  [[ -f $VID/$name.mp4 ]] && return
  ffmpeg -loglevel error -y "$@" "${enc[@]}" "$VID/$name.mp4"
  ffmpeg -loglevel error -y -ss 1.5 -i "$VID/$name.mp4" -frames:v 1 -q:v 4 "$VID/$name.jpg"
  echo "video: $name"
}
mk mandelbrot -f lavfi -i "mandelbrot=s=960x540:rate=30:start_scale=3:end_scale=0.0005:inner=mincol" -t 8
mk life -f lavfi -i "life=s=320x180:mold=10:rate=24:ratio=0.12:death_color=#2b1d3a:life_color=#7cf6c8,scale=960:540:flags=neighbor" -t 8
mk cellauto -f lavfi -i "cellauto=s=480x270:rule=110:rate=30:scroll=1:random_fill_ratio=0.5,scale=960:540:flags=neighbor,negate,colorchannelmixer=rr=1:gg=0.85:bb=0.6" -t 8
mk gradients -f lavfi -i "gradients=s=960x540:speed=0.025:n=4:c0=#ff7e5f:c1=#2c5364:c2=#c06c84:c3=#feb47b:type=radial" -t 8
mk sierpinski -f lavfi -i "sierpinski=s=960x540:rate=30:type=carpet:jump=2,hue=H=t/3" -t 8
mk kenburns-a -loop 1 -i "$IMG/img-01.jpg" -vf "scale=3200:-2,zoompan=z='min(zoom+0.0012,1.35)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=240:s=960x600:fps=30" -t 8
mk kenburns-b -loop 1 -i "$IMG/img-16.jpg" -vf "scale=3200:-2,zoompan=z='1.3-0.0012*on':x='on*1.5':y='ih/3-(ih/zoom/2)':d=240:s=960x600:fps=30" -t 8
du -sh static/media
