#!/bin/zsh
# Turn the Unity intro/outro frames (Renders/frames_<stamp>/f_####.png, 12 fps) into Renders/cinematic_<stamp>.mp4
D=/Users/sy/dev/BGMaster-run3/ArtSource/CartoonSubway/Renders
F=${1:-$(ls -dt $D/frames_* | head -1)}
S=${F##*/frames_}
ffmpeg -y -loglevel error -framerate 12 -i $F/f_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 20 $D/cinematic_$S.mp4 && echo $D/cinematic_$S.mp4
