#!/system/bin/sh
# goya-close.sh PACKAGE REASON: takes a program out of the recent apps (called by zerda-memd)
# answers 0: it was there and is out; 3: it is not in the recent apps, so it is no program of the user; 4: list not understood
PATH=/system/bin; P=$1; L=/data/zerda/closed.log
case "$P" in ''|*[!A-Za-z0-9._]*) exit 1;; esac
[ $(stat -c %s $L 2>/dev/null || echo 0) -gt 100000 ] && mv $L $L.old
say() { echo "$(date '+%m-%d %H:%M:%S') $P: $1" >> $L; }
T=$(cmd activity stack list 2>/dev/null)
case "$T" in *taskId=*) ;; *) [ -f $L.format ] || { echo "$T" > $L.format; say "the list of programs was not understood, kept in closed.log.format"; }; exit 4;; esac
# "Stack id=N ..." and below it "taskId=M: PACKAGE/activity ..."
# a stack that is on the screen is never taken out: its activity may belong to another program (a Google sign-in opened by Play)
I=$(echo "$T" | awk -v p="$P/" '/^ *Stack id=/{sub(/.*Stack id=/,""); i=$1} /taskId=/{if (/ visible=true/) v[i]=1; sub(/.*taskId=[0-9]*: */,""); if (index($0,p)==1) m[i]=1} END{for (i in m) if (!(i in v)) print i}')
[ -n "$I" ] || exit 3
for i in $I; do case "$i" in 0|*[!0-9]*) ;; *) cmd activity stack remove $i >/dev/null 2>&1;; esac; done
say "$2"
exit 0
