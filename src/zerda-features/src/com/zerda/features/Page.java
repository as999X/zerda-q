package com.zerda.features;

import android.os.Bundle;
import android.preference.ListPreference;
import android.preference.Preference;
import android.preference.PreferenceActivity;
import android.preference.PreferenceCategory;
import android.preference.PreferenceGroup;
import android.preference.PreferenceScreen;
import android.preference.SwitchPreference;
import android.view.MenuItem;

/** A page made of the system's own settings elements, so that it looks like the Settings app. by zerda */
public abstract class Page extends PreferenceActivity {
    PreferenceScreen top;
    PreferenceGroup in;

    protected void onCreate(Bundle b) {
        super.onCreate(b);
        if (getActionBar() != null) getActionBar().setDisplayHomeAsUpEnabled(true);
        in = top = getPreferenceManager().createPreferenceScreen(this);
        setPreferenceScreen(top);
        fill();
    }

    abstract void fill();

    void group(int title) {
        PreferenceCategory c = new PreferenceCategory(this);
        if (title != 0) c.setTitle(title);
        top.addPreference(c);
        in = c;
    }

    <T extends Preference> T add(T p, int title, CharSequence sum) {
        p.setPersistent(false);
        p.setTitle(title);
        if (sum != null) p.setSummary(sum);
        in.addPreference(p);
        return p;
    }

    Preference line(int title, CharSequence sum) { return add(new Preference(this), title, sum); }

    interface Set { void to(int i); }

    /** ListPreference passes its summary through String.format: a lone "%" crashed the page on scrolling */
    static String plain(CharSequence c) { return c.toString().replace("%", "%%"); }

    ListPreference list(int title, final CharSequence[] text, int at, final Set s) {
        final ListPreference p = new ListPreference(this);
        String[] v = new String[text.length];
        for (int i = 0; i < v.length; i++) v[i] = "" + i;
        p.setEntries(text);
        p.setEntryValues(v);
        add(p, title, plain(text[at]));
        p.setDialogTitle(title);
        p.setValueIndex(at);
        p.setOnPreferenceChangeListener(new Preference.OnPreferenceChangeListener() {
            public boolean onPreferenceChange(Preference x, Object o) { int i = Integer.parseInt((String) o); p.setSummary(plain(text[i])); s.to(i); return true; }
        });
        return p;
    }

    SwitchPreference toggle(int title, int sum, boolean on, final Set s) {
        SwitchPreference p = add(new SwitchPreference(this), title, sum == 0 ? null : getString(sum));
        p.setChecked(on);
        p.setOnPreferenceChangeListener(new Preference.OnPreferenceChangeListener() {
            public boolean onPreferenceChange(Preference x, Object o) { s.to((Boolean) o ? 1 : 0); return true; }
        });
        return p;
    }

    public boolean onOptionsItemSelected(MenuItem i) { finish(); return true; }
}
