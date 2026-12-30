#!/bin/bash
# build the image and start it in the emulator
pkill -f /mnt/z/e/kp.img; cd /home/claude/zerda-q; python3 build.py stage | tail -1 && python3 build.py boot /mnt/z/boot.img && python3 build.py image /mnt/z/system.img && NEW=1 bash /mnt/z/e/rebuild.sh && bash /mnt/z/e/run.sh
