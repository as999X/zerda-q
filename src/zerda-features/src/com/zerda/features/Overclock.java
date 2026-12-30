package com.zerda.features;

import android.app.AlertDialog;
import android.app.Dialog;
import android.content.DialogInterface;
import android.content.Intent;
import android.os.Handler;
import android.preference.Preference;
import android.preference.SwitchPreference;
import android.widget.Button;
import android.widget.Toast;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.FileReader;

/** CPU overclock. This page only writes oc.conf; zerda-oc.sh decides and reports in /data/zerda/oc. by zerda */
public class Overclock extends Page implements Runnable {
    static final int[] WARN = {R.string.oc_warn_page, R.string.oc_warn_backup, R.string.oc_warn_gpu, R.string.oc_warn_charger};
    SwitchPreference sw;
    Preference now;
    final Handler h = new Handler();

    static final int[] RAM = {0, 637, 650};
    Preference ramList;

    File conf() { return new File(getFilesDir(), "oc.conf"); }

    static String first(String path) {
        try {
            BufferedReader r = new BufferedReader(new FileReader(path));
            String s = r.readLine();
            r.close();
            return s == null ? "" : s.trim();
        } catch (Exception e) { return ""; }
    }

    String value(String key) {
        try {
            BufferedReader r = new BufferedReader(new FileReader(conf()));
            for (String l; (l = r.readLine()) != null; )
                if (l.startsWith(key + "=")) { r.close(); return l.substring(key.length() + 1).trim(); }
            r.close();
        } catch (Exception e) { }
        return "0";
    }

    boolean on() { return "1".equals(value("OC")); }

    int ramAt() { String v = value("RAM"); for (int i = 1; i < RAM.length; i++) if (v.equals("" + RAM[i])) return i; return 0; }

    void save(String oc, String since, String ram, String rsince) {
        try {
            File n = new File(getFilesDir(), "oc.new");
            FileOutputStream o = new FileOutputStream(n);
            o.write(("OC=" + oc + "\nSINCE=" + since + "\nRAM=" + ram + "\nRSINCE=" + rsince + "\n").getBytes());
            o.getFD().sync();
            o.close();
            if (!n.renameTo(conf())) throw new java.io.IOException("rename");
            conf().setReadable(true, false);
        } catch (Exception e) {
            Toast.makeText(this, getString(R.string.not_saved) + ": " + e.getMessage(), Toast.LENGTH_LONG).show();
        }
    }

    void write(boolean on) {
        save(on ? "1" : "0", "" + System.currentTimeMillis(), value("RAM"), value("RSINCE"));
        sw.setChecked(this.on());
    }

    void writeRam(int i) {
        save(value("OC"), value("SINCE"), "" + RAM[i], "" + System.currentTimeMillis());
        ((android.preference.ListPreference) ramList).setValueIndex(ramAt());
        ramList.setSummary(plain(((android.preference.ListPreference) ramList).getEntry()));
    }

    void fill() {
        group(R.string.oc);
        sw = toggle(R.string.oc_switch, 0, on(), new Set() {
            public void to(int i) { if (i == 1) ask(); else write(false); }
        });
        // the switch moves only after the warnings were accepted
        final Preference.OnPreferenceChangeListener l = sw.getOnPreferenceChangeListener();
        sw.setOnPreferenceChangeListener(new Preference.OnPreferenceChangeListener() {
            public boolean onPreferenceChange(Preference x, Object o) { l.onPreferenceChange(x, o); return !(Boolean) o; }
        });
        now = line(R.string.g_now, "");
        CharSequence[] r = {getString(R.string.oc_ram_off), "637 MHz", "650 MHz"};
        final android.preference.ListPreference lp = list(R.string.oc_ram, r, ramAt(), new Set() { public void to(int i) { } });
        lp.setDialogTitle(R.string.oc_ram);
        // the choice is stored only after the warnings were accepted
        lp.setOnPreferenceChangeListener(new Preference.OnPreferenceChangeListener() {
            public boolean onPreferenceChange(Preference x, Object o) {
                int i = Integer.parseInt((String) o);
                if (i == 0) writeRam(0); else askRam(i);
                return false;
            }
        });
        ramList = lp;
        line(R.string.oc_ram_now, getString(R.string.oc_ram_note));
        group(0);
        for (int w : WARN) {
            Preference p = new Preference(this) {
                protected void onBindView(android.view.View v) {
                    super.onBindView(v);
                    android.widget.TextView t = (android.widget.TextView) v.findViewById(android.R.id.summary);
                    if (t != null) { t.setMaxLines(100); t.setEllipsize(null); }
                }
            };
            p.setPersistent(false);
            p.setSummary(w);
            in.addPreference(p);
        }
        note(getIntent());
    }

    protected void onNewIntent(Intent i) { super.onNewIntent(i); note(i); }

    void note(Intent i) {
        String n = i.getStringExtra("note");
        if (n == null) return;
        i.removeExtra("note");
        if (n.equals("first")) ask();
        else if (n.equals("crash")) tell(getString(R.string.oc_note_crash));
        else if (n.equals("hot")) tell(getString(R.string.oc_note_hot, 42));
        else if (n.equals("failed")) tell(getString(R.string.oc_failed));
    }

    void tell(String s) { new AlertDialog.Builder(this).setTitle(R.string.oc).setMessage(s).setPositiveButton(android.R.string.ok, null).show(); }

    void askRam(final int i) {
        StringBuilder s = new StringBuilder(getString(R.string.oc_warn_ram)).append("\n\n");
        for (int w : WARN) s.append(getString(w)).append("\n\n");
        final AlertDialog d = new AlertDialog.Builder(this).setTitle(R.string.oc_ram).setMessage(s.toString().trim()).setCancelable(false)
            .setPositiveButton(R.string.oc_turn_on, new DialogInterface.OnClickListener() {
                public void onClick(DialogInterface x, int k) { writeRam(i); }
            })
            .setNegativeButton(R.string.oc_keep_normal, null).create();
        d.show();
        final Button b = d.getButton(Dialog.BUTTON_POSITIVE);
        b.setEnabled(false);
        h.postDelayed(new Runnable() { public void run() { b.setEnabled(true); } }, 5000);
    }

    /** every warning, whole, in a box that scrolls; "Turn on" answers only after five seconds */
    void ask() {
        StringBuilder s = new StringBuilder();
        for (int w : WARN) s.append(getString(w)).append("\n\n");
        final AlertDialog d = new AlertDialog.Builder(this).setTitle(R.string.oc).setMessage(s.toString().trim()).setCancelable(false)
            .setPositiveButton(R.string.oc_turn_on, new DialogInterface.OnClickListener() {
                public void onClick(DialogInterface x, int i) { write(true); }
            })
            .setNegativeButton(R.string.oc_keep_normal, new DialogInterface.OnClickListener() {
                public void onClick(DialogInterface x, int i) { write(false); }
            }).create();
        d.show();
        final Button b = d.getButton(Dialog.BUTTON_POSITIVE);
        b.setEnabled(false);
        h.postDelayed(new Runnable() { public void run() { b.setEnabled(true); } }, 5000);
    }

    public void run() {
        String state = first("/data/zerda/oc/state"), khz = first("/sys/devices/system/cpu/cpu0/cpufreq/scaling_max_freq");
        int s = state.equals("on") ? R.string.oc_s_on : state.equals("testing") ? R.string.oc_s_testing : state.equals("hot") ? R.string.oc_s_hot
            : state.equals("failed") || state.equals("blocked") ? R.string.oc_failed : state.equals("unsupported") ? R.string.oc_s_none : R.string.oc_s_off;
        String text = getString(s);
        try { text += " \u2014 " + Integer.parseInt(khz) / 1000 + " MHz"; } catch (NumberFormatException e) { }
        now.setSummary(text);
        h.postDelayed(this, 2000);
    }

    protected void onResume() { super.onResume(); run(); }
    protected void onPause() { super.onPause(); h.removeCallbacks(this); }
}
