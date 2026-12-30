#!/usr/bin/env python3
"""Zerda-Q: One UI 2.0 (Android 10) system + the vendor part of the SM-T110/T111. by zerda
build.py stage | image OUT | boot OUT"""
import sys,os,re,json,shutil,fnmatch,stat,subprocess,struct
sys.path.insert(0,"/home/claude/oneui-goya"); import oneui_goya as g
KERNEL="/home/claude/zk"; Z="/home/claude/zerda-q"; Q="/home/claude/q"; S=Q+"/stage"; T=Q+"/t"
def lines(f): return [l.split("#")[0].strip() for l in open(f) if l.split("#")[0].strip()]
def put(path,data,mode=0o644,uid=0,gid=0,label=None):
    p=S+path; os.makedirs(os.path.dirname(p),exist_ok=True)
    if os.path.lexists(p): os.remove(p)
    if isinstance(data,str) and os.path.isfile(data): shutil.copy2(data,p)
    else: open(p,"wb").write(data.encode() if isinstance(data,str) else data)
    EX[path]=[mode,uid,gid,label]
EX={}
def text(path): return open(S+path).read()
def rm(path):
    p=S+path
    if os.path.isdir(p) and not os.path.islink(p): shutil.rmtree(p)
    elif os.path.lexists(p): os.remove(p)
def stage():
    assert not [l for l in open("/proc/mounts") if T+"/system" in l.split()[1]], "something is still mounted in the tree"
    if os.path.isdir(S): shutil.rmtree(S)
    os.makedirs(S)
    for n in sorted(os.listdir(T)):
        if n in ("q","proc","apex","dev"): continue
        subprocess.run(["cp","-al",T+"/"+n,S+"/"+n],check=True)
    for d in "acct apex cache config data debug_ramdisk dev efs mnt oem proc storage sys metadata".split(): os.makedirs(S+"/"+d,exist_ok=True)
    import glob
    # 1. removed programs (same list as zerda-pie, plus the names that One UI 2 gave them)
    n=size=0
    for f in ("/home/claude/oneui-goya/config/debloat.txt",Z+"/debloat.txt"):
        for pat in lines(f):
            if pat.startswith("!"): continue
            for p in glob.glob(S+"/system/"+pat):
                rel=p[len(S+"/system/"):]
                if any(fnmatch.fnmatch(rel,k) for k in KEEP): continue
                for r,_,fs in os.walk(p) if os.path.isdir(p) and not os.path.islink(p) else [(os.path.dirname(p),0,[os.path.basename(p)])]:
                    size+=sum(os.path.getsize(os.path.join(r,x)) for x in fs if os.path.isfile(os.path.join(r,x)))
                n+=1; rm(p[len(S):])
    # a library that a remaining file needs comes back
    sys.path.insert(0,Z); import sym; back=1; tot=0
    def elfs():
        for r,_,fs in os.walk(S+"/system"):
            for x in fs:
                f=os.path.join(r,x)
                if os.path.isfile(f) and not os.path.islink(f) and open(f,"rb").read(4)==b"\x7fELF": yield f
    need={}
    for f in elfs():
        for l in sym.info(f)[0]: need.setdefault(l,f)
    q=list(need)
    while q:
        l=q.pop(); a=T+"/system/lib/"+l; b=S+"/system/lib/"+l
        if os.path.isfile(a) and not os.path.lexists(b): os.link(a,b); tot+=1; q+=[x for x in sym.info(a)[0]]
    print("removed",n,"entries,",size>>20,"MiB; libraries put back:",tot)
    for f in glob.glob(S+"/system/etc/*fonts*.xml"):      # fonts that are not there any more
        t=open(f,errors="replace").read(); have=set(os.listdir(S+"/system/fonts")); u=re.sub(r"[ \t]*<font\b[^>]*>\s*([^<\s]+)\s*(?:<axis[^>]*/>\s*)*</font>[ \t]*\n?",lambda m:m.group(0) if m.group(1) in have else "",t)
        u=re.sub(r"[ \t]*<family\b[^>]*>\s*</family>[ \t]*\n?","",u)
        if u!=t: put(f[len(S):],u)
    for k in "drivers/bluetooth/btmrvl drivers/bluetooth/btmrvl_sdio drivers/media/platform/coda/coda drivers/media/v4l2-core/v4l2-mem2mem drivers/net/wireless/marvell/mwifiex/mwifiex drivers/net/wireless/marvell/mwifiex/mwifiex_sdio".split():
        o="/tmp/mod.ko"; subprocess.run(["arm-linux-gnueabihf-strip","--strip-debug","-o",o,KERNEL+"/"+k+".ko"],check=True); put("/system/vendor/lib/modules/"+os.path.basename(k)+".ko",open(o,"rb").read())
    put("/system/vendor/lib/modules/goya_ramoc.ko",Z+"/ramoc/goya_ramoc.ko")     # RAM clock, loaded only when asked (zerda-oc.sh)
    # Samsung's alarm list and the default alarm look in "alarms"; the S4 port keeps the sound with the ringtones
    os.makedirs(S+"/system/media/audio/alarms",exist_ok=True); os.link(S+"/system/media/audio/ringtones/Morning_Glory.ogg",S+"/system/media/audio/alarms/Morning_Glory.ogg")
    e=S+"/system/fonts/NotoColorEmoji.ttf"; os.unlink(e); os.symlink("SamsungColorEmoji.ttf",e)     # 9 MB; fonts.xml names only Samsung's
    for a,b in dict(sdcard="/storage/self/primary",init="/system/bin/init",bin="/system/bin",etc="/system/etc",charger="/system/bin/charger",d="/sys/kernel/debug",bugreports="/data/user_de/0/com.android.shell/files/bugreports").items():
        os.unlink(S+"/"+a); os.symlink(b,S+"/"+a)       # from the root, as Android has them: Magisk's first stage follows /sdcard before the root is changed
    # 2. start-up
    V="/system/vendor"
    for n in "init.pxa988.rc init.pxa988.usb.rc init.goyawifi.rc".split(): put(V+"/etc/init/hw/"+n,Z+"/vendor/"+n)
    put(V+"/etc/seccomp_policy/mediaextractor_sec.policy",Z+"/vendor/etc/seccomp_policy/mediaextractor_sec.policy")   # a detached thread ends with this call
    put(V+"/etc/fstab.pxa988",Z+"/vendor/fstab.pxa988"); put("/ueventd.pxa988.rc",Z+"/vendor/ueventd.pxa988.rc")
    for n in "etc/passwd etc/group etc/floating_feature.xml etc/vintf/compatibility_matrix.xml etc/selinux/plat_pub_versioned.cil etc/selinux/plat_sepolicy_vers.txt etc/selinux/precompiled_sepolicy etc/selinux/precompiled_sepolicy.plat_sepolicy_and_mapping.sha256 etc/selinux/precompiled_sepolicy.product_sepolicy_and_mapping.sha256 etc/selinux/selinux_denial_metadata etc/selinux/vendor_file_contexts etc/selinux/vendor_hwservice_contexts etc/selinux/vendor_mac_permissions.xml etc/selinux/vendor_property_contexts etc/selinux/vendor_seapp_contexts etc/selinux/vendor_sepolicy.cil etc/selinux/vndservice_contexts".split():
        put(V+"/"+n,Q+"/s4vendor/"+n)
    put(V+"/etc/selinux/vendor_file_contexts",text(V+"/etc/selinux/vendor_file_contexts").rstrip("\n")+"\n"+open(Z+"/vendor/file_contexts").read())
    m=text(V+"/etc/vintf/manifest.xml")
    for a in ("audio","audio.effect"): m=re.sub(r"(<name>android\.hardware\.%s</name>.*?<version>)4\.0(</version>)"%re.escape(a),r"\g<1>2.0\2",m,count=1,flags=re.S); m=re.sub(r"<fqname>@4\.0::(IDevicesFactory|IEffectsFactory)",r"<fqname>@2.0::\1",m)
    a=open(Q+"/s4vendor/etc/vintf/manifest.xml").read(); add=re.search(r"\s*<hal[^>]*>\s*<name>vendor\.samsung\.hardware\.health</name>.*?</hal>",a,re.S).group(0)
    m=re.sub(r"\s*<hal[^>]*>\s*<name>vendor\.samsung\.hardware\.(?:exthealth|wifi\.supplicant)</name>.*?</hal>","",m,flags=re.S)
    h=re.search(r"\s*<hal[^>]*>\s*<name>android\.hardware\.health</name>.*?</hal>",a,re.S).group(0); assert "sehhealth" in h
    m=re.sub(r"\s*<hal[^>]*>\s*<name>android\.hardware\.health</name>.*?</hal>",lambda k:h,m,flags=re.S); m=m.replace("</hal>",add and "</hal>"+add,1)
    put(V+"/etc/vintf/manifest.xml",m)
    # a group that this system does not know becomes -1; kernels from 4.9 refuse it, and no program with that permission starts
    import glob
    for f in glob.glob(S+"/system/etc/permissions/*.xml"):
        t=open(f,errors="surrogateescape").read(); u=re.sub(r'\s*<group gid="vendor_secdir"\s*/>',"",t)
        if u!=t: put(f[len(S):],u.encode("utf8","surrogateescape")); print("unknown group taken out of",os.path.basename(f))
    # 3. properties: the device's own values
    dev=dict(l.strip().split("=",1) for l in open(Q+"/v9/build.prop") if "=" in l and l[0]!="#")
    b=text(V+"/build.prop"); b=re.sub(r"(?m)^ro\.vendor\.build\.version\.(sdk|release)=.*$",lambda k:"ro.vendor.build.version.%s=%s"%(k.group(1),{"sdk":"29","release":"10"}[k.group(1)]),b); b=re.sub(r"(?m)^ro\.product\.vendor\.model=.*\n","",b); put(V+"/build.prop",b)      # goya-early.sh sets the model
    fp=[l.split("=",1)[1] for l in lines(Z+"/props.txt") if l.startswith("ro.build.fingerprint=")][0]; put(V+"/build.prop",re.sub(r"(?m)^ro\.vendor\.build\.fingerprint=.*$","ro.vendor.build.fingerprint="+fp,text(V+"/build.prop")))
    p=text("/system/build.prop"); drop=lines(Z+"/props-drop.txt")+[l.split("=",1)[0] for l in lines(Z+"/props.txt")]; out=[]     # the first of two ro. lines would win
    for l in p.splitlines():
        k=l.split("=",1)[0]
        if "=" in l and l[0]!="#" and any(fnmatch.fnmatch(k,x) for x in drop): continue
        out.append(l)
    out+=["","# Zerda-Q: SM-T110 / SM-T111"]+lines(Z+"/props.txt"); put("/system/build.prop","\n".join(out)+"\n",0o600 if False else 0o644)
    # 4. our own files
    o=Z+"/system"
    for r,_,fs in os.walk(o):
        for f in fs:
            rel="/system"+os.path.join(r,f)[len(o):]; put(rel,os.path.join(r,f),0o755 if "/bin/" in rel else 0o644)
    A=Q+"/aot"
    for A in [Q+"/aot"]+([Q+"/test/aot"] if os.environ.get("TEST") else []):
      if A!=Q+"/aot": put("/system/framework/services.jar",Q+"/test/services.jar"); print("TEST BUILD for the emulator only")
      for r,_,fs in os.walk(A+"/system"):      # compiled ahead of time (aotmod.sh); the apk or jar has to be there
        for f in fs:
            if f.endswith(".src"): continue
            rel=os.path.join(r,f)[len(A):]; b=os.path.dirname(os.path.dirname(os.path.dirname(rel)))+"/"+f.rsplit(".",1)[0]
            if os.path.exists(S+b+".apk") or os.path.exists(S+b+".jar"): put(rel,os.path.join(r,f))
    # 5. camera: One UI 2 asks for Samsung's own provider interface; this device's HAL gives Android's (2.4)
    L="/system/lib/"
    def swap(f,old,new,at=None):
        d=bytearray(open(T+L+f,"rb").read())
        if at is None: assert d.count(old)==1,(f,old); at=d.index(old)
        assert d[at:at+len(old)]==old,(f,hex(at),bytes(d[at:at+len(old)]))
        d[at:at+len(new)]=new; return d
    f="vendor.samsung.hardware.camera.provider@3.0.so"
    a=b"vendor.samsung.hardware.camera.provider@3.0::ISehCameraProvider\0"; b=b"android.hardware.camera.provider@2.4::ICameraProvider\0"
    put(L+f,bytes(swap(f,a,b.ljust(len(a),b"\0"))))
    f="libcamerahardwareinterface.so"
    def off(va):
        for l in subprocess.run(["arm-linux-gnueabihf-readelf","-lW",T+L+f],capture_output=True,text=True).stdout.splitlines():
            x=l.split()
            if x and x[0]=="LOAD" and int(x[2],16)<=va<int(x[2],16)+int(x[4],16): return va-int(x[2],16)+int(x[1],16)
    d=swap(f,b"\x03\x6d",b"\xc3\x6b",off(0x28ad2))       # sehGetCameraIdList -> getCameraIdList
    at=off(0x25d6e); assert d[at:at+2]==b"\xcf\xd0"; d[at:at+2]=b"\xcf\xe7"      # notifyDeviceStateChange: not in 2.4, an unchecked error ends the process
    put(L+f,bytes(d))
    # video: /system/lib is searched before /vendor/lib, so the S4's Exynos plugin was loaded instead of the CODA7542 one
    assert os.path.exists(S+V+"/lib/libstagefrighthw.so"); rm(L+"libstagefrighthw.so")
    # easter egg stripes: GC1000 does not repeat odd-sized textures. Only the extension's NAME is changed, so Skia tiles by itself;
    # Mesa's own flag stays, OpenGL ES 2.0 needs it (hiding it with MESA_EXTENSION_OVERRIDE gave a black screen)
    f=V+"/lib/dri/gallium_dri.so"; d=open(S+f,"rb").read(); k=b"GL_OES_texture_npot\0"; assert d.count(k)==1,d.count(k)
    put(f,d.replace(k,b"GL_OES_texture_npoX\0"),0o644)
    # the S4's name
    for p in ("/system/etc/floating_feature.xml",V+"/etc/floating_feature.xml"):
        t=text(p); assert ">Galaxy S4<" in t,p; put(p,t.replace(">Galaxy S4<",">Galaxy Tab 3 Lite<"))
    json.dump(EX,open(Q+"/extra.json","w"))
    print("stage:",sum(os.lstat(os.path.join(r,f)).st_size for r,_,fs in os.walk(S) for f in fs)>>20,"MiB")
KEEP=set()
def contexts(*files):
    r=[]
    for f in files:
        for l in open(f):
            a=l.split("#")[0].split()
            if len(a)>=2: r.append((re.compile("^"+a[0]+"$"),a[1] if len(a)==3 else "",a[-1],bool(re.search(r"[.^$?*+|\[({]",a[0].replace(r"\.","")))))
    r.sort(key=lambda x:not x[3]); return r      # exact names last, the last match wins
def label(c,path,isdir):
    l=None
    for rx,t,ctx,_ in c:
        if (t=="--" and isdir) or (t=="-d" and not isdir): continue
        if rx.match(path): l=ctx
    return l
def metadata():
    m0=json.load(open(Q+"/meta.json")); lab=json.load(open(Q+"/labels.json")); ex=json.load(open(Q+"/extra.json")); v9=json.load(open(Q+"/v9meta.json"))
    pol=open(Q+"/t/sepolicy","rb").read(); sc=S+"/system/vendor/etc/selinux/vendor_file_contexts"
    fc=contexts(S+"/system/etc/selinux/plat_file_contexts",sc); meta={}; odd=set()
    for r,ds,fs in os.walk(S):
        for n in ["."]+fs+[d for d in ds if os.path.islink(os.path.join(r,d))]:
            f=r if n=="." else os.path.join(r,n); p=f[len(S):] or "/"; st=os.lstat(f); isd=stat.S_ISDIR(st.st_mode); isl=stat.S_ISLNK(st.st_mode)
            vend=p.startswith("/system/vendor/"); real=p.replace("/system/vendor","/vendor",1) if vend else p
            if p in ex: mode,uid,gid,l=ex[p]; x={}
            elif vend and "/vendor"+p[len("/system/vendor"):] in v9: a=v9["/vendor"+p[len("/system/vendor"):]]; mode,uid,gid,l,x=a[0]&0o7777,a[1],a[2],None,{k:bytes.fromhex(h) for k,h in a[3].items() if k=="security.capability"}
            elif p in m0 and not vend: a=m0[p]; mode,uid,gid,l,x=a[1],a[2],a[3],None,{}
            else: mode,uid,gid,l,x=(0o755 if isd or "/bin/" in p else 0o644),0,(2000 if vend and (isd or "/bin/" in p) else 0),None,{}
            l=l or label(fc,real,isd)
            if not vend and p in lab and p not in ex: l=lab[p]
            if not l: l="u:object_r:vendor_file:s0" if vend else "u:object_r:system_file:s0" if p.startswith("/system") else "u:object_r:rootfs:s0"
            t=l.split(":")[2].encode()
            if t+b"\0" not in pol and t not in pol: odd.add((p,l)); l="u:object_r:vendor_file:s0"
            if p=="/system/bin/run-as": x={"security.capability":bytes.fromhex("01000002c000000000000000"+"0000000000000000")}
            x["security.selinux"]=l.encode()+b"\0"
            meta[p]={"mode":(stat.S_IFDIR if isd else stat.S_IFLNK|0o777 if isl else stat.S_IFREG)|(0o777 if isl else mode),"uid":uid,"gid":gid,"xattr":x}
    if odd: print("types unknown to the policy:",sorted(odd)[:10])
    return meta
def services(meta):
    """a service whose program has no *_exec label is refused by init"""
    import glob; bad=[]
    for f in glob.glob(S+"/*.rc")+glob.glob(S+"/system/etc/init/*.rc")+glob.glob(S+"/system/vendor/etc/init/**/*.rc",recursive=True):
        svc=None; sl=False; L=open(f,errors="replace").read().replace("\\\n"," ").splitlines()+["on end"]
        for l in L:
            a=l.split()
            if not a or a[0][0]=="#": continue
            if a[0] in("on","service","import"):
                if svc:
                    b=svc[2].replace("/vendor/","/system/vendor/",1) if svc[2].startswith("/vendor/") else svc[2]
                    b="/system"+b if b.startswith("/bin/") else b
                    if b not in meta: bad.append(("missing",svc[1],svc[2],os.path.basename(f)))
                    elif not sl and stat.S_ISREG(meta[b]["mode"]) and b"_exec:" not in meta[b]["xattr"]["security.selinux"]: bad.append(("no exec label",svc[1],svc[2],meta[b]["xattr"]["security.selinux"].decode()))
                svc=a if a[0]=="service" and len(a)>2 else None; sl=False
            elif a[0]=="seclabel": sl=True
    return bad
if __name__=="__main__":
    c=sys.argv[1]
    if c=="stage": stage()
    if c=="check":
        for b in services(metadata()): print(*b)
    if c=="boot":
        b=g.bootimg_unpack(open("/tmp/sl/boot-019.img","rb").read()); I=Q+"/s4rd"
        shutil.copyfile(Z+"/vendor/fstab.pxa988","/mnt/z/fstab"); W="/mnt/z/rd"; shutil.rmtree(W,ignore_errors=True); os.makedirs(W)
        for d in ("proc","mnt","dev","sys","debug_ramdisk","apex"): os.makedirs(W+"/"+d)
        shutil.copy(I+"/init",W+"/init"); os.chmod(W+"/init",0o750); shutil.copyfile(Z+"/vendor/fstab.pxa988",W+"/fstab.pxa988")
        r=subprocess.run("find . | sort | cpio -o -H newc -R 0:0 --quiet | gzip -9n",shell=True,cwd=W,capture_output=True).stdout
        z,d=g.split_zimage(b["kernel"]); open("/mnt/z/dtb","wb").write(d); a=g.fdt_bootargs(d,"/mnt/z")
        if "audit=0" not in a: a+=" audit=0"       # the policy only reports here; thousands of its messages kept logd busy during the start
        if "zram.num_devices" not in a: a+=" zram.num_devices=2"
        z=open(KERNEL+"/arch/arm/boot/zImage","rb").read()
        n=struct.unpack_from(">I",d,4)[0]; new=open(KERNEL+"/arch/arm/boot/dts/pxa986-samsung-goyawifi.dtb","rb").read(); open("/mnt/z/dtb1","wb").write(new); g.fdt_set_bootargs("/mnt/z/dtb1",a); nd=open("/mnt/z/dtb1","rb").read(); b["kernel"]=z+nd+d[n:]; b["cmdline"]=a.encode(); print("dtb",n,len(nd),"rest",len(d)-n)
        b["ramdisk"]=r; o=g.bootimg_pack(b); o+=bytes(-len(o)%4096); open(sys.argv[2],"wb").write(o); print("boot",len(o),"ramdisk",len(r))
    if c=="image":
        m=metadata(); 
        for b in services(m): print(*b)
        g.ext4_build(S,m,sys.argv[2],380160*4096)
        # read-only system: no journal, 32 MB more for the owner (Google package)
        subprocess.run(["tune2fs","-O","^has_journal",sys.argv[2]],check=True,capture_output=True)
        subprocess.run(["e2fsck","-fy",sys.argv[2]],capture_output=True)
        subprocess.run(["e2fsck","-fn",sys.argv[2]],check=True,capture_output=True)
