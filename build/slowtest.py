"""TEST ONLY: services.jar whose watchdog waits 20 minutes, for the slow emulator. Never in the flash zip."""
import sys,re,glob,zipfile; sys.path[:0]=["/home/claude/oneui-goya","/home/claude/zerda-q"]; import apkedit,dexedit
def change(s):
    n=0
    for p in glob.glob(s+"/com/android/server/Watchdog*.smali"):
        t=open(p).read(); u=re.sub(r"(const-wide(?:/16|/32)? \w+, )0x(ea60|7530)\b",lambda m:"const-wide/32 "+m.group(1).split(" ")[1]+" "+("0x124f80" if m.group(2)=="ea60" else "0x927c0"),t)
        if u!=t: n+=1; open(p,"w").write(u); print(p.split("/")[-1],len(re.findall("0x124f80|0x927c0",u)))
    assert n
a,b=sys.argv[1:]; z=zipfile.ZipFile(a)
import struct
def defines(d,name):
    import subprocess; return False
n=dexedit.edit(z.read("classes.dex"),change); apkedit.rewrite(a,b,new={"classes.dex":n},store=("classes.dex",))
