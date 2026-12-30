#!/usr/bin/env bash
# goya-theme11: تجربة برنامج Themes من One UI 1.1 (ملف سامسونج الأصلي دون أي تعديل) مع إمكانية الإرجاع.
#   bash goya-theme11.sh on    (ضع ThemeStore-oneui11.apk بجانب السكربت)
#   bash goya-theme11.sh off   (يرجع برنامج One UI 2)
case "$1" in on|off) ;; *) echo "الاستعمال: bash goya-theme11.sh on | off"; exit 1;; esac
[ "$(adb get-state 2>/dev/null)" = device ] || { echo "التابلت غير متصل (adb devices)"; exit 1; }
su_(){ adb exec-out "su -c '$1'" </dev/null 2>&1; }
case "$(su_ id)" in *uid=0*) ;; *) echo "لا توجد صلاحية root. وافق على نافذة Magisk."; exit 1;; esac
P=com.samsung.android.themestore; A=/system/priv-app/ThemeStore; B=/data/zerda/theme11
if [ $1 = on ]; then
  F="$(dirname "$0")/ThemeStore-oneui11.apk"; [ -f "$F" ] || { echo "الملف غير موجود: $F"; exit 1; }
  adb push "$F" /data/local/tmp/t11.apk </dev/null || exit 1
  R=$(su_ "pm uninstall-system-updates $P >/dev/null 2>&1; mount -o remount,rw / && mkdir -p $B && { [ -f $B/ThemeStore.apk ] || cp $A/ThemeStore.apk $B/; } && cmp -s $B/ThemeStore.apk $B/ThemeStore.apk && { [ -d $A/oat ] && [ ! -d $B/oat ] && cp -r $A/oat $B/; rm -rf /system/priv-app/ThemeStore/oat; cp /data/local/tmp/t11.apk $A/ThemeStore.apk && chmod 644 $A/ThemeStore.apk && chcon u:object_r:system_file:s0 $A/ThemeStore.apk && echo DONE; }; mount -o remount,ro /; rm /data/local/tmp/t11.apk")
else
  R=$(su_ "[ -f $B/ThemeStore.apk ] && mount -o remount,rw / && cp $B/ThemeStore.apk $A/ThemeStore.apk && chmod 644 $A/ThemeStore.apk && chcon u:object_r:system_file:s0 $A/ThemeStore.apk && { [ -d $B/oat ] && cp -r $B/oat $A/ && chmod -R 755 $A/oat && chmod 644 $A/oat/arm/* && chcon -R u:object_r:system_file:s0 $A/oat; echo DONE; }; mount -o remount,ro /")
fi
echo "$R"
case "$R" in *DONE*) su_ "pm clear $P" >/dev/null; echo "تم. يعاد تشغيل التابلت الآن."; adb reboot </dev/null;; *) echo "لم يتم التبديل. أرسل لي ما ظهر."; exit 1;; esac
