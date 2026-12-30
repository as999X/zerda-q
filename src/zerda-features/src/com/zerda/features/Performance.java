package com.zerda.features;

import android.os.Handler;
import android.preference.Preference;
import android.widget.Toast;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.FileReader;

/** Memory: programs kept open, freezing, compressed memory, reserve. goya-early.sh reads mem.conf at a start. by zerda */
public class Performance extends Page implements Runnable {
    static final int[] POOL = {0, 50, 100, 200, 300, 400}, FAST = {0, 50, 100, 150}, RESERVE = {50, 80, 120};
    int pool = 100, fast = 0, reserve = 50, limit = 70, apps = 0;
    boolean freeze = true, swap = true;
    Preference live;
    final Handler h = new Handler();

    File conf() { return new File(getFilesDir(), "mem.conf"); }
    static int at(int[] a, int v) { for (int i = 0; i < a.length; i++) if (a[i] == v) return i; return 0; }
    CharSequence[] mb(int[] a) { CharSequence[] t = new CharSequence[a.length]; for (int i = 0; i < a.length; i++) t[i] = getString(R.string.mb, a[i]); return t; }

    void fill() {
        load();
        group(R.string.g_now);
        live = line(R.string.memory, "");
        live.setSelectable(false);
        group(R.string.g_programs);
        toggle(R.string.memd, R.string.memd_d, !off().exists(), new Set() { public void to(int i) { pause(i == 0); } });
        CharSequence[] n = new CharSequence[10], c = new CharSequence[9];
        n[0] = getString(R.string.limit_off);
        for (int i = 0; i < 9; i++) { n[i + 1] = "" + (i + 2); c[i] = (50 + 5 * i) + "%"; }
        list(R.string.apps, n, apps == 0 ? 0 : apps - 1, new Set() { public void to(int i) { apps = i == 0 ? 0 : i + 1; save(); } });
        note(R.string.apps_d);
        toggle(R.string.freeze, R.string.freeze_d, freeze, new Set() { public void to(int i) { freeze = i == 1; save(); } });
        group(R.string.memory);
        list(R.string.fast, mb(FAST), at(FAST, fast), new Set() { public void to(int i) { fast = FAST[i]; save(); } });
        note(R.string.fast_d);
        list(R.string.pool, mb(POOL), at(POOL, pool), new Set() { public void to(int i) { pool = POOL[i]; save(); } });
        note(R.string.pool_d);
        list(R.string.reserve, mb(RESERVE), at(RESERVE, reserve), new Set() { public void to(int i) { reserve = RESERVE[i]; save(); } });
        list(R.string.limit, c, (limit - 50) / 5, new Set() { public void to(int i) { limit = 50 + 5 * i; save(); } });
        toggle(R.string.swap, R.string.swap_d, swap, new Set() { public void to(int i) { swap = i == 1; save(); } });
        group(0);
        note(R.string.restart);
    }

    File off() { return new File(getFilesDir(), "memd.off"); }  // zerda-memd does nothing while it is there
    void pause(boolean on) {
        try {
            getFilesDir().mkdirs();
            if (on ? !off().createNewFile() && !off().exists() : off().exists() && !off().delete()) throw new java.io.IOException("memd.off");
        } catch (Exception e) {
            Toast.makeText(this, getString(R.string.not_saved) + ": " + e.getMessage(), Toast.LENGTH_LONG).show();
        }
    }

    void note(int t) {
        Preference p = new Preference(this);
        p.setSummary(t);
        p.setSelectable(false);
        in.addPreference(p);
    }

    void load() {
        try {
            BufferedReader r = new BufferedReader(new FileReader(conf().exists() ? conf() : new File("/data/zerda/mem.conf")));
            for (String s; (s = r.readLine()) != null; ) {
                String[] k = s.split("=");
                if (k.length != 2) continue;
                if (k[0].equals("POOL")) pool = POOL[at(POOL, Integer.parseInt(k[1]))];
                if (k[0].equals("RESERVE")) reserve = RESERVE[at(RESERVE, Integer.parseInt(k[1]))];
                if (k[0].equals("LIMIT")) limit = Math.max(50, Math.min(90, Integer.parseInt(k[1])));
                if (k[0].equals("APPS")) apps = Math.max(0, Math.min(10, Integer.parseInt(k[1]))); if (apps == 1) apps = 2;
                if (k[0].equals("FREEZE")) freeze = !k[1].equals("0");
                if (k[0].equals("SWAP")) swap = k[1].equals("1");
                if (k[0].equals("FAST")) fast = FAST[at(FAST, Integer.parseInt(k[1]))];
            }
            r.close();
        } catch (Exception e) { }
    }

    void save() {
        try {
            File n = new File(getFilesDir(), "mem.conf.new");
            FileOutputStream o = new FileOutputStream(n);
            o.write(("POOL=" + pool + "\nLIMIT=" + limit + "\nFAST=" + fast + "\nAPPS=" + apps + "\nRESERVE=" + reserve
                + "\nFREEZE=" + (freeze ? 1 : 0) + "\nSWAP=" + (swap ? 1 : 0) + "\n").getBytes());
            o.getFD().sync();
            o.close();
            if (!n.renameTo(conf())) throw new java.io.IOException("rename");
            Toast.makeText(this, R.string.saved, Toast.LENGTH_LONG).show();
        } catch (Exception e) {
            Toast.makeText(this, getString(R.string.not_saved) + ": " + e.getMessage(), Toast.LENGTH_LONG).show();
        }
    }

    public void run() {
        int t = 0, a = 0;
        String more = "";
        try {
            BufferedReader r = new BufferedReader(new FileReader("/proc/meminfo"));
            for (String s; (s = r.readLine()) != null; ) {
                String[] k = s.split("[: ]+");
                if (k.length < 2 || !k[1].matches("\\d+")) continue;
                if (k[0].equals("MemTotal")) t = Integer.parseInt(k[1]) / 1024;
                if (k[0].equals("MemAvailable")) a = Integer.parseInt(k[1]) / 1024;
            }
            r.close();
            r = new BufferedReader(new FileReader("/proc/swaps"));
            r.readLine();
            for (String s; (s = r.readLine()) != null; ) {
                String[] k = s.trim().split("\\s+");
                if (k.length > 4 && !k[0].contains("zram")) more += "\n" + getString(R.string.live_s, Integer.parseInt(k[3]) / 1024, Integer.parseInt(k[2]) / 1024);
            }
            r.close();
        } catch (Exception e) { }
        try {
            for (int i = 1; i >= 0; i--) {
                BufferedReader r = new BufferedReader(new FileReader("/sys/block/zram" + i + "/mm_stat"));
                String[] k = r.readLine().trim().split("\\s+");
                r.close();
                int in = (int) (Long.parseLong(k[0]) >> 20), real = (int) (Long.parseLong(k[2]) >> 20);
                more = "\n" + getString(i == 0 ? R.string.live_f : R.string.live_z, in, real, in - real) + more;
            }
        } catch (Exception e) { }
        if (t > 0) live.setSummary(getString(R.string.live, t - a, t) + more);
        h.postDelayed(this, 2000);
    }

    protected void onResume() { super.onResume(); run(); }
    protected void onPause() { h.removeCallbacks(this); super.onPause(); }
}
