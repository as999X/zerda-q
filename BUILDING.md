# Building Zerda-Q

This repo holds our tools and code. It does not hold the system image, Samsung/Google files, ready-made apps or keys.
Built so far only on the author's machine (Linux x86-64): expect to fix paths. Not tested from a clean checkout.

## 1. What you must bring (not in this repo)
| What | Where it goes | Source |
|---|---|---|
| One UI 2.0 (Android 10) system for the Galaxy S4, ja3gxx | the work tree that `build/build.py` reads (see its first lines) | a firmware dump of your own |
| LineageOS 16.0 goyawifi (vendor, ramdisk) | same | https://github.com/samsung-goya (vendor tree, manifest) |
| Kernel | build a zImage + dtb, see section 2 | https://github.com/as999X/android_kernel_samsung_goyawifi, branch `zerda-0.1` (GPL-2.0) |
| Boot images `boot-plain.img`, `boot-root.img` | argument of `installer/pack.py` | section 3 |
| AOSP keyboard `LatinIME.apk` (com.android.inputmethod.latin, version 10) | `system/app/LatinIME/LatinIME.apk` | the AOSP/LineageOS package, or a build of yours |
| `libjni_latinime.so` (32-bit ARM, same version) | `system/lib/libjni_latinime.so` | from the same firmware or an AOSP build. Without it the keyboard has no suggestions |
| Magisk, microG (GmsCore, FakeStore), Aurora Store, Neo Store, Via, WebView 85 | inside the zip, see `installer/pack.py` | their own projects, see docs/CREDITS.md |
| AROMA `update-binary` | `installer/` | https://github.com/amarullz/AROMA-Installer |
| Your signing key | `keys/zerda.jks` | `keytool -genkeypair ...`. Set `KEYPASS` before `src/*/build.sh` |

Tools: Python 3, Java 8+ with baksmali/smali (path in `build/dexedit.py`), aapt, apksigner, dalvik-exchange, e2fsprogs,
xz, an ARM cross compiler (`arm-linux-gnueabi-gcc`, for `src/zerda-memd.c`), the android-23 `android.jar`.

## 2. Kernel
```
git clone -b zerda-0.1 https://github.com/as999X/android_kernel_samsung_goyawifi
cd android_kernel_samsung_goyawifi
# ARM cross compiler, then the goyawifi defconfig of that tree (see docs/ZERDA-Q.md in the branch)
```
Result: `arch/arm/boot/zImage` and the goyawifi `.dtb`.

## 3. Boot images
Android boot image v0: page size 2048, kernel at 0x10008000, ramdisk at 0x11000000, tags at 0x10000100, cmdline `goyawifi`.
The kernel is the zImage + dtb above; the ramdisk is the LineageOS 16.0 goyawifi one. `boot-root.img` has Magisk's init patch,
`boot-plain.img` has not. There is no script for this step yet (it was done by hand).

## 4. Small programs of ours
```
export KEYPASS=...            # your own key's password
KEY=keys/zerda.jks sh src/zerda-features/build.sh     # Zerda features -> ZerdaFeatures.apk
sh src/wallpaper/build.sh
arm-linux-gnueabi-gcc -O2 -static -o system/bin/zerda-memd src/zerda-memd.c
```

## 5. The system image and the zip
```
python3 build/build.py stage                 # builds the tree
python3 build/aotapps.py                     # FAIL lines for some apps are normal
python3 build/build.py stage
python3 build/build.py image system.img
e2fsck -fn system.img
python3 installer/pack.py system.img boot-plain.img boot-root.img Zerda-Q.zip
```
`build.py stage` needs `apex/com.android.runtime` and `apex/com.android.tzdata` bind-mounted from the tree and `/proc` mounted
inside it (see the top of `build/aotapps.py`). The zip is about 520 MB. Check it with `unzip -t`.

## 6. What the installer does with the choices
`installer/aroma-config` writes the choices, `installer/zerda-q.sh` applies them: it removes the programs that were switched
off (folders named in the `programs)` step), writes memory settings and starts. The Samsung keyboard is removed unless chosen;
the AOSP keyboard is always in and is made the default once, on the first start (`scripts/system/bin/goya-boot.sh`).

See docs/USE.md for installing and using it.
