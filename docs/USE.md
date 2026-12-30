# Installing and using Zerda-Q (alpha)

Galaxy Tab 3 Lite SM-T110 (goyawifi). A mistake can lose your data: back up first, and keep a TWRP backup of KERNEL, SYSTEM and DATA.

## Install
1. Put the zip (joined, if it came in parts: `cat Zerda-Q-0.5.zip.part00 Zerda-Q-0.5.zip.part01 > Zerda-Q-0.5.zip`) on the memory card.
2. TWRP: Install the zip. The AROMA pages let you choose programs, Google services, memory and root.
3. If the installer says a start menu (goyaboot) is in KERNEL, restore Android's own KERNEL in TWRP first. Nothing is written before that check.
4. The first start is slow. Do not touch it for a few minutes.

## Choices in the installer
- Programs: switch off what you do not want. **Samsung keyboard** is off by default: the AOSP keyboard is always in and is the default; the Samsung one, if chosen, is only added (turn it on in Settings > Language and input).
- Google services: microG, your own, or none. Memory: limit of open programs and the ZSTD size. Root: Magisk or not.

## After it started: Settings > Zerda features
- **Performance**: memory service (pause it), limit of programs kept open, compressed memory sizes, reserve.
- **Overclock**: processor and memory clocks, after a warning and a self-test. Off by default.
- **Screen and heavy programs** (new in 0.5, everything off by default):
  - *Lower resolution for chosen programs*: choose the programs, then how low (480p, 360p, 280p, a percent, or your own size).
    While one of them is in front, the screen draws fewer pixels and the system enlarges the picture; the interface keeps its size
    (the same percentage is applied to size and density). *Smoother enlarging* uses the graphics card for the enlarging.
    It may blink once when you enter or leave the program.
  - *A program that works hard*: Never / Ask me / Do it by itself. When the program in front uses more than the chosen share
    of the processor for about 9 seconds (or memory pressure is high), the other programs of the recent apps and the background
    programs are closed. Calls, the keyboard, Settings and the home screen are never closed.
- Logs: `/data/zerda/focus.log`, `/data/zerda/closed.log`, `/data/zerda/boot.log`.

## If the screen stays small
```
adb shell wm size reset
adb shell wm density reset
```
The service also resets it by itself at every start. `tools/goya-res.sh PERCENT SECONDS [gl]` tests a resolution for a while from a PC.
