// SPDX-License-Identifier: GPL-2.0
/*
 * goya_ramoc: RAM overclock for PXA986 (goyawifi). Loaded by zerda-oc.sh
 * only when the owner turned it on.
 * RAM clock = PLL2 VCO / (2 * div) and VCO = 26 MHz * fbd / 3; div is the PLL2P
 * divider, 1 or 2 (fbd 246 div 2 = 533 MHz, the boot value).
 * Writing "rate" ("fbd div") reprograms PLL2, and only when no unit is running from it: the caller
 * pins the RAM to 312 MHz and the CPU off PLL2 first.  No voltage is touched.
 * A reboot restores everything.
 */
#include <linux/module.h>
#include <linux/io.h>
#include <linux/delay.h>
#include <linux/mutex.h>
#include <linux/of.h>
#include <linux/cpufreq.h>

#define BOOT_FBD 246
#define PLL2_CPU_KHZ 1066000	/* this processor step runs from PLL2 */
#define MIN_FBD  141		/* VCO 1222 MHz, the PLL's floor is 1200 */
#define MAX_FBD  288		/* VCO 2496 MHz, the PLL's limit is 2500 */

#define MPMU_POSR 0x0010
#define MPMU_PLL2CR 0x0034
#define APBS_PLL2SW 0x0104
#define APMU_DISP1 0x004c
#define APMU_VPU 0x00a4
#define APMU_GC 0x00cc
#define APMU_PLL_SEL_STATUS 0x00c4
#define LOCK BIT(29)
#define CR_EN BIT(8)
#define CR_CTRL BIT(9)

static void __iomem *mpmu, *apmu, *apbs;
static u32 cr_boot, sw_boot;
static DEFINE_MUTEX(lock);

/* who runs from PLL2 right now; 0 = nobody */
static u32 users(void)
{
	u32 sel = readl(apmu + APMU_PLL_SEL_STATUS), gc = readl(apmu + APMU_GC);
	u32 vpu = readl(apmu + APMU_VPU), disp = readl(apmu + APMU_DISP1);
	u32 u = 0;

	if (((sel >> 2) & 3) >= 2) u |= 1;	/* cpu */
	if (((sel >> 4) & 3) >= 2) u |= 2;	/* ram */
	if (((sel >> 6) & 3) >= 2) u |= 4;	/* axi bus */
	if (((gc >> 6) & 3) >= 2) u |= 8;	/* gpu */
	if (((gc >> 20) & 3) >= 2) u |= 16;	/* gpu bus */
	if (((vpu >> 6) & 3) >= 2) u |= 32;	/* video */
	if (((vpu >> 11) & 3) >= 2) u |= 64;	/* video bus */
	if (((disp >> 17) & 3) >= 2) u |= 128;	/* display bus */
	return u;
}

/* vendor table: VCO range and gain for a VCO frequency in MHz */
static u32 range(u32 mhz)
{
	return mhz >= 2400 ? 7 : mhz >= 2150 ? 6 : mhz >= 1950 ? 5 :
	       mhz >= 1750 ? 4 : mhz >= 1550 ? 3 : mhz >= 1350 ? 2 : 1;
}

static int program(u32 cr, u32 sw)
{
	int i, ok = 0;
	unsigned long flags;

	local_irq_save(flags);
	/* software control, off */
	writel((readl(mpmu + MPMU_PLL2CR) | CR_CTRL) & ~CR_EN, mpmu + MPMU_PLL2CR);
	udelay(10);
	writel(sw, apbs + APBS_PLL2SW);
	writel((cr | CR_CTRL) & ~CR_EN, mpmu + MPMU_PLL2CR);
	writel(cr | CR_CTRL | CR_EN, mpmu + MPMU_PLL2CR);
	udelay(30);
	for (i = 0; i < 100 && !ok; i++, udelay(5))
		ok = !!(readl(mpmu + MPMU_POSR) & LOCK);
	/* hand control back the way the boot loader had it */
	writel(cr, mpmu + MPMU_PLL2CR);
	udelay(30);
	if (ok && !(readl(mpmu + MPMU_POSR) & LOCK))
		writel(cr | CR_CTRL | CR_EN, mpmu + MPMU_PLL2CR);
	local_irq_restore(flags);
	return ok ? 0 : -ETIMEDOUT;
}

/*
 * The processor's 1066 MHz step comes from PLL2, so with the RAM clock raised it would run at about
 * 650 MHz.  It is taken out of the frequency table while the RAM is above 533 and put back after.
 */
static int cpu_step(bool present)
{
	struct cpufreq_policy *policy = cpufreq_cpu_get(0);
	struct cpufreq_frequency_table *t;
	static int at = -1;
	int i = 0, ret = 0;

	if (!policy)
		return -ENODEV;
	t = policy->freq_table;
	if (!t) {
		ret = -ENODEV;
	} else if (!present) {
		for (; t[i].frequency != CPUFREQ_TABLE_END; i++)
			if (t[i].frequency == PLL2_CPU_KHZ) {
				at = i;
				t[i].frequency = CPUFREQ_ENTRY_INVALID;
			}
		if (at < 0)
			ret = -ENOENT;
	} else if (at >= 0) {
		t[at].frequency = PLL2_CPU_KHZ;
	}
	cpufreq_cpu_put(policy);
	return ret;
}

static int set_rate(const char *val, const struct kernel_param *kp)
{
	u32 fbd, div, cr, sw, mhz, ram, u;
	int ret;

	if (sscanf(val, "%u %u", &fbd, &div) != 2 || !mpmu)
		return -EINVAL;
	if (fbd < MIN_FBD || fbd > MAX_FBD || (div != 1 && div != 2))
		return -EINVAL;
	ram = 26 * fbd / (6 * div);
	if (ram < 533)
		return -EINVAL;

	mutex_lock(&lock);
	u = users();
	if (u) {
		pr_err("goya_ramoc: PLL2 busy (%#x), not touched\n", u);
		ret = -EBUSY;
		goto out;
	}
	/* only the boot value, or the dividers that were tested: PLL2P = 1 */
	if ((fbd != BOOT_FBD || div != 2) && cpu_step(false)) {
		pr_err("goya_ramoc: cannot take the 1066 step out, not touched\n");
		ret = -ENODEV;
		goto out;
	}
	cr = (cr_boot & ~(0x1ffU << 10)) | (fbd << 10);
	mhz = 26 * fbd / 3;
	sw = sw_boot;
	if (fbd != BOOT_FBD || div != 2) {
		sw &= ~((7U << 14) | (0xfU << 17) | (0xfU << 8));
		sw |= (range(mhz) << 14) | (range(mhz) << 17);
		sw |= (div == 1 ? 0U : 2U) << 8;	/* PLL2P feeds the RAM */
	}
	ret = program(cr, sw);
	if (ret) {
		pr_err("goya_ramoc: no lock at VCO %u MHz, back to boot value\n", mhz);
		program(cr_boot, sw_boot);
		cpu_step(true);
	} else if (fbd == BOOT_FBD && div == 2) {
		cpu_step(true);
	}
	u = users();
	if (u)
		pr_err("goya_ramoc: unit switched to PLL2 during change (%#x)\n", u);
	pr_info("goya_ramoc: fbd %u div %u VCO %u MHz RAM %u MHz\n",
		(readl(mpmu + MPMU_PLL2CR) >> 10) & 0x1ff, div, mhz, ram);
out:
	mutex_unlock(&lock);
	return ret;
}

static int get_status(char *buf, const struct kernel_param *kp)
{
	u32 cr;

	if (!mpmu)
		return -ENODEV;
	cr = readl(mpmu + MPMU_PLL2CR);
	return sprintf(buf, "fbd=%u refd=%u lock=%u users=%#x cr=%#x sw=%#x sel=%#x\n",
		       (cr >> 10) & 0x1ff, (cr >> 19) & 0x1f,
		       !!(readl(mpmu + MPMU_POSR) & LOCK), users(), cr,
		       readl(apbs + APBS_PLL2SW), readl(apmu + APMU_PLL_SEL_STATUS));
}

static const struct kernel_param_ops rate_ops = { .set = set_rate };
static const struct kernel_param_ops status_ops = { .get = get_status };
module_param_cb(rate, &rate_ops, NULL, 0200);
module_param_cb(status, &status_ops, NULL, 0400);

static int __init ramoc_init(void)
{
	if (!of_machine_is_compatible("marvell,pxa988") &&
	    !of_machine_is_compatible("marvell,pxa986"))
		return -ENODEV;
	mpmu = ioremap(0xd4050000, 0x1000);
	apmu = ioremap(0xd4282800, 0x400);
	apbs = ioremap(0xd4090000, 0x1000);
	if (!mpmu || !apmu || !apbs)
		return -ENOMEM;
	cr_boot = readl(mpmu + MPMU_PLL2CR);
	sw_boot = readl(apbs + APBS_PLL2SW);
	if (((cr_boot >> 10) & 0x1ff) != BOOT_FBD || ((cr_boot >> 19) & 0x1f) != 3 ||
	    ((sw_boot >> 8) & 0xf) != 2) {
		pr_err("goya_ramoc: unexpected PLL2 setup cr=%#x, refusing\n", cr_boot);
		iounmap(mpmu); iounmap(apmu); iounmap(apbs);
		mpmu = NULL;
		return -EINVAL;
	}
	pr_info("goya_ramoc: loaded, cr=%#x sw=%#x\n", cr_boot, sw_boot);
	return 0;
}
module_init(ramoc_init);	/* no exit: it stays until the reboot */
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("goya RAM overclock");
