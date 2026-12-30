package com.zerda.features;

import android.content.Intent;

public class Main extends Page {
    void go(int title, int sum, Class<?> c) { line(title, getString(sum)).setIntent(new Intent(this, c)); }

    void fill() {
        group(R.string.g_speed);
        go(R.string.perf, R.string.perf_d, Performance.class);
        go(R.string.oc, R.string.oc_d, Overclock.class);
        go(R.string.awake, R.string.awake_d, Awake.class);
        go(R.string.scr, R.string.scr_d, Screen.class);
        group(R.string.g_test);
        go(R.string.test, R.string.test_d, Test.class);
    }
}
