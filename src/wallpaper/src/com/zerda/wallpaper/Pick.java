package com.zerda.wallpaper;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.DialogInterface;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.widget.Toast;

/** The home screen's "Wallpapers" button: a picture from the Gallery goes to Samsung's own cropper (Home, Lock or both). */
public class Pick extends Activity {
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        if (b != null) return;
        final CharSequence[] items = { getString(R.string.gallery), getString(R.string.themes) };
        new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Light_Dialog_Alert).setTitle(R.string.title)
            .setItems(items, new DialogInterface.OnClickListener() {
                public void onClick(DialogInterface d, int i) { if (i == 0) gallery(); else themes(); }
            })
            .setOnCancelListener(new DialogInterface.OnCancelListener() {
                public void onCancel(DialogInterface d) { finish(); }
            }).show();
    }

    private void gallery() {
        Intent i = new Intent(Intent.ACTION_GET_CONTENT).setType("image/*").addCategory(Intent.CATEGORY_OPENABLE);
        try { startActivityForResult(i.setPackage("com.sec.android.gallery3d"), 1); }
        catch (Exception e) { try { startActivityForResult(i.setPackage(null), 1); } catch (Exception f) { fail(f); } }
    }

    private void themes() {
        // the launcher icon of Themes may be switched off, then there is no "launch intent": open its own main page
        Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse("themestore://MainPage")).setPackage("com.samsung.android.themestore");
        try { startActivity(i); finish(); } catch (Exception e) { fail(e); }
    }

    @Override protected void onActivityResult(int q, int r, Intent data) {
        if (r != RESULT_OK || data == null || data.getData() == null) { finish(); return; }
        Uri u = data.getData();
        Intent i = new Intent(Intent.ACTION_ATTACH_DATA).setDataAndType(u, "image/*").putExtra("mimeType", "image/*")
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_FORWARD_RESULT);
        i.setClipData(ClipData.newRawUri("", u));
        try { startActivity(i.setPackage("com.sec.android.wallpapercropper2")); finish(); }
        catch (Exception e) { fail(e); }
    }

    private void fail(Exception e) { Toast.makeText(this, String.valueOf(e.getMessage()), Toast.LENGTH_LONG).show(); finish(); }
}
