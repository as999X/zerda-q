#!/usr/bin/env python3
"""The camera program (LineageOS Snap, built for Android 9) without the five things that only LineageOS 16 has"""
import sys, zipfile, re, glob, os; sys.path.insert(0, "/home/claude/oneui-goya"); sys.path.insert(0, "/home/claude/zerda-q"); import apkedit, dexedit
SRC = "/home/claude/keep/Snap-orig.apk"
OUT = "/home/claude/zerda-q/system/priv-app/Snap/Snap.apk"
CB = ("CameraDataCallback", "CameraMetaDataCallback")
done = {}
def change(d):
    for f in glob.glob(d + "/**/*.smali", recursive=True):
        t = open(f).read(); o = t
        for m in ("getSupportedTouchAfAec", "getSupportedVideoHighFrameRateModes"):
            t, n = re.subn(r"invoke-virtual(?:/range)? \{[^}]*\}, Landroid/hardware/Camera\$Parameters;->%s\(\)Ljava/util/List;\s*(?:\.line \d+\s*)*move-result-object ([vp]\d+)" % m, r"const/16 \1, 0x0", t)
            done[m] = done.get(m, 0) + n
            assert "->%s()" % m not in t, f
        t, n = re.subn(r"invoke-virtual(?:/range)? \{[^}]*\}, Landroid/hardware/Camera\$Parameters;->setTouchAfAec\(Ljava/lang/String;\)V", "nop", t)
        done["set"] = done.get("set", 0) + n
        if t != o: open(f, "w").write(t)
def classes(d):
    os.makedirs(d + "/android/hardware", exist_ok=True)
    for c in CB:
        open(d + "/android/hardware/Camera$%s.smali" % c, "w").write(".class public interface abstract Landroid/hardware/Camera$%s;\n.super Ljava/lang/Object;\n" % c)
z = zipfile.ZipFile(SRC); names = [n for n in z.namelist() if re.fullmatch(r"classes\d*\.dex", n)]
new = {n: z.read(n) for n in names}; added = False
for n in names:
    d = new[n]
    here = not added and b"Landroid/hardware/Camera$CameraDataCallback;" in d
    if not here and b"TouchAfAec" not in d and b"HighFrameRateModes" not in d: continue
    def both(w, here=here):
        change(w)
        if here: classes(w)
    new[n] = dexedit.edit(d, both, api=29, added=2 if here else 0); added = added or here; print("patched", n, here)
assert added
apkedit.rewrite(SRC, OUT, drop=tuple(new), new=new, store=tuple(new))
assert zipfile.ZipFile(OUT).testzip() is None; print(done)
