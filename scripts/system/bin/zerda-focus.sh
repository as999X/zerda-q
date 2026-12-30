#!/system/bin/sh
# zerda-focus: (1) lower the picture resolution while chosen programs are in front, with the same size of the interface
#              (2) when the program in front works hard, free resources for it: ask, do it by itself, or never
# Settings come from Zerda features (focus.conf). Everything is off until the person turns it on.
# Resolution uses the system's own "wm size" + "wm density" (the same percentage for both, so dp do not change).
PATH=${ZPATH:-/system/bin:/vendor/bin}
CLOSE=${CLOSE:-/system/bin/goya-close.sh}
NAP=${NAP:-3}
PROC=${PROC:-/proc}
F=${F:-/data/data/com.zerda.features/files}; C=$F/focus.conf; D=${D:-/data/zerda}; S=$D/focus.state; L=$D/focus.log
mkdir -p $D
say() { echo "$(date '+%m-%d %H:%M:%S') $*" >> $L; }
[ $(stat -c %s $L 2>/dev/null || echo 0) -gt 100000 ] && mv $L $L.old

RES=0; MODE=pct; PCT=50; MAN=""; GL=0; APPS=""; HEAVY=never; SENS=35
num() { case "$1" in ''|*[!0-9]*) return 1;; esac; return 0; }
load() {
	RES=0; MODE=pct; PCT=50; MAN=""; GL=0; APPS=""; HEAVY=never; SENS=35
	[ -r $C ] || return
	while IFS== read -r k v; do
		case $k in
		RES) [ "$v" = 1 ] && RES=1;;
		MODE) case $v in p480|p360|p280|pct|man) MODE=$v;; esac;;
		PCT) num "$v" && [ $v -ge 25 ] && [ $v -le 100 ] && PCT=$v;;
		MAN) case $v in *[!0-9x]*) ;; *x*) MAN=$v;; esac;;
		GL) [ "$v" = 1 ] && GL=1;;
		APPS) case $v in *[!A-Za-z0-9._,]*) ;; *) APPS=$v;; esac;;
		HEAVY) case $v in ask|auto|never) HEAVY=$v;; esac;;
		SENS) case $v in 25|35|50) SENS=$v;; esac;;
		esac
	done < $C
}

APPLIED=0
undo() {
	wm size reset >/dev/null 2>&1; wm density reset >/dev/null 2>&1
	service call SurfaceFlinger 1008 i32 0 >/dev/null 2>&1
	APPLIED=0; rm -f $S; say "resolution back to normal"
}
apply() {
	PS=$(wm size 2>/dev/null | sed -n 's/^Physical size: //p'); PD=$(wm density 2>/dev/null | sed -n 's/^Physical density: //p')
	PW=${PS%x*}; PH=${PS#*x}
	num "$PW" && num "$PH" && num "$PD" || { say "cannot read the screen size: '$PS' '$PD'"; return 1; }
	if [ $PW -lt $PH ]; then PM=$PW; else PM=$PH; fi
	case $MODE in
	p480) T=480;; p360) T=360;; p280) T=280;;
	pct) T=$((PM*PCT/100));;
	man) NW=${MAN%x*}; NH=${MAN#*x}; num "$NW" && num "$NH" || { say "manual size not understood: $MAN"; return 1; }
		if [ $NW -lt $NH ]; then T=$NW; else T=$NH; fi;;
	esac
	if [ $MODE != man ]; then NW=$((PW*T/PM)); NH=$((PH*T/PM)); fi
	ND=$((PD*T/PM))
	# never above the real screen, never a size that the system will not take
	[ $NW -gt $PW ] || [ $NH -gt $PH ] || [ $ND -gt $PD ] && { say "$NW x $NH at $ND is not lower than the screen"; return 1; }
	[ $NW -lt 200 ] || [ $NH -lt 200 ] && { say "$NW x $NH is too small (200 at least)"; return 1; }
	echo 1 > $S
	wm size ${NW}x${NH} >/dev/null 2>&1 && wm density $ND >/dev/null 2>&1 || { say "the system refused ${NW}x${NH} at $ND"; undo; return 1; }
	APPLIED=1
	[ $GL = 1 ] && service call SurfaceFlinger 1008 i32 1 >/dev/null 2>&1
	say "resolution ${NW}x${NH} at $ND dpi (screen ${PW}x${PH} at $PD); now: $(wm size | tr '\n' ' ')$(wm density | tr '\n' ' ')"
}

# programs that have the front: the processes at importance 0, as package names, ",a,b,"
front() {
	FG=","; BIG=""; BIGT=0; BIGP=""
	for d in $PROC/[0-9]*; do
		read a < $d/oom_score_adj 2>/dev/null || continue
		[ "$a" = 0 ] || continue
		n=$(tr -d '\0' < $d/cmdline 2>/dev/null); n=${n%%:*}
		[ -n "$n" ] || continue
		FG="$FG$n,"
		read -r line < $d/stat 2>/dev/null; r=${line#*) }; set -- $r
		t=$(( ${12:-0} + ${13:-0} ))
		eval "T_${d##*/}=$t"
		if [ $t -ge $BIGT ]; then BIGT=$t; BIG=$n; BIGP=${d##*/}; fi
	done
}
core() { case "$1" in com.android.systemui|com.sec.android.app.launcher|com.android.launcher3|com.android.phone|com.android.settings|com.zerda.features|com.google.android.gms|com.android.vending|com.sec.android.inputmethod|com.android.bluetooth|com.android.server.telecom|com.android.incallui) return 0;; esac; return 1; }

# resources for the program in front: background processes go, and so do the other programs of the recent apps
free() {
	P=$1
	am kill-all >/dev/null 2>&1
	cmd activity stack list 2>/dev/null | awk '/taskId=/{sub(/.*taskId=[0-9]*: */,""); sub(/\/.*/,""); print}' | sort -u | while read -r p; do
		[ "$p" = "$P" ] && continue
		core "$p" && continue
		$CLOSE "$p" "freed for $P" >/dev/null 2>&1
	done
	say "freed resources for $P ($HEAVY)"
}
ask() {
	rm -f $F/ask.yes $F/ask.no
	am start -n com.zerda.features/.Ask --es pkg "$1" >/dev/null 2>&1 || return 1
	i=0
	while [ $i -lt 30 ]; do
		sleep 2
		[ -e $F/ask.yes ] && { rm -f $F/ask.yes; return 0; }
		[ -e $F/ask.no ] && { rm -f $F/ask.no; return 1; }
		i=$((i+1))
	done
	return 1
}
up() { read -r u _ < $PROC/uptime; echo "${u%.*}${u#*.}"; }
mem_pressure() { read -r pl < $PROC/pressure/memory 2>/dev/null || { echo 0; return; }; v=${pl#*avg10=}; v=${v%% *}; echo "${v%.*}"; }

# a resolution left over from a run that ended badly (it is kept by the system across a restart)
[ -f $S ] && { say "found a resolution left from before: back to normal"; undo; }
trap '[ $APPLIED = 1 ] && undo; exit 0' TERM INT EXIT

OUT=0; HOT=0; LASTP=""; LASTT=0; PREV=""; PREVT=0
while :; do
	load
	if [ $RES = 0 ] && [ $HEAVY = never ]; then
		[ $APPLIED = 1 ] && undo
		sleep ${IDLE:-20}; continue
	fi
	front
	if [ $RES = 1 ]; then
		want=0
		oldIFS=$IFS; IFS=,
		for p in $FG; do [ -n "$p" ] && case ",$APPS," in *",$p,"*) want=1;; esac; done
		IFS=$oldIFS
		if [ $want = 1 ]; then OUT=0; [ $APPLIED = 0 ] && apply
		else OUT=$((OUT+1)); [ $APPLIED = 1 ] && [ $OUT -ge 2 ] && undo; fi
	elif [ $APPLIED = 1 ]; then undo; fi

	if [ $HEAVY != never ] && [ -n "$BIG" ] && ! core "$BIG"; then
		now=$(up)
		eval "old=\${T_prev_$BIGP:-}"
		busy=0
		if [ -n "$PREV" ] && [ "$PREV" = "$BIGP" ] && [ $now -gt $PREVT ]; then
			busy=$(( (BIGT - PREVTICK) * 100 / ((now - PREVT) * 2) ))
		fi
		PREV=$BIGP; PREVT=$now; PREVTICK=$BIGT
		mp=$(mem_pressure)
		if [ $busy -ge $SENS ] || [ ${mp:-0} -ge 20 ]; then HOT=$((HOT+1)); else HOT=0; fi
		if [ $HOT -ge 3 ]; then
			HOT=0
			if [ "$LASTP" != "$BIG" ] || [ $((now - LASTT)) -gt 90000 ]; then
				LASTP=$BIG; LASTT=$now
				grep -qx "$BIG" $F/ask.never 2>/dev/null && continue
				if [ $HEAVY = auto ]; then free "$BIG"
				elif ask "$BIG"; then free "$BIG"; else say "no, for $BIG"; fi
			fi
		fi
	else HOT=0; PREV=""; fi
	sleep $NAP
done
