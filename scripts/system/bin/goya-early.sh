#!/system/bin/sh
# Runs once while the partitions are mounted, before the first Android process.
PATH=/system/bin:/vendor/bin
# full speed while Android starts; goya-boot.sh ends it
echo performance > /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor

# Compressed memory, two areas: zram0 (lz4, off by default) for the programs that were opened, zram1 (zstd, 100 MB) for everything else.
# 0 = the area is not made. APPS 0 = no limit of programs.
# FAST and POOL are the most real memory that they may take; they start empty and grow with use.
# Zerda features > Performance writes mem.conf; only the values known here are accepted.
FAST=0; POOL=100; LIMIT=70; APPS=0; RESERVE=50; FREEZE=1; SWAP=1
C=/data/data/com.zerda.features/files/mem.conf; [ -f $C ] || C=/data/zerda/mem.conf      # the second one: the choice made in the installer
if [ -f $C ]; then while IFS== read -r k v; do case "$k=$v" in
	FAST=0|FAST=50|FAST=100|FAST=150) FAST=$v;;
	POOL=0|POOL=50|POOL=100|POOL=200|POOL=300|POOL=400) POOL=$v;;
	LIMIT=[5-9][05]) LIMIT=$v;;
	APPS=0|APPS=[2-9]|APPS=10) APPS=$v;;
	RESERVE=50|RESERVE=80|RESERVE=120) RESERVE=$v;;
	FREEZE=[01]) FREEZE=$v;;
	SWAP=[01]) SWAP=$v;;
esac; done < $C; fi
# the storage file takes only what lay in zram1 untouched for a long time (zerda-memd moves it while the screen is off)
F=/data/zerda/swap256; L=
if [ $SWAP = 1 ] && [ "$(stat -c %s $F 2>/dev/null)" = 268435456 ]; then L=$(losetup -sf $F)
elif [ $SWAP = 0 ]; then rm -f $F; fi
area() { # NUMBER ALGORITHM MB PRIORITY
	Z=/sys/block/zram$1; [ -e $Z/disksize ] || return; grep -q "zram$1 " /proc/swaps && return
	echo $2 > $Z/comp_algorithm; echo 2 > $Z/max_comp_streams 2>/dev/null
	[ $1 = 1 ] && [ -n "$L" ] && echo $L > $Z/backing_dev
	echo $(($3*4))M > $Z/disksize; echo $3M > $Z/mem_limit
	mkswap /dev/block/zram$1 >/dev/null && swapon -p $4 /dev/block/zram$1
}
[ $POOL -gt 0 ] && area 1 zstd $POOL 100
[ $FAST -gt 0 ] && area 0 lz4 $FAST 5
setprop zerda.mem.limit $LIMIT; setprop zerda.mem.apps $APPS; setprop zerda.mem.pool $POOL; setprop zerda.mem.fast $FAST; setprop zerda.mem.swap $SWAP
setprop zerda.mem.reserve $RESERVE; setprop zerda.mem.freeze $FREEZE
echo 100 > /proc/sys/vm/swappiness
echo 0 > /proc/sys/vm/page-cluster   # no read-ahead: unpacking neighbours costs more than it saves
# the kernel starts to make room early, so that opening and closing does not wait: about RESERVE MB stay free
# (upper mark = min + 2 * total * scale / 10000)
# written by zerda.rc after ActivityManager has set its own
T=$(awk '/MemTotal/{print $2}' /proc/meminfo); W=$(( (RESERVE*1024-12288)*5000/T ))
[ $W -ge 100 ] && [ $W -le 1000 ] || W=100
setprop zerda.mem.wmark $W

# the tablet's own name: the product code that the factory wrote
M=SM-T110
for f in /efs/FactoryApp/prodcode /efs/imei/prodcode.dat; do
	case "$(cat $f 2>/dev/null)" in *T111*) M=SM-T111;; esac
done
setprop ro.product.model $M
