#!/bin/sh
# Copies the game into one self-contained folder (nothing from ../ravine), for putting online somewhere else: share.sh <folder>
set -e; cd "$(dirname "$0")/.."; mkdir -p "$1/lib" "$1/tex"
cp ../ravine/lib/three.module.min.js ../ravine/lib/GLTFLoader.js ../ravine/lib/BufferGeometryUtils.js ../ravine/lib/three-mesh-bvh.js lib/* "$1/lib/"; cp tex/* "$1/tex/"; cp city.glb props.glb city.json "$1/"
sed 's#\.\./ravine/lib/#./lib/#g; s#^<title>Earth</title>#<title>Earth</title><meta name="claude:search" content="A 3D game: turn a globe of Earth, then land and walk, run or fly around the real streets of Easterhouse, Glasgow, by day, sunset or night. Works by touch on a phone, with a keyboard, or in a VR headset. Similar to Google Earth VR or an open world walking game.">#' index.html > "$1/index.html"
