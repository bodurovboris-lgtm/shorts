# finish.sh out.mp4 : joins seg/*.mp4 with mix.wav (cap about 88 MB for 75 s)
cd /home/claude/cz; for f in seg/??.mp4; do echo "file '$PWD/$f'"; done > l.txt
ffmpeg -v error -y -f concat -safe 0 -i l.txt -c copy v.mp4 && ffmpeg -v error -y -i v.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -preset medium -maxrate ${RATE:-9M} -bufsize 18M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart "$1"
ffprobe -v error -show_entries stream=width,height,nb_frames,duration -show_entries format=duration,size -of csv "$1"
