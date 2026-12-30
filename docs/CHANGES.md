# What changed, version by version

"Tested" means run on the author's SM-T110. Most of this has not been.

## 0.5 (2026-12-30)
- New keyboard: the AOSP keyboard (LatinIME, version 10) with its native library is in the system and is the default
  (set once, on the first start). The Samsung keyboard is removed unless chosen in the installer, and is then not the default.
- Zerda features > Screen and heavy programs: lower resolution for chosen programs (480p / 360p / 280p / percent / own size,
  same interface size, optional smoother enlarging with the graphics card); free resources for a program that works hard
  (never / ask / by itself). Service `zerda-focus.sh`. Off by default. Tested only with simulated system commands, not on the tablet.
- BUILDING.md and docs/USE.md rewritten.

## 0.4 (2026-12-30)
- Memory service redesigned (see MEMORY.md): lz4 area off, zstd 100 MB, limit of programs off by default and counted
  by program, closing only when the device is choking, a visible program is never taken out.
- Zerda features > Performance: switch to pause the memory service until restart; limit "Off"; zstd 0 / 50 / 100 /
  200 / 300 / 400 MB; lz4 0 / 50 / 100 / 150 MB.
- Installer: matching choices (limit, zstd size). Not tested on the tablet.
- Start menu (U-Boot, goyaboot) support removed from the installer: it neither installs nor keeps one, and stops before writing if one is in KERNEL.

## 0.3 / 0.3.1 (2026-12-29)
- Default notification, ringtone and alarm sounds set (the S4 port's build.prop had none).
- RAM clock control in Zerda features > Overclock (off / 637 / 650 MHz), with the warnings and a 5 s lock; the
  module `goya_ramoc` is loaded only when it is on, and it turns itself off after an unclean end. A 20 minute soak
  on the tablet passed at 663 and 676 MHz and failed at 689 (a short test is not proof).
- Installer choices: Accessibility, Magnifier, small extras (video trimmer, three Korean fonts, three text
  classifier models), themes, sound effects, storage manager. Samsung camera libraries and the video player stay:
  the camera service needs them.
- `tools/goya-zip031.py`: makes the 0.3.1 zip from the 0.3 zip, and a slimmer open_gapps zip.

## 0.2 (2026-12-28)
- Camera: the camera service asks the AOSP 2.4 provider; Snap's missing classes patched; `hal.camera.0=0,90`.
- Hardware video: the Exynos `libstagefrighthw.so` that hid the CODA7542 plugin removed. The decoder was seen
  working for H.264.
- Device name Galaxy Tab 3 Lite; version plate in Settings; Zerda logo.
- CPU overclock up to 1387 MHz, off until accepted in Zerda features.
- Bluetooth HCI log on, for diagnosis.
- A black screen after this version came from a `MESA_EXTENSION_OVERRIDE` line; it was removed afterwards.

## 0.1
- First build: the One UI 2 (S4 port) system with the vendor part of the SM-T110/T111, slimmed, with an AROMA installer.

## Known problems
- Bluetooth finds no device. AAC codec message in the player. Galaxy Themes is rejected by Samsung's server
  (the device is not spoofed). Slow keyboard. Duplicate Bluetooth entry in Settings.
