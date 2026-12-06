# usage: sheet.sh dir out.jpg  (time-sorted contact sheet)
d=$1; o=$2; tmp=$(mktemp -d); i=0
for f in $(ls $d/f_*.jpg | sort -t_ -k2 -g); do cp $f $tmp/$(printf %03d $i).jpg; i=$((i+1)); done
ffmpeg -y -loglevel error -i $tmp/%03d.jpg -vf "scale=270:480,tile=6x$(( (i+5)/6 ))" -frames:v 1 $o; ls $d | sort -t_ -k2 -g | tr '\n' ' '; echo
