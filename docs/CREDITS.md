# What this work is built on
Licences are those of the original authors; this file only
says where things come from. It was written from the author's notes, not from a full audit.

Used as the base or as a source of files (not in this repository):
- LineageOS 16.0 for goyawifi (unofficial build): vendor part and start ramdisk.
- The One UI 2.0 port for the Galaxy S4 (ja3gxx, base LineageOS 17.1, donor firmware of a Galaxy J4).
- The One UI 1.1 port for the Galaxy S4 by KassemSYR (the earlier edition).
- Kernel: the goyawifi 4.19 kernel (as999X/android_kernel_samsung_goyawifi, from samsung-goya/android_kernel_samsung_goyawifi).
  SoftFloat 3e (BSD) in the ARMv8 instruction emulation.
- samsung-goya/android_hardware_marvell_pxa-common (video decoder hardware files).
- Snap (LineageOS camera app), patched.
- Apps put in the ROM by the installer: microG GmsCore and FakeStore, Aurora Store, Neo Store, Via, WebView 85, Magisk.
- Installer: AROMA Installer (amarullz). open_gapps is edited by tools/goya-zip031.py, not copied.
Looked at only, nothing copied: sm-t585-linux, postmarketOS scripts, the U-Boot of samsung-goya (u-boot_goyawifi).
