#!/bin/sh
# Output: system/app/ZerdaWallpaper/ZerdaWallpaper.apk (classes.dex stored uncompressed, as the other system programs)
: "${KEYPASS:?set KEYPASS to the password of your own signing key}"
set -e; cd "$(dirname "$0")"; J=/usr/lib/android-sdk/platforms/android-23/android.jar; O=/tmp/zw; rm -rf /tmp/zw; mkdir -p $O/c $O/g
aapt package -f -m -J $O/g -M AndroidManifest.xml -S res -I $J
javac -nowarn -source 8 -target 8 -bootclasspath $J -d $O/c $O/g/com/zerda/wallpaper/R.java src/com/zerda/wallpaper/*.java
dalvik-exchange --dex --min-sdk-version=26 --output=$O/classes.dex $O/c
aapt package -f -M AndroidManifest.xml -S res -I $J -F $O/u.apk; (cd $O && zip -q -0 u.apk classes.dex)
python3 -c "import sys; sys.path.insert(0,\"/home/claude/oneui-goya\"); import apkedit; d=open(\"/tmp/zw/classes.dex\",\"rb\").read(); apkedit.rewrite(\"/tmp/zw/u.apk\",\"/tmp/zw/a.apk\",drop=(\"classes.dex\",),new={\"classes.dex\":d},store=(\"classes.dex\",))"
apksigner sign --ks ../keys/zerda.jks --ks-pass env:KEYPASS --out ../system/app/ZerdaWallpaper/ZerdaWallpaper.apk $O/a.apk; apksigner verify ../system/app/ZerdaWallpaper/ZerdaWallpaper.apk
