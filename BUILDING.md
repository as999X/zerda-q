# Building Zerda-Q (what you need besides this repo)

This repo holds our tools and code. It does not hold the system image, Samsung/Google files, apps or keys.

## You must bring
1. **A One UI 2.0 (Android 10) system dump for the Galaxy S4 (ja3gxx)** and the LineageOS 16.0 goyawifi build for the SM-T110. Put the extracted trees where `build/build.py` expects them (see its header).
2. **Kernel**: fork https://github.com/as999X/android_kernel_samsung_goyawifi, branch `zerda-0.1` (upstream: https://github.com/samsung-goya/android_kernel_samsung_goyawifi). ARM cross compiler, the goyawifi defconfig of that tree.
3. **Boot images** `boot-plain.img` and `boot-root.img` (Android boot image v0, page size 2048, kernel at 0x10008000, ramdisk 0x11000000, tags 0x10000100, cmdline `goyawifi`). They are the zImage+dtb of the kernel above with the LineageOS 16.0 goyawifi ramdisk; `boot-root` has Magisk's init patch. We have no script for this step yet: it was done by hand.
4. **Vendor files** (`init.pxa988*.rc`, `fstab.pxa988`, `ueventd.pxa988.rc`, `file_contexts`) come from the LineageOS 16.0 goyawifi ramdisk/vendor; our edits are not published as a diff yet.
5. Apps put in by the installer: Magisk, microG, Aurora Store, Neo Store, Via, WebView 85, AROMA `update-binary`. Download them from their own projects (see docs/CREDITS.md).
6. Your own signing key; set `KEYPASS` before running `src/*/build.sh`.

## Order
```
python3 build/build.py stage
python3 build/aotapps.py        # FAIL lines for Foundation etc. are normal
python3 build/build.py stage
python3 build/build.py image system.img
e2fsck -fn system.img
python3 installer/pack.py system.img boot-plain.img boot-root.img Zerda-Q.zip
```
Not tested from a clean checkout: this was built on our machine. Expect to fix paths.
