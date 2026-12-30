# [ROM][10][ALPHA] Zerda-Q: One UI 2.0 for Galaxy Tab 3 Lite (SM-T110, goyawifi)

Alpha. Back up first. Flash at your own risk. Not everything is tested; see the list below.

What it is: One UI 2.0 (Android 10), ported to the Tab 3 Lite (PXA986, 1 GB RAM) with our own 4.19 kernel,
a memory service (zstd compressed memory for idle apps, optional program limit),
CPU 1.2 GHz by default (optional overclock after a warning and self-test), AROMA installer.

Known problems: Bluetooth discovery, AAC, YouTube is slow, slow keyboard, GPU/VPU limits.

## Sources (all open)
- ROM tools and code (MIT): https://github.com/as999X/zerda-q
- Kernel (GPL-2.0), branch `zerda-0.1`: https://github.com/as999X/android_kernel_samsung_goyawifi
- Upstream kernel: https://github.com/samsung-goya/android_kernel_samsung_goyawifi
- Vendor tree: https://github.com/samsung-goya/android_vendor_samsung_goyawifi
- Manifest: https://github.com/samsung-goya/android_platform_manifest
- Older 3.4 kernel: https://github.com/samsung-goya/android_kernel_samsung_goya-3.4.113
- SoftFloat 3e: https://github.com/ucb-bar/berkeley-softfloat-3

## Thanks
samsung-goya (run4r-ses and others), LineageOS, the S4 One UI 2 port (ja3gxx) and its author,
KassemSYR (One UI 1.1 port), microG, Aurora Store, Neo Store, Via, Magisk, AROMA Installer (amarullz), open_gapps.

Download: (add the link when you upload the zip)
Contributors: as999 (github.com/as999X)
Licence: MIT for our tools; the kernel is GPL-2.0; other parts keep their own licences.
