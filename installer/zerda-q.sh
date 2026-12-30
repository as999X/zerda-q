#!/sbin/sh
# Zerda-Q (One UI 2.0, Android 10) for SM-T110/T111: the work behind the touch installer.
# steps: probe check system programs data start - each writes STEP.prop (status, message). Log: /tmp/zq/install.log
# Copyright (c) 2026 as999 (github.com/as999X)
W=${GW:-/tmp/zq}; B=$W/busybox; LOG=$W/install.log; STEP=$1; P=$W/$STEP.prop
K=${Z_KDEV:-/dev/block/mmcblk0p10}; S=${Z_SDEV:-/dev/block/mmcblk0p15}; U=${Z_UDEV:-/dev/block/mmcblk0p16}; CA=${Z_CDEV:-/dev/block/mmcblk0p14}
CARD=${Z_CARD:-/dev/block/mmcblk1p1}; DATA=${Z_DATA:-/data}; M=$W/sys
CH=/tmp/aroma/choice; [ -f $W/choice ] && CH=$W/choice; [ -z "$Z_CH" ] || CH=$Z_CH
[ "$STEP" = probe ] && { P=${Z_CH:+$W}; P=${P:-/tmp/aroma}/probe.prop; mkdir -p ${P%/*}; }
say() { echo "$*" >> $LOG; }
end() { say "$STEP $1: $2"; sync; printf 'status=%s\nmessage=%s\n' "$1" "$2" > $P; exit 0; }
sum() { $B sha1sum | $B cut -d' ' -f1; }
drop() { sync; echo 3 > /proc/sys/vm/drop_caches 2>/dev/null; }
at() { # DEVICE: where it is mounted, found by its number: the recovery may have mounted it under another name
	local n; n=$($B cat /sys/class/block/$($B basename $1)/dev 2>/dev/null); if [ -n "$n" ]; then $B awk -v n=$n '$3==n{print $5}' /proc/self/mountinfo; else $B grep "^$1 " /proc/mounts | $B cut -d' ' -f2; fi; }
free() { # DEVICE: unmounts it everywhere
	local k=0 m; while [ -n "$(at $1)" ] && [ $k -lt 8 ]; do for m in $(at $1 | $B sort -r); do umount $m 2>/dev/null || $B umount $m 2>/dev/null; done; k=$((k+1)); [ -z "$(at $1)" ] || sleep 1; done; [ -z "$(at $1)" ]; }
c() { v=$($B sed -n "s/^$1=//p" $CH 2>/dev/null | $B head -n 1); echo "${v:-$2}"; }
f2fs() { [ "$($B dd if=$U bs=1024 skip=1 count=1 2>/dev/null | $B od -A n -t x1 -N 4 | $B tr -d ' \n')" = 1020f5f2 ]; }
device() { [ -n "$Z_TEST" ] && return 0; $B tr '\0' '\n' < /proc/device-tree/compatible 2>/dev/null | $B grep -q '^samsung,goyawifi$' && return 0
	for p in ro.product.device ro.build.product ro.bootloader; do case "$(getprop $p 2>/dev/null)" in goyawifi|goya3g|T110*|T111*) return 0;; esac; done; return 1; }
sysmount() { free $S; mkdir -p $M; $B mount -t ext4 -o $1 $S $M 2>> $LOG || mount -t ext4 -o $1 $S $M 2>> $LOG; }
MODE=$(c MODE clean); ZIP=$(cat $W/zip 2>/dev/null)
case $STEP in
probe)
	{ device && echo device=yes || echo device=no
	  now=; if sysmount ro; then now=$($B sed -n 's/^ro.zerda.version=//p;s/^ro.build.display.id=//p' $M/system/build.prop $M/build.prop 2>/dev/null | $B tail -n 1); $B umount $M 2>/dev/null; fi
	  echo "now=${now:-unknown}"; case "$now" in zerda-q*|Zerda-Q*) echo update=yes;; *) echo update=no;; esac
	  f2fs && echo files=kept || echo files=erased; echo status=OK; } > $P;;
check)
	device || end FAIL "This is not a Galaxy Tab 3 Lite SM-T110/T111. Nothing was written."
	for x in "$K KERNEL KERNEL" "$S SYSTEM SYSTEM" "$U USER USERDATA"; do set -- $x; n=$($B sed -n 's/^PARTNAME=//p' /sys/class/block/$($B basename $1)/uevent 2>/dev/null); [ -z "$n" ] || [ "$n" = "$2" ] || [ "$n" = "$3" ] || end FAIL "$1 is $n, not $2. Nothing was written."; done
	# this ROM does not install or keep a start menu: with one in KERNEL the tablet would start an old Android kernel
	[ "$($B dd if=$K bs=4096 skip=255 count=1 2>/dev/null | $B tr -d '\000' | $B head -n 1)" = '#goyaboot 1' ] && end FAIL "A start menu (goyaboot) is in KERNEL and this ROM does not keep it. In TWRP restore Android's own KERNEL (your backup), then install again. Nothing was written."
	[ -r "$ZIP" ] || end FAIL "Cannot find the zip file. Nothing was written."
	. $W/info
	[ "$($B tail -c +$((OFFSET + 1)) "$ZIP" | $B head -c $LENGTH | sum)" = $PACKED ] || end FAIL "The zip is damaged, copy it again. Nothing was written."
	for b in plain root; do eval s=\$BOOT_$b; [ "$(sum < $W/boot-$b.img)" = "$s" ] || end FAIL "The start image in the zip is damaged. Nothing was written."; done
	s=$($B cat /sys/class/block/$($B basename $S)/size 2>/dev/null); [ -n "$Z_TEST" ] || [ $((${s:-0} / 2048)) -ge $((RAW / 1048576)) ] || end FAIL "SYSTEM is too small. Nothing was written."
	if [ $MODE = clean ] && ! f2fs; then
		$W/mkfs.f2fs -V > /dev/null 2>&1; [ $? -lt 126 ] || end FAIL "The F2FS program does not run. Nothing was written."
		case "$ZIP" in $DATA/*|/sdcard/*|/data/*) end FAIL "Internal storage must be formatted, but this zip is on it. Copy it to the memory card. Nothing was written.";; esac
	fi
	end OK "The zip is complete.";;
system)
	. $W/info; free $S || end FAIL "SYSTEM is in use. Restart TWRP and try again. Nothing was written."
	say "zip at $ZIP, mode $MODE"
	$B tail -c +$((OFFSET + 1)) "$ZIP" | $B head -c $LENGTH | $B xzcat | $B dd of=$S bs=1048576 conv=notrunc 2>> $LOG; drop
	[ "$($B head -c $RAW $S | sum)" = $SHA ] || end FAIL "SYSTEM reads back differently. Do not restart: install again, or another ROM."
	end OK "The system is written and checked.";;
programs)
	sysmount rw || end FAIL "SYSTEM is written but does not open. Install again."
	Y=$M/system; [ -f $Y/build.prop ] || Y=$M; n=0
	gone() { for d in "$@"; do [ -d $Y/$d ] && $B rm -rf $Y/$d && n=$((n+1)); done; }   # only the folders named below
	{ [ $(c AURORA 1) = 1 ] && [ $(c GOOGLE microg) = microg ]; } || gone app/AuroraStore
	[ $(c VIA 1) = 1 ] || gone app/Via
	[ $(c CAMERA 1) = 1 ] || gone priv-app/Snap
	[ $(c CALC 1) = 1 ] || gone priv-app/SecCalculator_R
	[ $(c FINDER 1) = 1 ] || gone priv-app/Finder
	[ $(c MAGNIFIER 1) = 1 ] || gone priv-app/SamsungMagnifier3
	[ $(c PRINT 1) = 1 ] || gone app/SPrintSpooler app/BuiltInPrintService
	[ $(c GOOGLE microg) = microg ] || gone priv-app/MicroGGmsCore priv-app/MicroGFakeStore
	[ $(c ROOT 1) = 1 ] || gone etc/zerda/magisk
	[ $(c ACCESS 0) = 1 ] || gone priv-app/Accessibility
	[ $(c EXTRAS 1) = 1 ] || { gone app/VideoTrimmer; for f in fonts/SamsungKorean-Light.ttf fonts/SamsungKorean-Regular.ttf fonts/SamsungKorean-Bold.ttf etc/textclassifier/actions_suggestions.en.model etc/textclassifier/textclassifier.de.model etc/textclassifier/textclassifier.fr.model; do [ -f $Y/$f ] && $B rm -f $Y/$f && n=$((n+1)); done; }
	[ $(c THEMES 1) = 1 ] || gone priv-app/ThemeStore priv-app/ThemeCenter
	[ $(c SOUND 1) = 1 ] || gone priv-app/SoundAlive_70 priv-app/MultiSoundSetting
	[ $(c STORAGE 1) = 1 ] || gone priv-app/StorageManager
	[ $(c SAMSUNGKB 0) = 1 ] || gone app/SamsungIMEv3.5
	sync; x=$($B df -m $M | $B tail -n 1 | $B awk '{print $(NF-2)}'); $B umount $M; end OK "$n parts left out, $x MB free in the system.";;
data)
	if [ $MODE = update ]; then
		[ -n "$(at $U)" ] || mount -t f2fs $U $DATA 2>/dev/null || $B mount -t f2fs $U $DATA 2>/dev/null
		[ -d $DATA/system/package_cache ] && $B rm -rf $DATA/system/package_cache; end OK "Programs and settings stay."
	fi
	if f2fs; then
		# the pages promised that the files stay: such a storage is never formatted here
		[ -n "$(at $U)" ] || mount -t f2fs $U $DATA 2>> $LOG || $B mount -t f2fs $U $DATA 2>> $LOG
		at $U | $B grep -qx "$DATA" || end FAIL "The system is written, but internal storage does not open. Nothing in it was changed. Do not restart: in TWRP use Wipe, Format Data (erases your files), then install again."
		for f in $DATA/* $DATA/.[!.]*; do case "$f" in $DATA/media|$DATA/lost+found|"$DATA/*"|"$DATA/.[!.]*") ;; *) $B rm -rf "$f";; esac; done; t="Old programs and settings are gone, your files stay."
	else
		free $U || end FAIL "The system is written, but internal storage is in use. Do not restart: send /tmp/zq/install.log."
		n=$($B blockdev --getsz $U)      # without TRIM (-t 0); the last 16 KB stay free for Android
		$W/mkfs.f2fs -f -t 0 $U $((n - 32)) >> $LOG 2>&1 || end FAIL "Internal storage could not be formatted. Do not restart: send /tmp/zq/install.log."
		$B dd if=/dev/zero of=$U bs=512 seek=$((n - 32)) count=32 conv=notrunc 2>> $LOG; drop
		mount -t f2fs $U $DATA 2>> $LOG || $B mount -t f2fs $U $DATA 2>> $LOG || end FAIL "The new internal storage does not open. Do not restart: send /tmp/zq/install.log."; t="Internal storage is new."
	fi
	mkdir -p $DATA/zerda; chmod 0771 $DATA/zerda
	printf 'FAST=%s\nPOOL=%s\nRESERVE=50\nLIMIT=70\nAPPS=%s\nFREEZE=1\nSWAP=1\n' $(c FAST 0) $(c POOL 100) $(c APPS 0) > $DATA/zerda/mem.conf; chmod 0644 $DATA/zerda/mem.conf
	m=$(at $CA | $B head -n 1); [ -n "$m" ] && $B rm -rf $m/dalvik-cache $m/magisk*
	end OK "$t";;
start)
	. $W/info; I=$W/boot-root.img; X=$BOOT_root; [ $(c ROOT 1) = 1 ] || { I=$W/boot-plain.img; X=$BOOT_plain; }
	n=$($B wc -c < $I); $B dd if=$I of=$K bs=1048576 conv=notrunc 2>> $LOG; drop
	[ "$($B head -c $n $K | sum)" = $X ] || end FAIL "KERNEL reads back differently. Do not restart: install again."
	g=; [ $(c GOOGLE microg) = own ] && g=" NOW, before the restart: install your Google package for Android 10 in TWRP."
	end OK "Android starts directly.$g";;
esac
