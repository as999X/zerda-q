# zerda-memd (version 0.4)

The device has 962 MB of memory and two cores. The service tries to make that feel larger without closing what
you use.

- **Open program:** has all the memory it wants.
- **Programs left in the background:** frozen after a few seconds (the freezer cgroup). The kernel thaws one by
  itself when it is opened, gets a notification or a job. System programs (uid below 10000) and the packages in
  `awake.txt` are never frozen.
- **Compressed memory:** one area with zstd (`POOL`, 100 MB by default, 0 = off) and one with lz4 (`FAST`, 0 =
  off by default). Both are ceilings: they grow with use. The system, its panels, the home screen, the keyboard,
  sound and display are never compressed.
- **Limit of programs (`APPS`):** 0 means no limit, the default. When set (2 to 10), the program that has been
  unused for the longest time is taken out of the recent apps once there are more than the limit. The count is by
  program, however many processes each has.
- **Closing for memory:** only when the whole device is choking: free memory below the reserve and, at the same
  time, the "full" pressure (`/proc/pressure/memory`, avg10) at 20 % or more, three checks in a row.
- A program that is on the screen is never taken out (`goya-close.sh` skips visible stacks), because another
  program's screen can sit inside its task (Google sign-in inside Play Store).
- **Pause:** Zerda features > Performance > Memory service. It lasts until the next restart.

Why 0.4 differs from 0.3: on the tablet, Play Store sign-in was closed by "more programs than set", and the
service was seen to cost processor time with little gain.
