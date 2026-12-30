#!/bin/bash
# Test: lower render resolution with the SAME UI size (dp unchanged), no ROM change.
# Uses the system's own "wm size" + "wm density" for a few seconds, then resets.
# Usage: bash goya-res.sh [percent=50] [seconds=40] [gl]
#   gl = also make SurfaceFlinger compose with the GPU (smoother upscaling, may cost some GPU)
# If anything goes wrong, undo by hand:  adb shell wm size reset; adb shell wm density reset
P=${1:-50}; S=${2:-40}; GL=${3:-}
case $P in ''|*[!0-9]*) echo "percent must be a number 25-100"; exit 1;; esac
[ "$P" -ge 25 ] && [ "$P" -le 100 ] || { echo "percent must be 25-100"; exit 1; }
adb get-state >/dev/null 2>&1 || { echo "no tablet over adb"; exit 1; }
echo "Undo by hand if needed:  adb shell wm size reset; adb shell wm density reset"
reset() { [ "$GL" = gl ] && adb shell service call SurfaceFlinger 1008 i32 0 >/dev/null 2>&1; adb shell wm size reset >/dev/null 2>&1; adb shell wm density reset >/dev/null 2>&1; echo "reset done"; }
trap reset EXIT INT TERM
SZ=$(adb shell wm size | tr -d '\r' | sed -n 's/^Physical size: //p')
DN=$(adb shell wm density | tr -d '\r' | sed -n 's/^Physical density: //p')
W=${SZ%x*}; H=${SZ#*x}
[ -n "$W" ] && [ -n "$H" ] && [ -n "$DN" ] || { echo "could not read size/density: '$SZ' '$DN'"; exit 1; }
NW=$((W*P/100)); NH=$((H*P/100)); ND=$((DN*P/100))
echo "physical ${W}x${H} at ${DN} dpi  ->  ${NW}x${NH} at ${ND} dpi ($P%)"
adb shell wm size ${NW}x${NH}
adb shell wm density $ND
[ "$GL" = gl ] && { adb shell service call SurfaceFlinger 1008 i32 1 >/dev/null 2>&1; echo "GPU composition ON for this test"; }
sleep 3
echo "--- composition (HWC or GLES) as SurfaceFlinger reports it"
adb shell dumpsys SurfaceFlinger 2>/dev/null | tr -d '\r' | grep -iE 'Composition type|GLES|HWC  *.*(Device|Client)|type.*(Device|Client)|Display.*scal|Layer.*filter' | head -14
echo "--- what the system says now"
adb shell wm size | tr -d '\r'
adb shell wm density | tr -d '\r'
echo "--- screen: does the UI look the same size (just softer)? Open YouTube or a game now."
echo "--- $S seconds, then it resets by itself"
for i in $(seq 1 $S); do sleep 1; done
echo "--- load while lowered (last 1 s of top)"
adb shell top -n 1 -m 5 2>/dev/null | tr -d '\r' | head -12
