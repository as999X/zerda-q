"""sym.py ROOT files...: which libraries and symbols each ELF file needs that ROOT does not have (search: vendor/lib, system/lib, runtime APEX)."""
import os,sys
from elftools.elf.elffile import ELFFile
from elftools.elf.dynamic import DynamicSection
R=sys.argv[1]; D=["system/vendor/lib","system/lib","system/lib/hw","system/vendor/lib/hw","system/vendor/lib/egl","system/lib/vndk-sp-29","system/apex/com.android.runtime.release/lib","system/apex/com.android.runtime.release/lib/bionic","system/apex/com.android.conscrypt/lib","system/apex/com.android.resolv/lib","system/lib/egl"]
C={}
def info(p):
    if p in C: return C[p]
    with open(p,"rb") as f:
        e=ELFFile(f); need=[];und={};dfn=set()
        for s in e.iter_sections():
            if isinstance(s,DynamicSection): need=[t.needed for t in s.iter_tags("DT_NEEDED")]
        d=e.get_section_by_name(".dynsym")
        if d:
            for y in d.iter_symbols():
                if not y.name: continue
                if y["st_shndx"]=="SHN_UNDEF":
                    und[y.name]=y["st_info"]["bind"]
                else: dfn.add(y.name)
    C[p]=(need,und,dfn); return C[p]
def find(n):
    for d in D:
        p=os.path.join(R,d,n)
        if os.path.exists(p): return p
def closure(p):
    seen={p};q=[p];miss=set()
    while q:
        x=q.pop(0)
        for n in info(x)[0]:
            f=find(n)
            if not f: miss.add((os.path.basename(x),n)); continue
            if f not in seen: seen.add(f); q.append(f)
    return seen,miss
if __name__=="__main__":
    ok=0
    for p in sys.argv[2:]:
        try: s,m=closure(p)
        except Exception as e: print("??",p,e); continue
        have=set().union(*[info(x)[2] for x in s]); bad=[]
        for x in s:
            if x!=p and "/vendor/" not in x: continue
            for n,b in info(x)[1].items():
                if b!="STB_WEAK" and n not in have: bad.append((os.path.basename(x),n))
        if not m and not bad: ok+=1; continue
        print("##",os.path.relpath(p,R)); 
        for a in sorted(m): print("   no library:",*a)
        for a in sorted(set(bad))[:14]: print("   no symbol:",*a)
        if len(bad)>14: print("   ...",len(bad))
    print("good:",ok,"of",len(sys.argv)-2)
