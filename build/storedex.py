#!/usr/bin/env python3
"""programs of the system keep their dex files uncompressed in the APK: they are mapped straight from there and not kept a second time next to it"""
import os,sys,glob,re,zipfile; sys.path.insert(0,"/home/claude/oneui-goya"); import apkedit,slim
T=sys.argv[1]; a=b=n=0
for f in sorted(glob.glob(T+"/app/*/*.apk")+glob.glob(T+"/priv-app/*/*.apk")):
    if os.path.islink(f): continue
    z=zipfile.ZipFile(f); d=[i for i in z.infolist() if re.fullmatch(r"classes\d*\.dex",i.filename)]
    if not d or all(i.compress_type==0 for i in d): continue
    if slim.pinned(f): print("left alone (signed over the whole file):",os.path.basename(f)); continue
    data={i.filename:z.read(i) for i in d}; t=f+".new"; apkedit.rewrite(f,t,drop=tuple(data),new=data,store=tuple(data))
    y=zipfile.ZipFile(t); assert all(y.getinfo(k).compress_type==0 for k in data), f
    assert {i.filename:i.CRC for i in y.infolist()}=={i.filename:i.CRC for i in z.infolist()}, f
    assert y.testzip() is None
    a+=os.path.getsize(f); b+=os.path.getsize(t); n+=1; os.chmod(t,0o644); os.replace(t,f)
print(n,"programs,",a>>20,"->",b>>20,"MiB")
