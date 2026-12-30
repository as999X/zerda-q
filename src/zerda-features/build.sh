#!/bin/sh
# needs: aapt dalvik-exchange apksigner libandroid-23-java, a JDK. Output: ZerdaFeatures.apk
: "${KEYPASS:?set KEYPASS to the password of your own signing key}"
set -e; cd "$(dirname "$0")"; J=/usr/lib/android-sdk/platforms/android-23/android.jar; O=${TMPDIR:-/tmp}/zf; mkdir -p $O/c $O/g
aapt package -f -m -J $O/g -M AndroidManifest.xml -S res -I $J
javac -nowarn -source 8 -target 8 -bootclasspath $J -d $O/c $O/g/com/zerda/features/R.java src/com/zerda/features/*.java
dalvik-exchange --dex --min-sdk-version=26 --output=$O/classes.dex $O/c
aapt package -f -0 mp4 -M AndroidManifest.xml -S res -I $J -F $O/u.apk; (cd $O && aapt add u.apk classes.dex >/dev/null)
K=${KEY:-$O/key}; [ -f $K ] || keytool -genkeypair -keystore $K -storepass "$KEYPASS" -alias z -keyalg RSA -keysize 2048 -validity 10000 -dname CN=zerda 2>/dev/null
rm -f ZerdaFeatures.apk.idsig
apksigner sign --ks $K --ks-pass env:KEYPASS --out ZerdaFeatures.apk $O/u.apk; apksigner verify ZerdaFeatures.apk
