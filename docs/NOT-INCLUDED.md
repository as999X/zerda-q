# Left out on purpose
- Everything made by Samsung, Google or LineageOS (apps, libraries, images, wallpapers, the vendor init files).
- Signing keys.
- The kernel and the boot manager (GPL code; they have their own repositories and licences).
- Binary builds. Build them yourself from the sources.
- No start menu or boot loader (U-Boot, goyaboot). The installer does not install or keep one: with one in KERNEL it stops before writing anything.
