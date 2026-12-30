#!/bin/bash
# goya-vp9.sh check | off | on   (check: while a video is playing; off: hide the software VP9 decoder; on: put it back)
case "$1" in check|off|on) ;; *) echo "usage: bash goya-vp9.sh check|off|on"; exit 1;; esac
t=$(mktemp) || exit 1
cat > "$t" <<'DEV'
F=/system/vendor/etc/media_codecs_google_video.xml
B=/data/zerda/media_codecs_google_video.xml.bak
irq() { grep -iE 'coda|vpu|cnm' /proc/interrupts | awk '{print $2+$3}'; }
case "$1" in
check)
    echo "== program on screen"; dumpsys activity activities | grep -m1 mResumedActivity
    echo "== video chip interrupts, 10 seconds apart"; irq; sleep 10; irq
    echo "== codecs"; logcat -d | grep -iE 'OMX\.(marvell|google)\.[a-z0-9]*\.?(video|avc|h264|vp8|vp9)|OMX\.(marvell|google)\.video|vp9|video/avc' | tail -n 25
    echo "== processor"; top -n 1 -b -m 6 ;;
off)
    [ -f $B ] || cp $F $B || exit 1
    sed '/<MediaCodec name="OMX.google.vp9.decoder"/,/<\/MediaCodec>/d' $B > /data/local/tmp/codecs.xml
    a=$(grep -c '<MediaCodec ' $B); b=$(grep -c '<MediaCodec ' /data/local/tmp/codecs.xml)
    [ $((a - b)) = 1 ] || { echo "STOP: the file is not as expected ($a/$b); nothing changed"; exit 1; }
    mount -o remount,rw / && cat /data/local/tmp/codecs.xml > $F && echo "OK: VP9 off. Reboot now."
    mount -o remount,ro / ;;
on)
    [ -f $B ] || { echo "no saved copy; nothing changed"; exit 1; }
    mount -o remount,rw / && cat $B > $F && echo "OK: VP9 back. Reboot now."
    mount -o remount,ro / ;;
esac
DEV
adb push "$t" /data/local/tmp/goya-vp9-dev.sh >/dev/null && adb shell "su -c 'sh /data/local/tmp/goya-vp9-dev.sh $1'"
rm -f "$t"
