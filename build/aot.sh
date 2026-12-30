#!/bin/bash
# aot.sh ROOT FILTER /system/path.jar|apk ... : compile with the ROM's own dex2oat for the Cortex-A9 (ROOT is a tree with /q = qemu-arm-static and /proc)
R=$1; F=$2; shift 2
for f in "$@"; do
  d=$(dirname $f)/oat/arm; b=$(basename $f); b=${b%.*}; mkdir -p $R$d
  chroot $R /q -E ANDROID_ROOT=/system -E ANDROID_DATA=/data -E ANDROID_RUNTIME_ROOT=/apex/com.android.runtime -E ANDROID_TZDATA_ROOT=/apex/com.android.tzdata -E BOOTCLASSPATH=$(sed -n 's/.*export BOOTCLASSPATH //p' $R/init.environ.rc) \
   /apex/com.android.runtime/bin/dex2oat --runtime-arg -Xuse-stderr-logger --runtime-arg -Xms64m --runtime-arg -Xmx512m --boot-image=/system/framework/boot.art --dex-file=$f --dex-location=$f --oat-file=$d/$b.odex --app-image-file=$d/$b.art \
   --instruction-set=arm --instruction-set-variant=cortex-a9 --instruction-set-features=default --compiler-filter=$F --no-generate-mini-debug-info -j2 ${CLC:+--class-loader-context=$CLC} 2>&1 | grep -vE "^WARNING: linker|Verification of" | tail -4
  ls -l $R$d/$b.* | awk '{print $5,$9}'
done
