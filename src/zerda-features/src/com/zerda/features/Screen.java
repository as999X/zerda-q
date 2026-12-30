package com.zerda.features;

import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.preference.EditTextPreference;
import android.preference.MultiSelectListPreference;
import android.preference.Preference;
import android.widget.Toast;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.FileReader;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;

/** Lower resolution for chosen programs (the interface keeps its size) and resources for a heavy program.
 *  Settings go to focus.conf; zerda-focus.sh (a service) reads it. Everything is off until switched on. by zerda */
public class Screen extends Page {
    static final String[] MODE = {"p480", "p360", "p280", "pct", "man"};
    static final int[] SENS = {25, 35, 50};
    static final String[] HEAVY = {"never", "ask", "auto"};
    boolean res = false, gl = false;
    String mode = "pct", man = "";
    int pct = 50, sens = 35;
    String heavy = "never";
    final java.util.Set<String> apps = new HashSet<String>();

    File conf() { return new File(getFilesDir(), "focus.conf"); }

    static int at(String[] a, String v) { for (int i = 0; i < a.length; i++) if (a[i].equals(v)) return i; return 0; }
    static int at(int[] a, int v) { for (int i = 0; i < a.length; i++) if (a[i] == v) return i; return 0; }

    void fill() {
        load();
        group(R.string.g_res);
        toggle(R.string.res, R.string.res_d, res, new Set() { public void to(int i) { res = i == 1; save(); } });
        list(R.string.res_mode, new CharSequence[] {"480p", "360p", "280p", getString(R.string.res_pct), getString(R.string.res_man)}, at(MODE, mode),
            new Set() { public void to(int i) { mode = MODE[i]; save(); } });
        CharSequence[] p = new CharSequence[16];
        for (int i = 0; i < 16; i++) p[i] = (25 + 5 * i) + "%";
        list(R.string.res_pct, p, Math.max(0, Math.min(15, (pct - 25) / 5)), new Set() { public void to(int i) { pct = 25 + 5 * i; save(); } });
        final EditTextPreference m = new EditTextPreference(this);
        m.setPersistent(false);
        m.setTitle(R.string.res_man);
        m.setDialogTitle(R.string.res_man_d);
        m.setSummary(man.length() > 0 ? man : getString(R.string.res_man_d));
        m.setText(man);
        m.setOnPreferenceChangeListener(new Preference.OnPreferenceChangeListener() {
            public boolean onPreferenceChange(Preference x, Object o) {
                String v = ((String) o).trim().toLowerCase().replace('*', 'x').replace(" ", "");
                if (!v.matches("[0-9]{3,4}x[0-9]{3,4}")) { Toast.makeText(Screen.this, R.string.res_man_bad, Toast.LENGTH_LONG).show(); return false; }
                man = v; m.setSummary(v); save(); return true;
            }
        });
        in.addPreference(m);
        toggle(R.string.res_gl, R.string.res_gl_d, gl, new Set() { public void to(int i) { gl = i == 1; save(); } });
        in.addPreference(appList());
        note(R.string.res_d2);

        group(R.string.g_heavy);
        list(R.string.heavy, new CharSequence[] {getString(R.string.heavy_never), getString(R.string.heavy_ask), getString(R.string.heavy_auto)}, at(HEAVY, heavy),
            new Set() { public void to(int i) { heavy = HEAVY[i]; save(); } });
        note(R.string.heavy_d);
        list(R.string.sens, new CharSequence[] {getString(R.string.sens_l), getString(R.string.sens_m), getString(R.string.sens_h)}, at(SENS, sens),
            new Set() { public void to(int i) { sens = SENS[i]; save(); } });
    }

    MultiSelectListPreference appList() {
        PackageManager pm = getPackageManager();
        Intent it = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
        final List<String[]> l = new ArrayList<String[]>();
        java.util.Set<String> seen = new HashSet<String>();
        for (ResolveInfo r : pm.queryIntentActivities(it, 0)) {
            String pkg = r.activityInfo.packageName;
            if (seen.add(pkg)) l.add(new String[] {r.loadLabel(pm).toString(), pkg});
        }
        Collections.sort(l, new Comparator<String[]>() { public int compare(String[] a, String[] b) { return a[0].compareToIgnoreCase(b[0]); } });
        CharSequence[] e = new CharSequence[l.size()], v = new CharSequence[l.size()];
        for (int i = 0; i < e.length; i++) { e[i] = l.get(i)[0]; v[i] = l.get(i)[1]; }
        MultiSelectListPreference p = new MultiSelectListPreference(this);
        p.setPersistent(false);
        p.setTitle(R.string.res_apps);
        p.setDialogTitle(R.string.res_apps);
        p.setEntries(e);
        p.setEntryValues(v);
        p.setValues(apps);
        p.setSummary(getString(R.string.res_apps_n, apps.size()));
        p.setOnPreferenceChangeListener(new Preference.OnPreferenceChangeListener() {
            @SuppressWarnings("unchecked")
            public boolean onPreferenceChange(Preference x, Object o) {
                apps.clear(); apps.addAll((java.util.Set<String>) o);
                x.setSummary(getString(R.string.res_apps_n, apps.size())); save(); return true;
            }
        });
        return p;
    }

    void note(int t) {
        Preference p = new Preference(this);
        p.setSummary(t);
        p.setSelectable(false);
        in.addPreference(p);
    }

    void load() {
        try {
            BufferedReader r = new BufferedReader(new FileReader(conf()));
            for (String s; (s = r.readLine()) != null; ) {
                int e = s.indexOf('=');
                if (e < 1) continue;
                String k = s.substring(0, e), v = s.substring(e + 1);
                try {
                    if (k.equals("RES")) res = v.equals("1");
                    if (k.equals("MODE")) mode = MODE[at(MODE, v)];
                    if (k.equals("PCT")) pct = Math.max(25, Math.min(100, Integer.parseInt(v)));
                    if (k.equals("MAN")) man = v;
                    if (k.equals("GL")) gl = v.equals("1");
                    if (k.equals("APPS")) for (String a : v.split(",")) if (a.length() > 0) apps.add(a);
                    if (k.equals("HEAVY")) heavy = HEAVY[at(HEAVY, v)];
                    if (k.equals("SENS")) sens = SENS[at(SENS, Integer.parseInt(v))];
                } catch (RuntimeException x) { }
            }
            r.close();
        } catch (Exception e) { }
    }

    void save() {
        try {
            StringBuilder a = new StringBuilder();
            for (String s : apps) a.append(a.length() > 0 ? "," : "").append(s);
            File n = new File(getFilesDir(), "focus.conf.new");
            FileOutputStream o = new FileOutputStream(n);
            o.write(("RES=" + (res ? 1 : 0) + "\nMODE=" + mode + "\nPCT=" + pct + "\nMAN=" + man + "\nGL=" + (gl ? 1 : 0)
                + "\nAPPS=" + a + "\nHEAVY=" + heavy + "\nSENS=" + sens + "\n").getBytes());
            o.getFD().sync();
            o.close();
            if (!n.renameTo(conf())) throw new java.io.IOException("rename");
            conf().setReadable(true, false);
        } catch (Exception e) {
            Toast.makeText(this, getString(R.string.not_saved) + ": " + e.getMessage(), Toast.LENGTH_LONG).show();
        }
    }
}
