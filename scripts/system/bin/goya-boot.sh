#!/system/bin/sh
# Runs after every start, in the background with the lowest priority.
PATH=/system/bin:/vendor/bin
# goya-early.sh put the processor at full speed for the start; its usual control comes back after 90 seconds
G=/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor
(sleep 90; [ "$(cat $G)" = performance ] && echo schedutil > $G) &
D=/data/zerda; mkdir -p $D; chmod 0771 $D
say() { echo "$(date '+%m-%d %H:%M:%S') $*" >> $D/boot.log; }
[ $(stat -c %s $D/boot.log 2>/dev/null || echo 0) -gt 200000 ] && mv $D/boot.log $D/boot.old
say "start: $(getprop ro.zerda.version) $(getprop ro.product.model) $(uname -r) reason=$(getprop sys.boot.reason)"

# why the last run ended: kept by the kernel in memory that survives a restart
n=0; for f in /sys/fs/pstore/*; do
	[ -f "$f" ] || continue
	n=$((n+1)); cp "$f" "$D/last-$(date +%m%d-%H%M)-${f##*/}"; rm -f "$f"
done
[ $n -gt 0 ] && say "saved $n file(s) of the run before"
ls -t $D/last-* 2>/dev/null | tail -n +25 | while read f; do rm -f "$f"; done

rm -f /data/data/com.zerda.features/files/memd.off    # a pause lasts until a restart
start zerda_memd
start zerda_oc
start zerda_focus
# room for memory that nobody touches (used from the next start on)
F=$D/swap256
for f in $D/swap2g $D/swap2g.new $D/swapfile; do [ -f $f ] && rm -f $f; done
if [ "$(getprop zerda.mem.swap)" = 1 ] && [ ! -f $F ] && [ $(df -k /data | awk 'NR==2{print $4}') -gt 1200000 ]; then
	rm -f $F.new; fallocate -l 268435456 $F.new && chmod 600 $F.new && sync && mv $F.new $F && say "storage file for old memory made"
fi

# Magisk: the start image is already patched. Its program must be an ordinary app, not part of the system.
if [ ! -f /data/adb/magisk/util_functions.sh ] && [ -d /system/etc/zerda/magisk ]; then
	mkdir -p /data/adb/magisk; chmod 700 /data/adb; cp /system/etc/zerda/magisk/* /data/adb/magisk/; chmod 755 /data/adb/magisk /data/adb/magisk/*
	pm path com.topjohnwu.magisk >/dev/null 2>&1 || say "Magisk: $(pm install /system/etc/zerda/Magisk.apk 2>&1 | tail -n 1)"
fi

# keyboard: the AOSP one is the default (Samsung's may be there too, but only by choice). Once: later choices of the person stay.
[ "$(getprop persist.sys.zerda_kb)" = 1 ] || {
	IM=com.android.inputmethod.latin/.LatinIME
	if pm path com.android.inputmethod.latin >/dev/null 2>&1; then
		ime enable $IM >/dev/null 2>&1; ime set $IM >/dev/null 2>&1
		[ "$(settings get secure default_input_method)" = $IM ] && { setprop persist.sys.zerda_kb 1; say "keyboard: AOSP is the default"; } || say "keyboard: could not set the default"
	fi
}
[ "$(getprop persist.sys.zerda_first)" = 1 ] || {
	# animations at half length (Settings > Developer options can change it)
	for k in window_animation_scale transition_animation_scale animator_duration_scale; do settings put global $k 0.5; done
	setprop persist.sys.zerda_first 1
}
# once for every version of the system: its everyday programs were changed or are new
V=$(cat /system/etc/zerda/build 2>/dev/null)
[ "$(cat $D/compiled 2>/dev/null)" = "$V" ] && [ -n "$V" ] || {
	settings put system aod_mode 0   # the lock screen takes its clock from this app; the always-on display stays off
	echo "$V" > $D/compiled; say "first start of build $V"
}
# camera: when the service found none, its two programs are started once more; the reason is kept in camera.log
cams() { dumpsys media.camera 2>/dev/null | grep -i -m1 "number of camera devices" | tr -dc '0-9'; }
n=$(cams); say "cameras: ${n:-no answer}"
if [ "${n:-0}" = 0 ]; then
	{ ls -l /dev/video0 /vendor/lib/hw/camera.*; dmesg | grep -iE "sr200|mmp-camera|ccic|d420a000"; logcat -d | grep -iE "camera|v4l2"; } > $D/camera.log 2>&1
	stop cameraserver; stop vendor.camera-provider-2-4; sleep 2; start vendor.camera-provider-2-4; sleep 3; start cameraserver; sleep 8
	n=$(cams); say "cameras after a new start of the service: ${n:-no answer}"
	{ echo "== second start"; logcat -d -t 1500 | grep -iE "camera|v4l2"; dumpsys media.camera | head -40; } >> $D/camera.log 2>&1
fi
# a data partition from 0.1 still carries the name of the S4
for n in "global device_name" "secure bluetooth_name"; do
	[ "$(settings get $n)" = "Galaxy S4" ] && settings put $n "Galaxy Tab 3 Lite"
done
# sounds that 0.1/0.2 never set (their data partition stays on an update): once, and only where nothing is chosen
[ -f $D/sounds ] || {
	for s in "notification_sound notifications/Skyline.ogg" "ringtone ringtones/Over_the_Horizon.ogg" "alarm_alert alarms/Morning_Glory.ogg"; do
		set -- $s; v=$(settings get system $1); [ "$v" = null ] || [ -z "$v" ] && settings put system $1 file:///system/media/audio/$2
	done
	: > $D/sounds
}
say "memory: quick $(getprop zerda.mem.fast) MB, dense $(getprop zerda.mem.pool) MB, programs $(getprop zerda.mem.apps), reserve $(getprop zerda.mem.reserve) MB, freeze $(getprop zerda.mem.freeze), service $(getprop init.svc.zerda_memd)"
say "swap: $(tail -n +2 /proc/swaps | tr -s ' \t' ' ' | tr '\n' ';')"
