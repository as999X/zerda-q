"""ver.py ROOT files...: like sym.py, but a symbol must also have the version that the file asks for (as Android's linker does)."""
import os,sys,subprocess,re
import sym; sym.R=sys.argv[1]
C={}
def tab(p):
    if p in C: return C[p]
    o=subprocess.run(["arm-linux-gnueabihf-readelf","-W","--dyn-syms",p],capture_output=True,text=True).stdout; d={};u=[];hv=False
    for l in o.replace("<OS specific>: 10","IFUNC").splitlines():
        a=l.split()
        if len(a)<8 or not a[0].endswith(":") : continue
        n=a[7]; b,_,v=n.partition("@"); v=v.lstrip("@")
        if a[6]=="UND":
            if a[4]!="WEAK": u.append((b,v))
        else: d.setdefault(b,set()).add(v); hv|=bool(v)
    C[p]=(d,u,hv); return C[p]
n=0
for p in sys.argv[2:]:
    s,m=sym.closure(p); bad=[]
    for b,v in tab(p)[1]:
        ok=False
        for x in s:
            if x==p: 
                continue
            d,_,hv=tab(x)
            if b in d and (not v or not hv or v in d[b]): ok=True; break
        if not ok: bad.append(b+("@"+v if v else ""))
    if bad or m: print(os.path.relpath(p,sys.argv[1]),*sorted(set(bad))[:12],m or "")
    else: n+=1
print("good:",n,"of",len(sys.argv)-2)
