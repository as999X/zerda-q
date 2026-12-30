#!/usr/bin/env python3
"""system.img + two start images -> touch installer. usage: pack.py system.img boot-plain.img boot-root.img OUT.zip [xz option]"""
import hashlib,os,struct,subprocess,sys,zipfile
H=os.path.dirname(os.path.abspath(__file__)); A="/home/claude/z/li/zip/META-INF/com/google/android/"; T="/home/claude/oneui-goya/templates/"
sysi,plain,root,out=sys.argv[1:5]; xz=os.environ.get("XZ_OUT","/mnt/z/system.xz")
def sha1(p):
    h=hashlib.sha1()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()
if not (os.path.exists(xz) and os.path.getmtime(xz)>os.path.getmtime(sysi)):
    with open(xz,"wb") as f: subprocess.run(["xz","-c","-T2","--block-size=64MiB","--check=crc32"]+(sys.argv[5:] or ["-6"])+[sysi],stdout=f,check=True)
info=dict(LENGTH=os.path.getsize(xz),PACKED=sha1(xz),RAW=os.path.getsize(sysi),SHA=sha1(sysi),BOOT_plain=sha1(plain),BOOT_root=sha1(root))
def go(off,real):
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        M="META-INF/com/google/android/"
        z.write(H+"/update-binary",M+"update-binary"); z.write(A+"update-binary-installer",M+"update-binary-installer"); z.write(H+"/aroma-config",M+"aroma-config"); z.write(H+"/updater-script",M+"updater-script")
        for r,_,fs in os.walk(A+"aroma"):
            for f in sorted(fs): p=os.path.join(r,f); z.write(p,M+os.path.relpath(p,A))
        z.write(H+"/zerda-q.sh","install/zerda-q.sh")
        for f in ("busybox","mkfs.f2fs"): z.write(T+f,"install/"+f)
        z.write("/home/claude/z/ar/aroma","install/aroma"); z.write(plain,"install/boot-plain.img"); z.write(root,"install/boot-root.img")
        z.writestr(zipfile.ZipInfo("install/info"),"OFFSET=%d%s\n"%(off," "*(10-len(str(off))))+"".join("%s=%s\n"%k for k in info.items()))
        p=z.fp.tell()
        if real: z.write(xz,"system.img.xz",zipfile.ZIP_STORED); h=z.getinfo("system.img.xz").header_offset
        else: h=p
    return h+30+len("system.img.xz")
o=go(0,False); go(o,True)
with open(out,"rb") as f, open(xz,"rb") as g: f.seek(o); assert f.read(4096)==g.read(4096)
print(out,os.path.getsize(out)>>20,"MiB, offset",o)
