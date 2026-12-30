package com.zerda.features;

import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.graphics.drawable.Drawable;
import android.preference.SwitchPreference;
import android.widget.Toast;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.FileReader;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;

/** Programs that zerda-memd must not freeze: awake.txt, one package in a line; read again at once. by zerda */
public class Awake extends Page {
    static class App implements Comparable<App> {
        String name, pkg;
        Drawable icon;
        public String toString() { return name; }
        public int compareTo(App o) { return name.compareToIgnoreCase(o.name); }
    }
    final HashSet<String> on = new HashSet<String>();
    final ArrayList<App> all = new ArrayList<App>();

    void fill() {
        try {
            BufferedReader r = new BufferedReader(new FileReader(new File(getFilesDir(), "awake.txt")));
            for (String s; (s = r.readLine()) != null; ) if (s.length() > 0) on.add(s);
            r.close();
        } catch (Exception e) { }
        PackageManager pm = getPackageManager();
        List<ResolveInfo> l = pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0);
        HashSet<String> seen = new HashSet<String>();
        for (ResolveInfo i : l) {
            App a = new App();
            a.pkg = i.activityInfo.packageName;
            a.name = String.valueOf(i.activityInfo.applicationInfo.loadLabel(pm));
            if (seen.add(a.pkg)) { a.icon = i.activityInfo.applicationInfo.loadIcon(pm); all.add(a); }
        }
        Collections.sort(all);
        group(R.string.awake_d);
        for (final App x : all) {
            SwitchPreference p = toggle(R.string.app, 0, on.contains(x.pkg), new Set() {
                public void to(int i) { if (i == 1) on.add(x.pkg); else on.remove(x.pkg); save(); }
            });
            p.setTitle(x.name);
            p.setIcon(x.icon);
        }
    }

    void save() {
        try {
            StringBuilder s = new StringBuilder();
            for (String x : on) s.append(x).append('\n');
            File n = new File(getFilesDir(), "awake.new");
            FileOutputStream o = new FileOutputStream(n);
            o.write(s.toString().getBytes());
            o.close();
            if (!n.renameTo(new File(getFilesDir(), "awake.txt"))) throw new java.io.IOException("rename");
        } catch (Exception e) {
            Toast.makeText(this, getString(R.string.not_saved) + ": " + e.getMessage(), Toast.LENGTH_LONG).show();
        }
    }
}
