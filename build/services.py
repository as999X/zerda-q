"""services.jar: microG shows the signature that it declares (smali/FakeSignature.smali says who may and who may not)"""
import sys,shutil,zipfile; sys.path[:0]=["/home/claude/oneui-goya","/home/claude/zerda-q"]; import apkedit,dexedit
def change(s):
    p=s+"/com/android/server/pm/PackageManagerService.smali"; t=open(p).read(); i=t.index("PackageParser;->generatePackageInfo("); k="    :cond_88\n"; j=t.index(k,i); assert t[i:j].count("\n")<14
    open(p,"w").write(t[:j]+k+"    move-object/from16 v5, v18\n    invoke-static {v5, v2, v13}, Lcom/android/server/pm/FakeSignature;->apply(Landroid/content/pm/PackageParser$Package;Landroid/content/pm/PackageInfo;Ljava/util/Set;)Landroid/content/pm/PackageInfo;\n    move-result-object v2\n\n"+t[j+len(k):])
    shutil.copy("/home/claude/oneui-goya/smali/FakeSignature.smali",s+"/com/android/server/pm/")
a,b=sys.argv[1:]; n=dexedit.edit(zipfile.ZipFile(a).read("classes2.dex"),change,added=1)
apkedit.rewrite(a,b,new={"classes2.dex":n},store=("classes2.dex",)); print("services.jar",len(n))
