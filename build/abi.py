"""abi.py OLDROOT NEWROOT vendor-files...: C++ classes whose virtual tables differ between the two systems and that a vendor file really uses."""
import os,sys,struct
from elftools.elf.elffile import ELFFile
import sym
OLD,NEW=sys.argv[1],sys.argv[2]
def vt(p):
    r={}
    with open(p,"rb") as f:
        e=ELFFile(f); ds=e.get_section_by_name(".dynsym"); syms=list(ds.iter_symbols()); byaddr={}
        for s in syms:
            if s.name and s["st_shndx"]!="SHN_UNDEF" and s["st_info"]["type"]=="STT_FUNC": byaddr.setdefault(s["st_value"]&~1,s.name)
        rel={}
        for n in (".rel.dyn",".rel.plt"):
            x=e.get_section_by_name(n)
            if x and x.header.sh_type=="SHT_REL":
                for q in x.iter_relocations(): rel[q["r_offset"]]=(q["r_info_type"],q["r_info_sym"])
        data=[(s["sh_addr"],s["sh_size"],s) for s in e.iter_sections() if s["sh_addr"] and s["sh_type"]=="SHT_PROGBITS"]
        def word(a):
            for b,z,s in data:
                if b<=a<b+z: return struct.unpack_from("<I",s.data(),a-b)[0]
            return 0
        for s in syms:
            if s.name.startswith("_ZTV") and s["st_shndx"]!="SHN_UNDEF" and s["st_size"]:
                l=[]
                for a in range(s["st_value"],s["st_value"]+s["st_size"],4):
                    q=rel.get(a)
                    if q is None: l.append(str(word(a)) if word(a)<4096 or word(a)>0xfffff000 else byaddr.get(word(a)&~1,"?"))
                    elif q[0]==23: l.append(byaddr.get(word(a)&~1,"local"))
                    else: l.append(syms[q[1]].name)
                r[s.name]=l
    return r
def table(root,dirs):
    t={}
    for d in dirs:
        D=os.path.join(root,d)
        if os.path.isdir(D):
            for n in sorted(os.listdir(D)):
                p=os.path.join(D,n)
                if n.endswith(".so") and os.path.isfile(p):
                    try:
                        for k,v in vt(p).items(): t.setdefault(k,(n,v))
                    except Exception as x: pass
    return t
o=table(OLD,["lib"]); n=table(NEW,["system/lib","system/apex/com.android.runtime.release/lib"])
print(len(o),len(n))
bad={}
norm=lambda v:[x for x in v]
for k in o:
    if k in n and o[k][1]!=n[k][1]: bad[k]=(o[k],n[k])
print("tables that differ:",len(bad))
import json; json.dump(bad,open("/home/claude/q/abi.json","w"))
for p in sys.argv[3:]:
    try: need,und,dfn=sym.info(p)
    except Exception: continue
    cls=set()
    for k in bad:
        c=k[4:]
        if k in und or k in dfn or any((c in s) for s in und if s.startswith(("_ZN","_ZTT","_ZTI","_ZTV","_ZNK","_ZTh"))): cls.add(k)
    if cls: print("##",os.path.relpath(p,NEW),len(cls),*sorted(cls)[:12])
