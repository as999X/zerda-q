/* zerda-memd 4: makes 1 GB of memory feel larger.
 *   the open program   has all the memory that it wants
 *   programs left      are frozen after SETTLE seconds: no processor time, and they do not pull their memory back.
 *                      The kernel thaws one by itself when anybody calls it (opening it, a notification of the
 *                      system, a job) or ends it, so nothing waits for a frozen program.
 *   then               their memory is compressed once, while the processor has nothing better to do
 *   more than APPS     (APPS 0 = no limit, the default) the one unused for the longest time is closed. Counted by program
 *                      in the recent apps, however many processes each has. Besides, a program is closed only while the
 *                      whole device is choking: processes wait for memory more than a fifth of the time, several
 *                      checks in a row
 * Sound, downloads, the keyboard and the home screen are no background programs for Android (oom_score_adj < 700).
 * Never frozen: system programs (uid below 10000) and the packages in the file AWAKE, one in a line.
 * Two compressed areas: zram0 (lz4, quick, FAST MB) only for programs that stand in the recent apps, zram1 (zstd, POOL MB)
 * for services and everything else. The system itself, its panels, the home screen, the keyboard, sound and display
 * are never compressed. With a storage file behind zram1 what lay untouched for a long time is moved there, only when
 * zram1 is nearly full and only while the screen is off.
 * usage: zerda-memd LIMIT APPS POOL RESERVE FREEZE FAST [rounds]
 * Copyright (c) 2026 as999 (github.com/as999X) */
#define _GNU_SOURCE
#include <dirent.h>
#include <fcntl.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mount.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#ifndef ROOT
#define ROOT ""
#endif
#define APPS ROOT "/dev/memcg/apps"
#define ICE ROOT "/dev/freezer"
#define CORE ROOT "/dev/memcg/core"
#ifndef OLD
#define OLD 1800
#endif
#define OFF ROOT "/data/data/com.zerda.features/files/memd.off"  /* paused from Zerda features until a restart */
#define AWAKE ROOT "/data/data/com.zerda.features/files/awake.txt"
#define MAX 320
#ifndef SETTLE
#define SETTLE 10
#endif
#ifndef WAIT
#define WAIT 180
#endif
static struct app { int pid, adj, uid, seen, home, core, tier, held, ice; time_t front, zero, idle, awake, done; char dir[96], name[80]; } a[MAX];
static int test, top;           /* top: the open program */
static long usual = 100;        /* memory.swappiness of the others */

static int rd(const char *p, char *b, int n)
{
	int f = open(p, O_RDONLY | O_CLOEXEC), r;
	if (f < 0) return -1;
	r = read(f, b, n - 1); close(f);
	if (r < 0) return -1;
	b[r] = 0; return r;
}
static void put(struct app *g, const char *file, long v)
{
	char p[200], b[32]; int f, n;
	snprintf(p, sizeof p, "%s/%s", g->dir, file); n = snprintf(b, sizeof b, "%ld", v);
	if (test) printf("%d: %s = %ld\n", g->pid, file, v);
	if ((f = open(p, O_WRONLY | O_CLOEXEC)) >= 0) { if (write(f, b, n) < 0) {} close(f); }
}
static long field(const char *b, const char *k) { const char *p = strstr(b, k); return p ? atol(p + strlen(k)) : -1; }
static time_t now(void) { struct timespec t; clock_gettime(CLOCK_BOOTTIME, &t); return t.tv_sec; }
static int avail_mb, used;
static void memory(void)
{
	char b[4096]; long t, v;
	if (rd(ROOT "/proc/meminfo", b, sizeof b) < 0) return;
	t = field(b, "MemTotal:"); v = field(b, "MemAvailable:");
	avail_mb = v / 1024; used = t > 0 ? (int)(100 - v * 100 / t) : 0;
}
static int psi(const char *what)
{
	char p[64], b[512], *q;
	snprintf(p, sizeof p, ROOT "/proc/pressure/%s", what);
	return rd(p, b, sizeof b) > 0 && (q = strstr(b, "avg10=")) ? atoi(q + 6) : 0;
}
static int calm(void)          /* wait up to 20 s for a quiet moment */
{
	int i;
	for (i = 0; i < 20; i++) { if (psi("io") < 25 && psi("cpu") < 60) return 1; if (test) return 0; sleep(1); }
	return 0;
}
static int inuse(struct app *g)  /* did it come back meanwhile? */
{
	char p[64], b[32];
	snprintf(p, sizeof p, ROOT "/proc/%d/oom_score_adj", g->pid);
	return rd(p, b, sizeof b) < 0 || atoi(b) < 700;
}
static int stall(void)         /* percent of the last 10 s in which every process waited for memory */
{
	char b[200], *q;
	if (rd(ROOT "/proc/pressure/memory", b, sizeof b) <= 0 || !(q = strstr(b, "full avg10="))) return 0;
	return atoi(q + 11);
}
static int left(void)          /* was the open program left just now? */
{
	char p[64], b[32];
	if (!top) return 0;
	snprintf(p, sizeof p, ROOT "/proc/%d/oom_score_adj", top);
	return rd(p, b, sizeof b) < 0 || atoi(b) != 0;
}
static int pool_mb(int k)       /* real memory that an area takes */
{
	char b[256], p[64]; long long x, y, z = 0;
	snprintf(p, sizeof p, ROOT "/sys/block/zram%d/mm_stat", k);
	return rd(p, b, sizeof b) > 0 && sscanf(b, "%lld %lld %lld", &x, &y, &z) == 3 ? z >> 20 : 0;
}
static int wr(const char *p, const char *v)
{
	int f = open(p, O_WRONLY | O_CLOEXEC | (test ? O_CREAT | O_TRUNC : 0), 0644), r;
	if (f < 0) return -1;
	r = write(f, v, strlen(v)); close(f); return r < 0 ? -1 : 0;
}
static int frozen(struct app *g)
{
	char p[96], b[32];
	snprintf(p, sizeof p, ICE "/%d/freezer.state", g->pid);
	return rd(p, b, sizeof b) > 0 && b[0] == 'F';       /* FROZEN or FREEZING */
}
static void ice(struct app *g, int on)
{
	char p[96], v[16];
	if (on) {
		snprintf(p, sizeof p, ICE "/%d", g->pid); mkdir(p, 0755);
		snprintf(p, sizeof p, ICE "/%d/cgroup.procs", g->pid); snprintf(v, sizeof v, "%d", g->pid);
		if (wr(p, v) < 0 || inuse(g)) return;
	}
	snprintf(p, sizeof p, ICE "/%d/freezer.state", g->pid);
	if (wr(p, on ? "FROZEN" : "THAWED") < 0) return;
	if (test) printf("%d: %s\n", g->pid, on ? "frozen" : "thawed");
	/* it may have been opened between the check and the freezing */
	if (on && inuse(g)) { wr(p, "THAWED"); return; }
	g->ice = on;
}
static void thaw_all(int gone)  /* gone: only what belongs to ended programs */
{
	DIR *d = opendir(ICE); struct dirent *x; char p[400];
	if (!d) return;
	while ((x = readdir(d))) {
		if (atoi(x->d_name) <= 0) continue;
		snprintf(p, sizeof p, ROOT "/proc/%s", x->d_name);
		if (gone && !access(p, F_OK)) continue;
		snprintf(p, sizeof p, ICE "/%s/freezer.state", x->d_name); wr(p, "THAWED");
		snprintf(p, sizeof p, ICE "/%s", x->d_name); rmdir(p);
	}
	closedir(d);
}
static int stays_awake(const char *name)
{
	static char b[4096]; char *q = b; int n = strlen(name);
	if (!n || rd(AWAKE, b, sizeof b) <= 0) return 0;
	while ((q = strstr(q, name))) {
		if ((q == b || q[-1] == '\n') && (!q[n] || q[n] == '\n' || q[n] == '\r')) return 1;
		q += n;
	}
	return 0;
}
static void out(struct app *g, long mb, int fast, int pool)
{
	while (mb-- > 0 && calm() && !inuse(g) && !left()) {
		if (g->tier == 2 && pool_mb(0) >= fast - 4) { g->tier = 0; put(g, "memory.swap_disk", 0); }
		if (!g->tier && pool_mb(1) >= pool - 4) break;
		put(g, "memory.swapout", 1 << 20);
		if (test) break;
		usleep(30000);
	}
}
/* never compressed: programs of the system that a touch waits for */
static int core(const char *n)
{
	static const char *const k[] = { "system_server", "com.android.systemui", "com.sec.android.app.launcher", "com.sec.android.inputmethod",
		"com.android.phone", "com.android.server.telecom", "com.android.bluetooth", "com.android.incallui", 0 };
	int i; for (i = 0; k[i]; i++) if (!strcmp(n, k[i])) return 1;
	return 0;
}
/* the same for sound, display and what they need: moved into a group of their own */
static void natives(void)
{
	static const char *const k[] = { "surfaceflinger", "audioserver", "android.hardware.audio", "android.hardware.graphics", "servicemanager",
		"hwservicemanager", "vndservicemanager", "lmkd", "ueventd", "cameraserver", "mediaserver", "media.codec", "wpa_supplicant", "netd", 0 };
	DIR *d; struct dirent *x; char p[300], b[200], *q; int i;
	mkdir(CORE, 0755); wr(CORE "/memory.swappiness", "0"); wr(ROOT "/dev/memcg/system/memory.swappiness", "0"); wr(CORE "/memory.move_charge_at_immigrate", "1");
	if (!(d = opendir(ROOT "/proc"))) return;
	while ((x = readdir(d))) {
		if (atoi(x->d_name) <= 1) continue;
		snprintf(p, sizeof p, ROOT "/proc/%s/cmdline", x->d_name);
		if (rd(p, b, sizeof b) <= 0) continue;
		q = strrchr(b, '/'); q = q ? q + 1 : b;
		for (i = 0; k[i]; i++) if (!strncmp(q, k[i], strlen(k[i]))) { wr(CORE "/cgroup.procs", x->d_name); break; }
	}
	closedir(d);
}
static int dark(void)          /* is the screen off? */
{
	DIR *d = opendir(ROOT "/sys/class/backlight"); struct dirent *x; char p[400], b[32]; int r = 0;
	if (!d) return 0;
	while ((x = readdir(d))) {
		if (x->d_name[0] == '.') continue;
		snprintf(p, sizeof p, ROOT "/sys/class/backlight/%s/brightness", x->d_name);
		r = rd(p, b, sizeof b) > 0 && atoi(b) == 0; break;
	}
	closedir(d); return r;
}
/* what has not been touched since the mark of at least OLD seconds ago goes to the storage file */
static void to_storage(int pool)
{
	static time_t mark; char b[64]; time_t t = now();
	if (rd(ROOT "/sys/block/zram1/backing_dev", b, sizeof b) <= 0 || !strncmp(b, "none", 4)) return;
	if (!mark) { if (!wr(ROOT "/sys/block/zram1/idle", "all")) mark = t; return; }
	if (t - mark < OLD || pool_mb(1) < pool * 85 / 100 || !dark() || !calm()) return;
	wr(ROOT "/sys/block/zram1/writeback_limit_enable", "1");
	/* 8 MB at a time, so that a touch never waits for more than that */
	while (dark() && pool_mb(1) >= pool * 7 / 10) {
		wr(ROOT "/sys/block/zram1/writeback_limit", "2048");
		int before = pool_mb(1); wr(ROOT "/sys/block/zram1/writeback", "idle");
		if (test || pool_mb(1) >= before) break;
	}
	wr(ROOT "/sys/block/zram1/idle", "all"); mark = now();
}
static long anon_mb(struct app *g)
{
	char p[200], b[4096], *q;
	snprintf(p, sizeof p, "%s/memory.stat", g->dir);
	if (rd(p, b, sizeof b) < 0 || !(q = strstr(b, "\nrss "))) return test ? 1 : 0;
	return atol(q + 5) >> 20;
}
/* takes the program out of the recent apps, which ends it; what is left is ended here */
static void shut(struct app *g, const char *why)
{
	pid_t c;
	if (test) { printf("%d: closed, %s\n", g->pid, why); g->pid = 0; return; }
	/* A service or a provider also gets adj 0 for a moment. Only what stands in the recent apps is a program of the user:
	   goya-close.sh says so (0). Everything else is left alone; Android ends it by itself when memory is short. */
	int st = -1;
	if (g->name[0] && !(c = fork())) {
		alarm(8); execl("/system/bin/sh", "sh", "/system/bin/goya-close.sh", g->name, why, (char *)0); _exit(1);
	} else if (g->name[0] && c > 0) waitpid(c, &st, 0);
	if (!WIFEXITED(st) || WEXITSTATUS(st)) { g->front = 0; return; }
	if (g->ice) ice(g, 0);
	if (inuse(g) == 0) kill(g->pid, SIGKILL);
	g->pid = 0;
}
static void name(struct app *g)
{
	char p[64], *q;
	snprintf(p, sizeof p, ROOT "/proc/%d/cmdline", g->pid); rd(p, g->name, sizeof g->name);
	if ((q = strpbrk(g->name, ":\n"))) *q = 0;
}
static struct app *find(int pid)
{
	struct app *f = 0; int i;
	for (i = 0; i < MAX; i++) { if (a[i].pid == pid) return a + i; if (!a[i].pid && !f) f = a + i; }
	if (f) {
		memset(f, 0, sizeof *f); f->pid = pid; f->idle = f->awake = now(); name(f); f->held = -1;
	}
	return f;
}
static void scan(void)
{
	DIR *d, *e; struct dirent *x, *y; char p[700], b[32]; int i; time_t t = now();
	for (i = 0; i < MAX; i++) a[i].seen = 0;
	if (!(d = opendir(APPS))) return;
	while ((x = readdir(d))) {
		if (strncmp(x->d_name, "uid_", 4)) continue;
		snprintf(p, sizeof p, APPS "/%s", x->d_name);
		if (!(e = opendir(p))) continue;
		while ((y = readdir(e))) {
			int pid; struct app *g;
			if (strncmp(y->d_name, "pid_", 4) || (pid = atoi(y->d_name + 4)) <= 0) continue;
			snprintf(p, sizeof p, ROOT "/proc/%d/oom_score_adj", pid);
			if (rd(p, b, sizeof b) < 0 || !(g = find(pid))) continue;
			snprintf(g->dir, sizeof g->dir, APPS "/%.30s/%.30s", x->d_name, y->d_name);
			g->adj = atoi(b); g->seen = 1; g->uid = atoi(x->d_name + 4);
			if (g->adj == 600) g->home = 1;
			g->core = g->home || core(g->name);
			if (g->adj) g->zero = 0; else if (!g->zero) g->zero = t;
			if (g->zero && t - g->zero >= 4) g->front = t;      /* shorter: a broadcast or a query, not a program */
			if (!strncmp(g->name, "zygote", 6) || g->name[0] == '<') { name(g); g->held = -1; }     /* it had not got its own name yet */
			if (g->adj < 700) { g->idle = t; g->done = 0; }
			if (g->ice && !frozen(g)) { g->ice = 0; g->awake = t; g->done = 0; }     /* thawed by the kernel */
		}
		closedir(e);
	}
	closedir(d);
	for (i = 0; i < MAX; i++) if (!a[i].seen) a[i].pid = 0;
}
static int num(int c, char **v, int i, int d, int lo, int hi) { int x = c > i ? atoi(v[i]) : d; return x < lo || x > hi ? d : x; }
int main(int c, char **v)
{
	int limit = num(c, v, 1, 70, 40, 95), apps = num(c, v, 2, 0, 0, 10), pool = num(c, v, 3, 100, 0, 600);
	int reserve = num(c, v, 4, 50, 20, 200), freeze = num(c, v, 5, 1, 0, 1), fast = num(c, v, 6, 0, 0, 400), rounds = c > 7 ? atoi(v[7]) : -1;
	int i, turn = 0, choke = 0; char w[32]; time_t change = 0;
	test = rounds > 0;
	if (rd(APPS "/memory.swappiness", w, sizeof w) > 0 && atol(w) > 1) usual = atol(w);
	mkdir(ICE, 0755);
	if (!test && access(ICE "/cgroup.procs", F_OK) && mount("none", ICE, "cgroup", 0, "freezer")) freeze = 0;
	if (!test) thaw_all(0);
	if (!test) natives();
	/* the first three minutes belong to Android: it starts, ends and starts again dozens of processes */
	while (!test && rd("/proc/uptime", w, sizeof w) > 0 && atoi(w) < WAIT) sleep(5);
	for (; rounds; rounds -= rounds > 0, rounds && !test ? sleep(2) : 0) {
		struct app *best = 0, *old = 0; time_t t = now();
		int now_top = 0, open = 0, full, full0, short_of;
		if (!access(OFF, F_OK)) { thaw_all(0); continue; }
		scan(); memory(); full = pool_mb(1) >= pool - 4; full0 = pool_mb(0) >= fast - 4; short_of = avail_mb < reserve && stall() >= 20;
		choke = short_of ? choke + 1 : 0; short_of = choke >= 3;
		if (!test && ++turn % 30 == 0) { thaw_all(1); to_storage(pool); if (turn % 300 == 30) natives(); }
		for (i = 0; i < MAX; i++) {
			struct app *g = a + i; int hold, tier;
			if (!g->pid) continue;
			if (g->adj == 0 && !now_top) now_top = g->pid;
			hold = g->adj == 0 || (g->front && t - g->front < SETTLE);
			if (g->core) hold = 2;
			if (hold != g->held) { put(g, "memory.swappiness", hold == 2 ? 0 : hold ? 1 : usual); g->held = hold; }
			tier = g->front && !full0 ? 2 : 0;
			if (tier != g->tier) { put(g, "memory.swap_disk", tier); g->tier = tier; }
		}
		if (now_top != top) { top = now_top; change = t; }
		for (i = 0; i < MAX; i++) {
			struct app *g = a + i; int idle;
			if (!g->pid || g->core) continue;
			if (g->front) {     /* a program with several processes counts once */
				int k; for (k = 0; k < i; k++) if (a[k].pid && a[k].front && !a[k].home && !strcmp(a[k].name, g->name)) break;
				open += k == i;
			}
			if (g->adj < 700 || g->uid < 10000) continue;
			idle = t - g->idle >= SETTLE && t - g->awake >= SETTLE;
			if (g->front && (!old || g->front < old->front)) old = g;
			if (freeze && idle && !g->ice && !stays_awake(g->name)) ice(g, 1);
			if (idle && (g->ice || !freeze) && !g->done && (!best || g->idle < best->idle)) best = g;
		}
		/* another process of the same program is still in use (Play on the screen while its background part idles) */
		for (i = 0; old && i < MAX; i++) if (a[i].pid && a[i].adj < 700 && !strcmp(a[i].name, old->name)) { old->front = 0; old = 0; }
		if (old && t - change >= (test ? 0 : 3) && ((apps && open > apps) || short_of)) {
			struct app *o = old;
			if (best == o) best = 0;
			shut(o, apps && open > apps ? "more programs than set" : "the device was choking for memory");
			continue;
		}
		if (best && used >= limit && t - change >= (test ? 0 : SETTLE) && !(full && (best->tier != 2 || full0))) {
			best->done = t ? t : 1;
			out(best, anon_mb(best), fast, pool);
		}
	}
	return 0;
}
