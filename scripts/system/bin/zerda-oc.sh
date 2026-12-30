#!/system/bin/sh
# CPU overclock (1387 MHz). The kernel keeps it off until "boost" is 1; this service decides.
# On only if: the owner accepted the warnings (Zerda features > Overclock writes oc.conf), 2 minutes have passed since
# the start, the self-test passed, and the battery is below 42 C. Off for good after a start that did not end cleanly.
# RAM clock (RAM=637|650 in oc.conf, default off): the same rules, its own "running" mark. The module goya_ramoc
# reprograms PLL2 while the RAM sits at 312 MHz and the processor on 1205; while it is raised the processor's
# 1066 MHz step (which comes from PLL2) is not used.
# The processor's own limit (82.5 C) is in the kernel. by zerda
PATH=/system/bin:/vendor/bin
B=${B:-/sys/devices/system/cpu/cpufreq/boost}
P=${P:-/sys/devices/system/cpu/cpu0/cpufreq}
D=${D:-/data/zerda/oc}
CONF=${CONF:-/data/data/com.zerda.features/files/oc.conf}
BAT=${BAT:-/sys/class/power_supply/*/temp}
mkdir -p $D; chmod 0755 $D
say() { echo "$(date '+%m-%d %H:%M:%S') $*" >> $D/oc.log; }
state() { echo "$1" > $D/state.new; chmod 644 $D/state.new; mv $D/state.new $D/state; }
page() { am start -n com.zerda.features/.Overclock --es note "$1" >/dev/null 2>&1; }
want() { grep -s -m1 '^OC=' $CONF | cut -d= -f2; }
asked() { grep -s -m1 '^SINCE=' $CONF | cut -d= -f2; }   # changes each time the owner turns it on
boost() { echo $1 > $B 2>/dev/null; }
DDR=${DDR:-/sys/class/devfreq/c0100000.ddr}
MOD=${MOD:-/sys/module/goya_ramoc/parameters}
KO=${KO:-/vendor/lib/modules/goya_ramoc.ko}
ramwant() { v=$(grep -s -m1 '^RAM=' $CONF | cut -d= -f2); case $v in 637|650) echo $v;; *) echo 0;; esac; }
ramasked() { grep -s -m1 '^RSINCE=' $CONF | cut -d= -f2; }
ramstate() { echo "$1" > $D/ramstate.new; chmod 644 $D/ramstate.new; mv $D/ramstate.new $D/ramstate; }
ramset() { # FBD DIV: with nothing running from PLL2
	[ -d $MOD ] || insmod $KO || return 1
	lo=$(cat $DDR/min_freq); hi=$(cat $DDR/max_freq); clo=$(cat $P/scaling_min_freq); chi=$(cat $P/scaling_max_freq)
	echo 312000000 > $DDR/min_freq; echo 312000000 > $DDR/max_freq
	echo 1205000 > $P/scaling_max_freq; echo 1205000 > $P/scaling_min_freq
	sleep 1; r=1
	[ "$(cat $DDR/cur_freq)" = 312000000 ] && echo "$1 $2" > $MOD/rate && r=0
	echo $hi > $DDR/max_freq; echo $lo > $DDR/min_freq
	echo $clo > $P/scaling_min_freq; echo $chi > $P/scaling_max_freq
	[ $r = 0 ] && case "$(cat $MOD/status)" in *"fbd=$1 "*"lock=1"*) return 0;; esac
	return 1
}
ramoff() { [ $ram != 0 ] && ramset 246 2 && { ram=0; rm -f $D/ramrunning; say "RAM: normal speed"; }; }
hot() { for f in $BAT; do t=$(cat $f 2>/dev/null); [ -n "$t" ] && [ $t -ge ${1} ] && return 0; done; return 1; }
[ -e $B ] || { state unsupported; exit 0; }
boost 0

# the last start ended without a shutdown while the overclock was on
if [ -f $D/running ]; then
	rm -f $D/running $D/tested; asked > $D/blocked; say "unclean end while overclocked: turned off"; CRASH=1
fi

if [ -f $D/ramrunning ]; then
	rm -f $D/ramrunning; ramasked > $D/ramblocked; say "unclean end with the RAM clock raised: turned off"; CRASH=1
fi

sleep ${WAIT:-120}
while [ "$(getprop sys.boot_completed)" != 1 ] && [ -z "$TEST" ]; do sleep 10; done
[ -n "$CRASH" ] && page crash
# first start: show the warnings once the setup is over
if [ ! -f $CONF ] && [ ! -f $D/shown ] && [ -z "$TEST" ]; then
	while [ "$(settings get secure user_setup_complete)" != 1 ]; do sleep 30; done
	: > $D/shown; page first
fi

selftest() {
	# both cores at full speed, the same sum again and again: a wrong result means the chip cannot do it
	T=$D/t.bin; dd if=/dev/urandom of=$T bs=1048576 count=8 2>/dev/null
	G=$(cat $P/scaling_governor); echo performance > $P/scaling_governor
	R=$(md5sum < $T); sleep 1; say "self-test at $(cat $P/scaling_cur_freq) kHz"
	for c in 1 2; do ( i=0; while [ $i -lt ${ROUNDS:-60} ]; do [ "$(md5sum < $T)" = "$R" ] || : > $D/bad; i=$((i+1)); done ) & done
	wait; echo $G > $P/scaling_governor; rm -f $T
	[ ! -f $D/bad ]
}

on=0; ram=0
ramstep() {
	w=$(ramwant)
	if [ $w != 0 ] && [ "$(ramasked)" != "$(cat $D/ramblocked 2>/dev/null)" ]; then
		if [ $ram != $w ]; then
			hot 390 && { ramstate hot; return; }
			case $w in 637) f=147;; 650) f=150;; esac
			: > $D/ramrunning; sync
			if ramset $f 1; then ram=$w; ramstate on; say "RAM: $w MHz"
			else ramasked > $D/ramblocked; ramstate failed; say "RAM: the clock was not accepted"; ramset 246 2 && rm -f $D/ramrunning; fi
		elif hot 420; then ramoff; ramstate hot
		fi
	else
		ramoff
		if [ $w != 0 ]; then ramstate blocked; else ramstate off; fi
	fi
}
while :; do
	ramstep
	if [ "$(want)" = 1 ] && [ "$(asked)" != "$(cat $D/blocked 2>/dev/null)" ]; then
		if [ $on = 0 ] && ! hot 390; then
			: > $D/running; sync
			boost 1
			top=$(cat $P/scaling_max_freq)
			if [ "$top" -lt 1300000 ]; then state unsupported; boost 0; rm -f $D/running
			elif [ "$(cat $D/tested 2>/dev/null)" = "$(uname -v)" ] || { state testing; selftest; }; then
				# a lock failure of the clock leaves the processor below full speed
				uname -v > $D/tested; on=1; state on; say "on"
			else
				boost 0; rm -f $D/running $D/bad $D/tested; asked > $D/blocked; say "self-test failed: off"; state failed; page failed
			fi
		elif [ $on = 1 ] && hot 420; then
			boost 0; on=0; rm -f $D/running; state hot; say "battery hot: normal speed"; page hot
		elif [ $on = 0 ]; then state hot
		fi
	else
		[ $on = 1 ] && say "off"
		boost 0; on=0; rm -f $D/running
		if [ "$(want)" = 1 ]; then state blocked; else state off; fi
	fi
	[ -n "$ONCE" ] && break
	sleep ${STEP:-10}
done
