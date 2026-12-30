"""take a dex apart, let a function change its smali files, put it together again and check that nothing was lost"""
import struct,subprocess,tempfile
J="/home/claude/sigspoof/"
def counts(d): return struct.unpack_from("<I",d,96)[0],struct.unpack_from("<I",d,32)[0]
def edit(dex,change,api=29,added=0):
    with tempfile.TemporaryDirectory(dir="/tmp",prefix="zq-") as w:
        open(w+"/a.dex","wb").write(dex)
        subprocess.run(["java","-Xmx1500m","-jar",J+"baksmali.jar","d",w+"/a.dex","-o",w+"/s","-a",str(api),"-j","1"],check=True,capture_output=True)
        change(w+"/s")
        r=subprocess.run(["java","-Xmx1500m","-jar",J+"smali.jar","a",w+"/s","-o",w+"/b.dex","-a",str(api),"-j","1"],capture_output=True,text=True)
        n=open(w+"/b.dex","rb").read(); e="\n".join(l for l in r.stderr.splitlines() if "Picked up" not in l)
        assert r.returncode==0 and not e, e[:1500]
        assert counts(n)==(counts(dex)[0]+added,len(n)), (counts(dex),counts(n),len(n))
        return n
