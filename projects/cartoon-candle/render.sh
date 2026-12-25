#!/usr/bin/env bash
# Render 30s cartoon-candle @ 1920x1080 24fps (EEVEE). Run when the machine is idle.
cd "$(dirname "$0")"
mkdir -p render
blender --background cartoon.blend -o render/frame_#### -F PNG -a
ffmpeg -y -framerate 24 -i render/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 cartoon.mp4
echo "DONE -> cartoon.mp4"
