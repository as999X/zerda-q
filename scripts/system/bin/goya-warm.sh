#!/system/bin/sh
# While Android itself still starts: the home screen, the panels and the keyboard come into memory,
# so that the first touches do not wait for the storage.
PATH=/system/bin:/vendor/bin
for f in /data/dalvik-cache/arm/*SystemUI* /data/dalvik-cache/arm/*TouchWizHome* /data/dalvik-cache/arm/*SamsungIME*; do
	[ -f "$f" ] && cat "$f" > /dev/null
done
