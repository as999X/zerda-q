# Zerda-Q

A One UI 2.0 (Android 10) system for the Samsung Galaxy Tab 3 Lite 7.0, SM-T110 / SM-T111 (`goyawifi`).
by as999 (github.com/as999X). MIT licence (see LICENSE); the one exception is `src/ramoc/`, a kernel module, which is GPL-2.0 as its header says.

This repository documents what was changed and holds the code written for it: the memory service, the settings
app, the installer, the boot and overclock scripts, and the build and patch scripts.

**No Samsung, Google, LineageOS or other third-party files are here** (no apps, libraries, images, wallpapers or
keys). The patch scripts work on files that you bring yourself.

| Folder | What is in it |
|---|---|
| `docs/CHANGES.md` | what changed in each version, and what was tested |
| `docs/MEMORY.md` | how the memory service works |
| `docs/CREDITS.md` | what this work is built on |
| `src/zerda-memd.c` | memory service: freezing, compressed memory, closing programs |
| `src/zerda-features/` | Zerda features, the settings app (Performance, Overclock) |
| `src/wallpaper/` | the lock and home wallpaper app |
| `src/smali/` | two classes added to Settings (version plate) |
| `src/ramoc/` | kernel module for the RAM clock (GPL-2.0, as its header says) |
| `scripts/` | boot, overclock and close scripts that live in `/system/bin` |
| `installer/` | the touch installer (AROMA) and the script behind it |
| `build/` | the build and patch scripts |
| `tools/` | test and repair scripts used on the tablet |

The build scripts expect the oneui-goya tool next to them (`/home/claude/oneui-goya` in the paths) and the files
named in its README. Nothing here has been run by anyone but the author.


## More
- BUILDING.md: what you must bring and the build order
- docs/XDA-POST.md: post text with all source links
- Kernel: https://github.com/as999X/android_kernel_samsung_goyawifi (branch `zerda-0.1`, GPL-2.0)

- docs/USE.md: installing and using the ROM
