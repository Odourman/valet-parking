set -eu
ffmpeg -v error -f rawvideo -pix_fmt bgra -s 160x228 -r 60 -i bright1/pixels -f f32le -ar 48000 -ac 2 -i bright1/pcm -vf 'scale=960:720:flags=neighbor,setsar=1,format=yuv420p' -c:v libx264 -threads 4 -crf 13 -preset veryfast -c:a aac -b:a 192k -movflags faststart -y evidence/FALSE_SIGNAL_RC1_60HZ.mp4
ffmpeg -v error -f rawvideo -pix_fmt bgra -s 160x228 -r 60 -i bright1/pixels -f rawvideo -pix_fmt bgra -s 160x228 -r 60 -i reduced5/pixels -filter_complex 'hstack,scale=1280:480:flags=neighbor,setsar=1,format=yuv420p' -frames:v 2480 -c:v libx264 -threads 4 -crf 13 -preset veryfast -movflags faststart -y evidence/FALSE_SIGNAL_OPTIC_CALM.mp4
for f in evidence/*.mp4; do ffprobe -v error -show_entries stream=codec_name,avg_frame_rate,duration,nb_frames,width,height "$f"; done
