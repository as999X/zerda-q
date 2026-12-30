package com.zerda.features;

import android.Manifest;
import android.app.AlertDialog;
import android.content.Context;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.PackageManager;
import android.content.res.AssetFileDescriptor;
import android.graphics.SurfaceTexture;
import android.hardware.Camera;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioRecord;
import android.media.AudioTrack;
import android.media.MediaCodec;
import android.media.MediaCodecInfo;
import android.media.MediaCodecList;
import android.media.MediaExtractor;
import android.media.MediaFormat;
import android.media.MediaRecorder;
import android.net.wifi.WifiInfo;
import android.net.wifi.WifiManager;
import android.opengl.EGL14;
import android.opengl.EGLConfig;
import android.opengl.EGLContext;
import android.opengl.EGLDisplay;
import android.opengl.EGLSurface;
import android.opengl.GLES20;
import android.os.BatteryManager;
import android.os.Build;
import android.os.Environment;
import android.os.Handler;
import android.os.HandlerThread;
import android.preference.Preference;
import android.preference.PreferenceScreen;
import android.provider.Settings;
import android.util.Log;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.FileReader;
import java.io.RandomAccessFile;
import java.net.InetAddress;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/** Tests every part of the tablet, one after the other or alone, and writes a report. by zerda */
public class Test extends Page {
    static final int OK = 0, BAD = 1, NOTE = 2;
    static final int[] NAME = {R.string.t_screen, R.string.t_finger, R.string.t_bright, R.string.t_gpu, R.string.t_sound, R.string.t_camera,
        R.string.t_video, R.string.t_sensors, R.string.t_wifi, R.string.t_bt, R.string.t_battery, R.string.t_cpu, R.string.t_mem, R.string.t_disk};
    static final String[] TAG = {"screen", "touch", "brightness", "gpu", "sound", "camera", "video", "sensors", "wifi", "bluetooth", "battery", "cpu", "memory", "storage"};
    final Preference[] row = new Preference[NAME.length];
    final String[] result = new String[NAME.length];
    final ArrayDeque<Integer> todo = new ArrayDeque<Integer>();
    final Handler h = new Handler();
    Preference report;
    boolean busy;
    int now;

    static class Out {
        int state;
        String text;
        Out(int s, String t) { state = s; text = t; }
    }

    void fill() {
        line(R.string.t_all, getString(R.string.t_all_d)).setKey("all");
        group(R.string.g_test);
        for (int i = 0; i < NAME.length; i++) (row[i] = line(NAME[i], getString(R.string.t_wait))).setKey("" + i);
        group(0);
        report = line(R.string.t_report, getString(R.string.t_report_d, file().getPath()));
        report.setKey("report");
        ArrayList<String> ask = new ArrayList<String>();
        for (String p : new String[] {Manifest.permission.CAMERA, Manifest.permission.RECORD_AUDIO, Manifest.permission.WRITE_EXTERNAL_STORAGE, Manifest.permission.ACCESS_FINE_LOCATION})
            if (checkSelfPermission(p) != PackageManager.PERMISSION_GRANTED) ask.add(p);
        if (!ask.isEmpty()) requestPermissions(ask.toArray(new String[0]), 9);
    }

    static File file() { return new File(Environment.getExternalStorageDirectory(), "zerda-test.txt"); }

    public boolean onPreferenceTreeClick(PreferenceScreen s, Preference p) {
        String k = p.getKey();
        if (k == null) return false;
        if (k.equals("report")) {
            startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_SUBJECT, "Zerda test").putExtra(Intent.EXTRA_TEXT, all()), null));
            return true;
        }
        if (k.equals("all")) for (int i = 0; i < NAME.length; i++) todo.add(i); else todo.add(Integer.parseInt(k));
        if (!busy) next();
        return true;
    }

    void next() {
        Integer i = todo.poll();
        if (i == null) { busy = false; return; }
        busy = true;
        now = i;
        row[i].setSummary(R.string.t_run);
        if (i < 2) { startActivityForResult(new Intent(this, Full.class).putExtra("touch", i == 1), i); return; }
        final int n = i;
        new Thread() {
            public void run() {
                Out o;
                try { o = test(n); } catch (Throwable e) { Log.e("ZerdaTest", TAG[n], e); o = new Out(BAD, e.toString()); }
                final Out r = o;
                h.post(new Runnable() { public void run() { if (n == 4 && r.state == NOTE) ask(R.string.t_heard, r); else done(r); } });
            }
        }.start();
    }

    protected void onActivityResult(int q, int r, Intent d) {
        Out o = new Out(r == RESULT_OK ? OK : BAD, d == null ? "" : d.getStringExtra("text"));
        if (q == 0) ask(R.string.t_seen, o); else done(o);
    }

    void ask(int text, final Out o) {
        if (isFinishing()) return;
        DialogInterface.OnClickListener l = new DialogInterface.OnClickListener() {
            public void onClick(DialogInterface d, int w) { o.state = w == DialogInterface.BUTTON_POSITIVE ? OK : BAD; done(o); }
        };
        new AlertDialog.Builder(this).setMessage(text).setCancelable(false).setPositiveButton(R.string.t_yes, l).setNegativeButton(R.string.t_no, l).show();
    }

    void done(Out o) {
        String t = o.text == null ? "" : o.text;
        row[now].setSummary(getString(o.state == OK ? R.string.t_ok : o.state == BAD ? R.string.t_bad : R.string.t_note) + (t.length() > 0 ? "\n" + t : ""));
        result[now] = (o.state == OK ? "OK   " : o.state == BAD ? "BAD  " : "NOTE ") + TAG[now] + ": " + t.replace("\n", "\n     ");
        Log.i("ZerdaTest", result[now]);
        try { FileOutputStream f = new FileOutputStream(file()); f.write(all().getBytes("UTF-8")); f.close(); } catch (Exception e) { Log.w("ZerdaTest", e.toString()); }
        next();
    }

    String all() {
        StringBuilder s = new StringBuilder("Zerda test, " + read("/system/etc/zerda/build") + ", Android " + Build.VERSION.RELEASE + ", " + Build.MODEL + "\n" + read("/proc/version") + "\n\n");
        for (int i = 0; i < result.length; i++) s.append(result[i] == null ? "-    " + TAG[i] : result[i]).append('\n');
        return s.toString();
    }

    static String read(String p) {
        try { BufferedReader r = new BufferedReader(new FileReader(p)); String s = r.readLine(); r.close(); return s == null ? "" : s.trim(); } catch (Exception e) { return ""; }
    }

    Out test(int n) throws Exception {
        switch (n) {
            case 2: return bright();
            case 3: return gpu();
            case 4: return sound();
            case 5: return camera();
            case 6: return video();
            case 7: return sensors();
            case 8: return wifi();
            case 9: return bluetooth();
            case 10: return battery();
            case 11: return cpu();
            case 12: return memory();
            default: return disk();
        }
    }

    /* asks for five levels the way the slider does and reads what the panel got */
    Out bright() throws Exception {
        String dir = null;
        String[] l = new File("/sys/class/backlight").list();
        if (l != null) for (String x : l) if (new File("/sys/class/backlight/" + x, "brightness").canRead()) dir = "/sys/class/backlight/" + x;
        if (dir == null) return new Out(BAD, "no readable backlight");
        int old = Settings.System.getInt(getContentResolver(), Settings.System.SCREEN_BRIGHTNESS, 128);
        String t = "";
        int first = -1, last = -1;
        try {
            for (int v : new int[] {20, 80, 140, 200, 255}) {
                Settings.System.putInt(getContentResolver(), Settings.System.SCREEN_BRIGHTNESS, v);
                Thread.sleep(900);
                last = Integer.parseInt(read(dir + "/brightness"));
                if (first < 0) first = last;
                t += v + "→" + last + "  ";
            }
        } finally { Settings.System.putInt(getContentResolver(), Settings.System.SCREEN_BRIGHTNESS, old); }
        return new Out(last > first ? OK : BAD, t + "(max " + read(dir + "/max_brightness") + ")");
    }

    Out gpu() {
        EGLDisplay d = EGL14.eglGetDisplay(EGL14.EGL_DEFAULT_DISPLAY);
        int[] v = new int[2];
        EGL14.eglInitialize(d, v, 0, v, 1);
        EGLConfig[] c = new EGLConfig[1];
        EGL14.eglChooseConfig(d, new int[] {EGL14.EGL_RENDERABLE_TYPE, 4, EGL14.EGL_SURFACE_TYPE, EGL14.EGL_PBUFFER_BIT, EGL14.EGL_RED_SIZE, 8, EGL14.EGL_GREEN_SIZE, 8, EGL14.EGL_BLUE_SIZE, 8, EGL14.EGL_NONE}, 0, c, 0, 1, v, 0);
        EGLContext x = EGL14.eglCreateContext(d, c[0], EGL14.EGL_NO_CONTEXT, new int[] {EGL14.EGL_CONTEXT_CLIENT_VERSION, 2, EGL14.EGL_NONE}, 0);
        EGLSurface s = EGL14.eglCreatePbufferSurface(d, c[0], new int[] {EGL14.EGL_WIDTH, 600, EGL14.EGL_HEIGHT, 1024, EGL14.EGL_NONE}, 0);
        EGL14.eglMakeCurrent(d, s, s, x);
        try {
            int p = GLES20.glCreateProgram();
            String[] src = {"attribute vec2 a; varying vec2 p; void main() { p = a * .5 + .5; gl_Position = vec4(a, 0., 1.); }",
                "precision mediump float; varying vec2 p; void main() { gl_FragColor = vec4(p, .5, .5); }"};
            for (int i = 0; i < 2; i++) {
                int o = GLES20.glCreateShader(i == 0 ? GLES20.GL_VERTEX_SHADER : GLES20.GL_FRAGMENT_SHADER);
                GLES20.glShaderSource(o, src[i]);
                GLES20.glCompileShader(o);
                GLES20.glAttachShader(p, o);
            }
            GLES20.glLinkProgram(p);
            GLES20.glUseProgram(p);
            ByteBuffer b = ByteBuffer.allocateDirect(32).order(ByteOrder.nativeOrder());
            for (float f : new float[] {-1, -1, 1, -1, -1, 1, 1, 1}) b.putFloat(f);
            b.position(0);
            int a = GLES20.glGetAttribLocation(p, "a");
            GLES20.glEnableVertexAttribArray(a);
            GLES20.glVertexAttribPointer(a, 2, GLES20.GL_FLOAT, false, 0, b);
            GLES20.glViewport(0, 0, 600, 1024);
            ByteBuffer q = ByteBuffer.allocateDirect(4);
            long t = System.nanoTime(), e;
            int n = 0;
            do {
                for (int i = 0; i < 5; i++, n++) GLES20.glDrawArrays(GLES20.GL_TRIANGLE_STRIP, 0, 4);
                GLES20.glFinish();
                e = System.nanoTime() - t;
            } while (e < 3000000000L);
            GLES20.glReadPixels(300, 512, 1, 1, GLES20.GL_RGBA, GLES20.GL_UNSIGNED_BYTE, q);
            int r = q.get(0) & 255, g = q.get(1) & 255, err = GLES20.glGetError();
            boolean good = err == 0 && Math.abs(r - 128) < 8 && Math.abs(g - 128) < 8;
            return new Out(good ? OK : BAD, GLES20.glGetString(GLES20.GL_RENDERER) + ", " + GLES20.glGetString(GLES20.GL_VERSION) + "\n"
                + Math.round(n * 614400e-6 * 1e9 / e) + " million pixels a second" + (good ? "" : ", wrong picture " + r + "," + g + " error " + err));
        } finally {
            EGL14.eglMakeCurrent(d, EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_CONTEXT);
            EGL14.eglDestroySurface(d, s);
            EGL14.eglDestroyContext(d, x);
        }
    }

    /* how strong 1 kHz is in the recording */
    static double tone(short[] s, int from, int n) {
        double c = 2 * Math.cos(2 * Math.PI * 1000 / 16000), a = 0, b = 0;
        for (int i = from; i < from + n; i++) { double x = s[i] + c * a - b; b = a; a = x; }
        return Math.sqrt(Math.max(0, a * a + b * b - c * a * b)) / n;
    }

    Out sound() {
        short[] in = new short[48000], out = new short[24000];
        for (int i = 0; i < out.length; i++) out[i] = (short) (12000 * Math.sin(2 * Math.PI * 1000 * i / 16000));
        AudioRecord r = new AudioRecord(MediaRecorder.AudioSource.MIC, 16000, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, 32000);
        AudioTrack t = new AudioTrack(AudioManager.STREAM_MUSIC, 16000, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT, 48000, AudioTrack.MODE_STATIC);
        try {
            t.write(out, 0, out.length);
            if (r.getState() != AudioRecord.STATE_INITIALIZED) { t.play(); sleep(1600); return new Out(NOTE, "the microphone cannot be opened"); }
            r.startRecording();
            int n = 0, k;
            boolean on = false;
            while (n < in.length && (k = r.read(in, n, Math.min(1600, in.length - n))) > 0) { n += k; if (!on && n >= 14400) { t.play(); on = true; } }
            if (n < in.length) return new Out(BAD, "the microphone stopped after " + n + " samples");
            double quiet = tone(in, 4000, 8000), best = 0;
            for (int i = 14400; i + 8000 <= in.length; i += 1600) best = Math.max(best, tone(in, i, 8000));
            String m = String.format(java.util.Locale.US, "microphone: 1 kHz %.1f before, %.1f while it played", quiet, best);
            return new Out(best > quiet * 4 + 5 ? OK : NOTE, m);
        } finally { t.release(); r.release(); }
    }

    static void sleep(long ms) { try { Thread.sleep(ms); } catch (InterruptedException e) { } }

    Out camera() throws Exception {
        int n = Camera.getNumberOfCameras();
        if (n == 0) return new Out(BAD, "no camera found");
        String t = "";
        boolean good = true;
        HandlerThread w = new HandlerThread("cam");
        w.start();
        for (int i = 0; i < n; i++) {
            final int id = i;
            final Camera[] c = new Camera[1];
            final Throwable[] bad = new Throwable[1];
            final int[] frames = new int[1], size = new int[1];
            final CountDownLatch open = new CountDownLatch(1), pic = new CountDownLatch(1);
            new Handler(w.getLooper()).post(new Runnable() { public void run() { try { c[0] = Camera.open(id); } catch (Throwable e) { bad[0] = e; } open.countDown(); } });
            if (!open.await(10, TimeUnit.SECONDS) || c[0] == null) { good = false; t += "camera " + i + ": cannot be opened " + bad[0] + "\n"; continue; }
            SurfaceTexture x = new SurfaceTexture(10);
            try {
                c[0].setPreviewTexture(x);
                c[0].setPreviewCallback(new Camera.PreviewCallback() { public void onPreviewFrame(byte[] d, Camera k) { frames[0]++; } });
                c[0].startPreview();
                sleep(4000);
                int f = frames[0];
                c[0].takePicture(null, null, new Camera.PictureCallback() { public void onPictureTaken(byte[] d, Camera k) { size[0] = d == null ? 0 : d.length; pic.countDown(); } });
                boolean p = pic.await(10, TimeUnit.SECONDS) && size[0] > 1000;
                Camera.Size s = c[0].getParameters().getPictureSize();
                t += "camera " + i + ": " + f / 4 + " pictures a second, photo " + (p ? s.width + "x" + s.height + ", " + size[0] / 1024 + " kB" : "failed") + "\n";
                good &= f > 8 && p;
            } catch (Throwable e) { good = false; t += "camera " + i + ": " + e + "\n"; } finally { c[0].setPreviewCallback(null); c[0].release(); x.release(); }
        }
        w.quit();
        return new Out(good ? OK : BAD, t.trim());
    }

    /* the same short H.264 film through every decoder there is */
    Out video() {
        String t = "";
        boolean hw = false;
        for (MediaCodecInfo c : new MediaCodecList(MediaCodecList.ALL_CODECS).getCodecInfos()) {
            boolean avc = false;
            for (String m : c.getSupportedTypes()) avc |= m.equalsIgnoreCase("video/avc");
            if (c.isEncoder() || !avc || c.getName().endsWith(".secure")) continue;
            boolean soft = c.getName().startsWith("OMX.google") || c.getName().startsWith("c2.android") || c.getName().contains(".sw.");
            try {
                long s = System.nanoTime();
                int n = decode(c.getName());
                double sec = (System.nanoTime() - s) / 1e9;
                t += c.getName() + ": " + n + " of 120 pictures, " + Math.round(n / sec) + " a second\n";
                hw |= !soft && n >= 115;
            } catch (Throwable e) { t += c.getName() + ": " + e + "\n"; }
        }
        return new Out(hw ? OK : BAD, t + (hw ? "" : "no hardware decoder finished the film"));
    }

    int decode(String name) throws Exception {
        MediaExtractor x = new MediaExtractor();
        AssetFileDescriptor f = getResources().openRawResourceFd(R.raw.clip);
        x.setDataSource(f.getFileDescriptor(), f.getStartOffset(), f.getLength());
        MediaFormat m = x.getTrackFormat(0);
        x.selectTrack(0);
        MediaCodec c = MediaCodec.createByCodecName(name);
        int n = 0;
        try {
            c.configure(m, null, null, 0);
            c.start();
            MediaCodec.BufferInfo b = new MediaCodec.BufferInfo();
            boolean fed = false;
            long end = System.currentTimeMillis() + 20000;
            while (System.currentTimeMillis() < end) {
                int i = fed ? -1 : c.dequeueInputBuffer(5000);
                if (i >= 0) {
                    int k = x.readSampleData(c.getInputBuffer(i), 0);
                    if (k < 0) { c.queueInputBuffer(i, 0, 0, 0, MediaCodec.BUFFER_FLAG_END_OF_STREAM); fed = true; }
                    else { c.queueInputBuffer(i, 0, k, x.getSampleTime(), 0); x.advance(); }
                }
                int o = c.dequeueOutputBuffer(b, 5000);
                if (o >= 0) { if (b.size > 0) n++; c.releaseOutputBuffer(o, false); if ((b.flags & MediaCodec.BUFFER_FLAG_END_OF_STREAM) != 0) break; }
            }
            return n;
        } finally { c.release(); x.release(); f.close(); }
    }

    Out sensors() {
        SensorManager m = (SensorManager) getSystemService(SENSOR_SERVICE);
        String t = "";
        boolean good = false;
        HandlerThread w = new HandlerThread("sens");
        w.start();
        for (Sensor s : m.getSensorList(Sensor.TYPE_ALL)) {
            final int[] n = new int[1];
            final float[][] v = new float[1][];
            SensorEventListener l = new SensorEventListener() {
                public void onSensorChanged(SensorEvent e) { n[0]++; v[0] = e.values.clone(); }
                public void onAccuracyChanged(Sensor x, int a) { }
            };
            m.registerListener(l, s, SensorManager.SENSOR_DELAY_GAME, new Handler(w.getLooper()));
            sleep(1200);
            m.unregisterListener(l);
            t += s.getName() + ": " + n[0] + " values";
            if (v[0] != null) for (int i = 0; i < Math.min(3, v[0].length); i++) t += String.format(java.util.Locale.US, " %.1f", v[0][i]);
            if (s.getType() == Sensor.TYPE_ACCELEROMETER && v[0] != null) {
                double g = Math.sqrt(v[0][0] * v[0][0] + v[0][1] * v[0][1] + v[0][2] * v[0][2]);
                good = g > 8 && g < 12;
                t += String.format(java.util.Locale.US, " (gravity %.1f, 9.8 is right)", g);
            }
            t += "\n";
        }
        w.quit();
        return new Out(good ? OK : BAD, t.length() == 0 ? "no sensor" : t.trim());
    }

    Out wifi() throws Exception {
        WifiManager m = (WifiManager) getApplicationContext().getSystemService(WIFI_SERVICE);
        if (!m.isWifiEnabled()) return new Out(NOTE, "switched off");
        WifiInfo i = m.getConnectionInfo();
        if (i == null || i.getIpAddress() == 0) return new Out(NOTE, "on, not connected");
        int g = m.getDhcpInfo().gateway;
        InetAddress a = InetAddress.getByAddress(new byte[] {(byte) g, (byte) (g >> 8), (byte) (g >> 16), (byte) (g >> 24)});
        boolean r = a.isReachable(3000);
        String t = i.getLinkSpeed() + " Mbit/s, signal " + i.getRssi() + " dBm, router " + (r ? "answers" : "does not answer a ping");
        try { InetAddress.getByName("example.com"); t += ", names are found"; } catch (Exception e) { return new Out(NOTE, t + ", no internet"); }
        return new Out(OK, t);
    }

    Out bluetooth() {
        android.bluetooth.BluetoothAdapter a = android.bluetooth.BluetoothAdapter.getDefaultAdapter();
        if (a == null) return new Out(BAD, "no adapter");
        boolean was = a.isEnabled();
        if (!was) a.enable();
        for (int i = 0; i < 24 && !a.isEnabled(); i++) sleep(500);
        boolean on = a.isEnabled();
        String t = on ? a.getName() + ", switched on" : "does not switch on";
        if (!was) a.disable();
        return new Out(on ? OK : BAD, t);
    }

    Out battery() {
        Intent i = registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
        if (i == null) return new Out(BAD, "no answer");
        int t = i.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, 0), v = i.getIntExtra(BatteryManager.EXTRA_VOLTAGE, 0), s = i.getIntExtra(BatteryManager.EXTRA_STATUS, 0);
        String[] n = {"?", "unknown", "charging", "discharging", "not charging", "full"};
        boolean good = i.getIntExtra(BatteryManager.EXTRA_HEALTH, 0) == BatteryManager.BATTERY_HEALTH_GOOD && v > 3000 && v < 4500 && t > 0 && t < 480;
        return new Out(good ? OK : NOTE, i.getIntExtra(BatteryManager.EXTRA_LEVEL, 0) + "%, " + v + " mV, " + t / 10 + "." + t % 10 + " °C, " + n[s >= 0 && s < 6 ? s : 0]
            + (i.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) != 0 ? ", cable in" : ""));
    }

    static volatile long sink;

    Out cpu() throws Exception {
        int n = Runtime.getRuntime().availableProcessors();
        final long[] c = new long[n];
        final long end = System.nanoTime() + 5000000000L;
        Thread[] w = new Thread[n];
        for (int i = 0; i < n; i++) {
            final int k = i;
            w[i] = new Thread() { public void run() { long x = k + 1, m = 0; while (System.nanoTime() < end) { for (int j = 0; j < 100000; j++) x = x * 6364136223846793005L + 1442695040888963407L; m++; } c[k] = m; sink = x; } };
            w[i].start();
        }
        Thread.sleep(3000);
        String f = read("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq"), top = read("/sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq"), t = "";
        for (Thread x : w) x.join();
        long sum = 0;
        for (long x : c) sum += x;
        for (int i = 0; i < 6; i++) { String z = read("/sys/class/thermal/thermal_zone" + i + "/temp"); if (z.matches("\\d+")) t += ", " + read("/sys/class/thermal/thermal_zone" + i + "/type") + " " + Integer.parseInt(z) / (z.length() > 3 ? 1000 : 1) + " °C"; }
        boolean good = n >= 2 && c[0] > 0 && c[n - 1] > 0;
        return new Out(good ? OK : BAD, n + " cores, " + (f.length() > 3 ? Integer.parseInt(f) / 1000 : 0) + " of " + (top.length() > 3 ? Integer.parseInt(top) / 1000 : 0) + " MHz under load, score " + sum + t);
    }

    Out memory() throws Exception {
        String t = "";
        BufferedReader r = new BufferedReader(new FileReader("/proc/meminfo"));
        for (String s; (s = r.readLine()) != null; ) if (s.matches("(MemTotal|MemAvailable|SwapTotal|SwapFree):.*")) { String[] k = s.split("[: ]+"); t += k[0] + " " + Integer.parseInt(k[1]) / 1024 + " MB, "; }
        r.close();
        byte[][] m = new byte[32][];
        long bad = 0;
        for (int i = 0; i < m.length; i++) { m[i] = new byte[1 << 20]; for (int j = 0; j < 1 << 20; j++) m[i][j] = (byte) (j * 31 + i); }
        for (int i = 0; i < m.length; i++) for (int j = 0; j < 1 << 20; j++) if (m[i][j] != (byte) (j * 31 + i)) bad++;
        String z = read("/sys/block/zram0/mm_stat");
        if (z.length() > 0) { String[] k = z.split("\\s+"); t += "compressed " + (Long.parseLong(k[0]) >> 20) + " MB in " + (Long.parseLong(k[2]) >> 20) + " MB, "; }
        return new Out(bad == 0 ? OK : BAD, t + "32 MB written and read" + (bad == 0 ? "" : ", " + bad + " bytes wrong"));
    }

    Out disk() throws Exception {
        File f = new File(getCacheDir(), "speed");
        byte[] b = new byte[1 << 20];
        new java.util.Random(7).nextBytes(b);
        try {
            long s = System.nanoTime();
            FileOutputStream o = new FileOutputStream(f);
            for (int i = 0; i < 32; i++) { b[0] = (byte) i; o.write(b); }
            o.getFD().sync();
            o.close();
            double w = 32e9 / (System.nanoTime() - s);
            RandomAccessFile r = new RandomAccessFile(f, "r");
            byte[] c = new byte[1 << 20];
            boolean same = true;
            for (int i = 0; i < 32; i++) { r.readFully(c); b[0] = (byte) i; same &= java.util.Arrays.equals(b, c); }
            r.close();
            return new Out(same ? OK : BAD, String.format(java.util.Locale.US, "writes %.1f MB a second, %d MB free", w, f.getParentFile().getUsableSpace() >> 20) + (same ? "" : ", read back differently"));
        } finally { f.delete(); }
    }
}
