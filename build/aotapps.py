#!/usr/bin/env python3
"""compile every remaining program ahead of time; the class loader context is the one that Android 10's package manager computes"""
import os,re,subprocess,sys,glob,xml.etree.ElementTree as X
S="/home/claude/q/stage"; Z="/home/claude/zerda-q"; O="/home/claude/q/aot"
SPEED={"SystemUI","TouchWizHome_2017","SamsungIMEv3.5"}
lib={}; dep={}
for f in glob.glob(S+"/system/etc/permissions/*.xml")+glob.glob(S+"/system/vendor/etc/permissions/*.xml"):
    try: r=X.parse(f).getroot()
    except X.ParseError as e: print("xml",f,e); continue
    for l in r.iter("library"):
        lib[l.get("name")]=l.get("file"); dep[l.get("name")]=[x for x in (l.get("dependency") or "").split(":") if x]
bcp=set(re.search(r"BOOTCLASSPATH (\S+)",open(S+"/init.environ.rc").read()).group(1).split(":"))
def ctx(names):
    r=[]
    for n in names:
        p=lib.get(n)
        if not p: return None
        r.append("PCL["+p+"]"+(lambda d:"{"+d+"}" if d else "")(ctx(dep.get(n,[])) or ""))
    return "#".join(r)
def info(a):
    o=subprocess.run(["aapt","dump","badging",a],capture_output=True,text=True,errors="replace").stdout
    t=re.search(r"targetSdkVersion:'(\d+)'",o) or re.search(r"sdkVersion:'(\d+)'",o); t=int(t.group(1)) if t else 1
    u=re.findall(r"uses-library(?:-not-required)?:'([^']+)'",o); return re.search(r"package: name='([^']+)'",o).group(1),t,u
def main():
    ex={}
    for a in sorted(glob.glob(S+"/system/app/*/*.apk")+glob.glob(S+"/system/priv-app/*/*.apk")):
        d=a[len(S):]; n=os.path.basename(a)[:-4]; o=os.path.dirname(d)+"/oat/arm/"+n+".odex"
        if "classes.dex" not in subprocess.run(["unzip","-Z1",a],capture_output=True,text=True).stdout.split(): continue
        src=os.stat(a); st=O+o+".src"
        if os.path.exists(O+o) and os.path.exists(st) and open(st).read()=="%d %d"%(src.st_size,int(src.st_mtime)): continue
        pkg,t,u=info(a); u=[x for x in u if x in lib and lib[x] not in bcp]
        if t<=28: u=[x for x in ("android.hidl.manager-V1.0-java","android.hidl.base-V1.0-java") if x in lib]+[x for x in u if not x.startswith("android.hidl")]
        if t<28 and "org.apache.http.legacy" not in u and "org.apache.http.legacy" in lib: u.insert(0,"org.apache.http.legacy")
        c="PCL[]"+("{"+ctx(u)+"}" if u else "")
        r=subprocess.run(["bash",Z+"/aotmod.sh","speed" if n in SPEED else "quicken",a,d],env=dict(os.environ,CLC=c),capture_output=True,text=True).stdout
        ok=os.path.exists(O+o) and os.path.getsize(O+o[:-4]+'vdex')>64; print("ok " if ok else "FAIL",n,t,c if u else "",r[-150:].strip() if not ok else "",flush=True)
        if ok: open(st,"w").write("%d %d"%(src.st_size,int(src.st_mtime)))
if __name__=="__main__": main()
