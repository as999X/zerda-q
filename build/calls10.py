"""calls10.py apk|jar...: methods, fields and classes of the framework that a program names and One UI 2 does not have (reads dex tables)"""
import struct,sys,zipfile,glob,pickle,os,re
T0="/home/claude/q/t/system/"; B=[T0+"framework/"+x for x in os.listdir(T0+"framework") if x.endswith(".jar")]+glob.glob(T0+"apex/*/javalib/*.jar")
def u4(b,o): return struct.unpack_from("<I",b,o)[0]
def uleb(b,p):
    r=s=0
    while 1:
        x=b[p]; p+=1; r|=(x&127)<<s; s+=7
        if x<128: return r,p
class Dex:
    def __init__(s,b):
        s.b=b; sn,so,tn,to,pn,po,fn,fo,mn,mo,cn,co=struct.unpack_from("<12I",b,56); s.so=so; s.c=(cn,co); s.m=(mn,mo); s.f=(fn,fo)
        s.T=[s.st(u4(b,to+4*i)) for i in range(tn)]; s.P=[]
        for i in range(pn):
            _,r,l=struct.unpack_from("<III",b,po+12*i); s.P.append("(%s)%s"%("".join(s.T[struct.unpack_from("<H",b,l+4+2*k)[0]] for k in range(u4(b,l))) if l else "",s.T[r]))
    def st(s,i):
        p=u4(s.b,s.so+4*i); _,p=uleb(s.b,p); return s.b[p:s.b.index(b"\0",p)].decode("utf8","replace")
    def M(s,i): c,p,n=struct.unpack_from("<HHI",s.b,s.m[1]+8*i); return s.T[c],s.st(n)+s.P[p]
    def F(s,i): c,t,n=struct.unpack_from("<HHI",s.b,s.f[1]+8*i); return s.T[c],s.st(n)+":"+s.T[t]
    def classes(s):
        b=s.b
        for i in range(s.c[0]):
            c,_,u,il,_,_,cd,_=struct.unpack_from("<8I",b,s.c[1]+32*i); ms=set(); fs=set(); ifs=[s.T[struct.unpack_from("<H",b,il+4+2*k)[0]] for k in range(u4(b,il))] if il else []
            if cd:
                n=[];p=cd
                for _ in range(4): x,p=uleb(b,p); n.append(x)
                for k,cnt in enumerate(n):
                    x=0
                    for _ in range(cnt):
                        y,p=uleb(b,p); _z,p=uleb(b,p); x+=y
                        if k<2: fs.add(s.F(x)[1])
                        else: _z,p=uleb(b,p); ms.add(s.M(x)[1])
            yield s.T[c],(s.T[u] if u!=0xffffffff else None,ifs,ms,fs)
def dexes(f):
    z=zipfile.ZipFile(f)
    for n in z.namelist():
        if re.fullmatch(r"classes\d*\.dex",n):
            b=z.read(n)
            if b[:4]==b"dex\n": yield Dex(b)
def rom():
    c="/home/claude/q/rom.pickle"
    if os.path.exists(c): return pickle.load(open(c,"rb"))
    D={}
    for f in B:
        for d in dexes(f):
            for k,v in d.classes(): D.setdefault(k,v)
    pickle.dump(D,open(c,"wb")); return D
def has(D,c,x,k):
    while c:
        if c not in D: return None
        s,i,m,f=D[c]
        if x in (m if k else f): return True
        r=[has(D,j,x,k) for j in i]
        if True in r: return True
        if None in r: return None
        c=s
    return False
if __name__=="__main__":
    D=rom(); print(len(D),"classes in the ROM")
    pre=re.compile(r"L(android|com/android/internal|java|javax|dalvik|libcore|com/samsung|com/sec|com/android/ims)/")
    for f in sys.argv[1:]:
        own=set(); L=list(dexes(f)); bad=set()
        for d in L: own|={k for k,_ in d.classes()}
        for d in L:
            for t in d.T:
                t=t.lstrip("[")
                if pre.match(t) and t not in D and t not in own and "/support/" not in t: bad.add("CLASS "+t)
            for k,n,g in ((1,d.m[0],d.M),(0,d.f[0],d.F)):
                for i in range(n):
                    c,x=g(i)
                    if c in own or c not in D: continue
                    if has(D,c,x,k) is False: bad.add(c+" "+x)
        print("##",os.path.basename(f),len(L),"dex,",len(bad),"missing"); [print("  ",x[:200]) for x in sorted(bad)[:int(os.environ.get("N","14"))]]
