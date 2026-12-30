package com.zerda.features;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.os.Bundle;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.Toast;

/** The two tests that need the whole screen: five colours (tap for the next one), and squares to paint with the finger. by zerda */
public class Full extends Activity {
    static final int[] COLOUR = {Color.RED, Color.GREEN, Color.BLUE, Color.WHITE, Color.BLACK};
    static final int NX = 6, NY = 10;

    protected void onCreate(Bundle b) {
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        setContentView(getIntent().getBooleanExtra("touch", false) ? new Touch() : new Colours());
        if (getIntent().getBooleanExtra("touch", false)) Toast.makeText(this, R.string.t_touch, Toast.LENGTH_LONG).show();
    }

    void end(boolean ok, String text) { setResult(ok ? RESULT_OK : RESULT_CANCELED, new Intent().putExtra("text", text)); finish(); }

    abstract class Whole extends View {
        final Paint p = new Paint();
        Whole() { super(Full.this); setSystemUiVisibility(SYSTEM_UI_FLAG_FULLSCREEN | SYSTEM_UI_FLAG_HIDE_NAVIGATION | SYSTEM_UI_FLAG_IMMERSIVE_STICKY | SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION); }
    }

    class Colours extends Whole {
        int i;
        protected void onDraw(Canvas c) { c.drawColor(COLOUR[Math.min(i, 4)]); }
        public boolean onTouchEvent(MotionEvent e) {
            if (e.getAction() == MotionEvent.ACTION_DOWN) { if (++i >= COLOUR.length) end(true, ""); else invalidate(); }
            return true;
        }
    }

    class Touch extends Whole {
        final boolean[] hit = new boolean[NX * NY];
        int left = NX * NY, most;
        protected void onDraw(Canvas c) {
            c.drawColor(Color.WHITE);
            float w = getWidth() / (float) NX, h = getHeight() / (float) NY;
            for (int i = 0; i < hit.length; i++) {
                p.setColor(hit[i] ? 0xff0381fe : 0xffe0e0e0);
                c.drawRect(i % NX * w + 2, i / NX * h + 2, (i % NX + 1) * w - 2, (i / NX + 1) * h - 2, p);
            }
        }
        void at(float x, float y) {
            int a = (int) (x * NX / getWidth()), b = (int) (y * NY / getHeight());
            if (a >= 0 && b >= 0 && a < NX && b < NY && !hit[b * NX + a]) { hit[b * NX + a] = true; left--; invalidate(); }
        }
        public boolean onTouchEvent(MotionEvent e) {
            most = Math.max(most, e.getPointerCount());
            for (int i = 0; i < e.getPointerCount(); i++) {
                for (int k = 0; k < e.getHistorySize(); k++) at(e.getHistoricalX(i, k), e.getHistoricalY(i, k));
                at(e.getX(i), e.getY(i));
            }
            if (left == 0 && e.getActionMasked() == MotionEvent.ACTION_UP) end(true, "whole screen, up to " + most + " fingers at once");
            return true;
        }
    }

    public void onBackPressed() {
        View v = ((android.view.ViewGroup) findViewById(android.R.id.content)).getChildAt(0);
        end(false, v instanceof Touch ? ((Touch) v).left + " of " + NX * NY + " squares were not reached" : "stopped");
    }
}
