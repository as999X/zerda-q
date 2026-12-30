"""Settings > About tablet > Software information: the Zerda plate + "Zerda-Rom version" (as zerda-pie)"""
import sys,shutil,zipfile; sys.path[:0]=["/home/claude/oneui-goya","/home/claude/zerda-q"]; import apkedit,dexedit
A="/home/claude/q/t/system/priv-app/SecSettings/SecSettings.apk"; O="/home/claude/zerda-q/system/priv-app/SecSettings/SecSettings.apk"
def change(s):
    import os; os.makedirs(s+"/com/zerda",exist_ok=True)
    for n in ("ZerdaInfo","PlatePreference"): shutil.copy("/home/claude/zerda-q/smali/%s.smali"%n,s+"/com/zerda/")
    p=s+"/com/samsung/android/settings/deviceinfo/softwareinfo/OneUIVersionPreferenceController.smali"; t=open(p).read()
    k="    invoke-super {p0, p1}, Lcom/android/settingslib/core/AbstractPreferenceController;->displayPreference(Landroidx/preference/PreferenceScreen;)V\n"
    assert t.count(k)==1
    open(p,"w").write(t.replace(k,k+"\n    invoke-static {p1}, Lcom/zerda/ZerdaInfo;->add(Landroidx/preference/PreferenceScreen;)V\n"))
z=zipfile.ZipFile(A); n=dexedit.edit(z.read("classes2.dex"),change,added=2)
import os; os.makedirs(os.path.dirname(O),exist_ok=True)
apkedit.rewrite(A,O,new={"classes2.dex":n},store=("classes2.dex",)); print("SecSettings",len(n))
