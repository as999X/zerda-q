package com.zerda.features;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.content.pm.PackageManager;
import android.os.Bundle;
import java.io.File;
import java.io.FileOutputStream;

/** The question zerda-focus.sh asks when a program works hard: close the others? The answer is a file that the service reads. by zerda */
public class Ask extends Activity {
    String pkg;

    protected void onCreate(Bundle b) {
        super.onCreate(b);
        pkg = getIntent().getStringExtra("pkg");
        if (pkg == null || !pkg.matches("[A-Za-z0-9._]+")) { finish(); return; }
        String name = pkg;
        try { name = getPackageManager().getApplicationInfo(pkg, 0).loadLabel(getPackageManager()).toString(); } catch (PackageManager.NameNotFoundException e) { }
        new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
            .setTitle(R.string.ask_t)
            .setMessage(getString(R.string.ask_m, name))
            .setPositiveButton(R.string.ask_yes, new DialogInterface.OnClickListener() { public void onClick(DialogInterface d, int i) { answer("ask.yes", false); } })
            .setNegativeButton(R.string.ask_no, new DialogInterface.OnClickListener() { public void onClick(DialogInterface d, int i) { answer("ask.no", false); } })
            .setNeutralButton(R.string.ask_never, new DialogInterface.OnClickListener() { public void onClick(DialogInterface d, int i) { answer("ask.no", true); } })
            .setOnCancelListener(new DialogInterface.OnCancelListener() { public void onCancel(DialogInterface d) { answer("ask.no", false); } })
            .setCancelable(true)
            .show();
    }

    void answer(String f, boolean never) {
        try {
            if (never) { FileOutputStream o = new FileOutputStream(new File(getFilesDir(), "ask.never"), true); o.write((pkg + "\n").getBytes()); o.close(); }
            new FileOutputStream(new File(getFilesDir(), f)).close();
        } catch (Exception e) { }
        finish();
    }
}
