#!/bin/bash
# aotmod.sh FILTER SRC DEST: compile SRC (or - for the file already there) as it will lie at DEST; results go to $AOT (/home/claude/q/aot).
# CLC: class loader context. BIND="src=dest": another changed file that has to be in place meanwhile.
R=/home/claude/q/t; O=${AOT:-/home/claude/q/aot}; F=$1; S=$2; f=$3; b=$(basename $f); b=${b%.*}; d=$(dirname $f)/oat/arm; mkdir -p $O$d $R/data/aot; M=
N=; [ -e $R$f ] || { N=1; mkdir -p $(dirname $R$f); : > $R$f; }   # a program that the ROM does not have
rm -f $O$d/$b.odex $O$d/$b.vdex $O$d/$b.art     # a failed run must not leave the old code looking new
[ -x $R/apex/com.android.runtime/bin/dex2oat ] || { echo "apex not mounted in $R" >&2; exit 1; }
[ "$S" = - ] || { mount --bind $S $R$f; M="$R$f"; }
[ -z "$BIND" ] || { mount --bind ${BIND%%=*} $R${BIND##*=}; M="$M $R${BIND##*=}"; }
trap 'for m in $M; do umount $m; done; [ -z "$N" ] || { [ -s $R$f ] || unlink $R$f; rmdir $(dirname $R$f); }' EXIT
chroot $R /q -E ANDROID_ROOT=/system -E ANDROID_DATA=/data -E ANDROID_RUNTIME_ROOT=/apex/com.android.runtime -E ANDROID_TZDATA_ROOT=/apex/com.android.tzdata -E BOOTCLASSPATH=$(sed -n 's/.*export BOOTCLASSPATH //p' $R/init.environ.rc) \
 /apex/com.android.runtime/bin/dex2oat --runtime-arg -Xuse-stderr-logger --runtime-arg -Xms64m --runtime-arg -Xmx${MX:-512}m --boot-image=/system/framework/boot.art --dex-file=$f --dex-location=$f --oat-file=/data/aot/$b.odex --app-image-file=/data/aot/$b.art \
 --instruction-set=arm --instruction-set-variant=cortex-a9 --instruction-set-features=default --compiler-filter=$F --no-generate-mini-debug-info -j2 ${CLC:+--class-loader-context="$CLC"} 2>&1 | grep -E " [EF] |dex2oat took" | tail -3 | cut -c1-200
for x in odex vdex art; do [ -f $R/data/aot/$b.$x ] && mv $R/data/aot/$b.$x $O$d/; done; ls -l $O$d/$b.* | awk '{printf "%d %s  ",$5,$9}'; echo
