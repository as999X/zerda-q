#!/usr/bin/env python3
"""One UI 2's launcher shows its Wallpapers button only when Samsung's dressroom program exists, and the port has none:
look for com.zerda.wallpaper instead (one string in ThemesButton, nothing else)"""
import sys, zipfile, re, glob; sys.path.insert(0, "/home/claude/oneui-goya"); sys.path.insert(0, "/home/claude/zerda-q"); import apkedit, dexedit
SRC = "/home/claude/q/t/system/priv-app/TouchWizHome_2017/TouchWizHome_2017.apk"
OUT = "/home/claude/zerda-q/system/priv-app/TouchWizHome_2017/TouchWizHome_2017.apk"
def change(d):
    f = glob.glob(d + "/com/android/homescreen/pageedit/ThemesButton.smali"); assert len(f) == 1
    t = open(f[0]).read(); old = '"com.samsung.android.app.dressroom"'; assert t.count(old) >= 1, t.count(old); print("uses of the string:", t.count(old))
    open(f[0], "w").write(t.replace(old, '"com.zerda.wallpaper"'))
z = zipfile.ZipFile(SRC); names = [n for n in z.namelist() if re.fullmatch(r"classes\d*\.dex", n)]
hit = [n for n in names if b"Lcom/android/homescreen/pageedit/ThemesButton;" in z.read(n) and b"com.samsung.android.app.dressroom" in z.read(n)]
assert len(hit) == 1, hit
new = {n: z.read(n) for n in names}; new[hit[0]] = dexedit.edit(new[hit[0]], change, api=29)
apkedit.rewrite(SRC, OUT, drop=tuple(new), new=new, store=tuple(new))
assert zipfile.ZipFile(OUT).testzip() is None; print("patched", hit[0])
