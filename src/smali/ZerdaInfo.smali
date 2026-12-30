.class public Lcom/zerda/ZerdaInfo;
.super Ljava/lang/Object;
.implements Landroidx/preference/Preference$OnPreferenceClickListener;

.field private taps:I

.method public constructor <init>()V
    .registers 1
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

# the plate and the version row, above everything else on the page
.method public static add(Landroidx/preference/PreferenceScreen;)V
    .registers 5
    :try_start
    invoke-virtual {p0}, Landroidx/preference/Preference;->getContext()Landroid/content/Context;
    move-result-object v0
    const-string v1, "zerda_version"
    invoke-virtual {p0, v1}, Landroidx/preference/PreferenceGroup;->findPreference(Ljava/lang/CharSequence;)Landroidx/preference/Preference;
    move-result-object v2
    if-nez v2, :done
    new-instance v2, Lcom/zerda/PlatePreference;
    invoke-direct {v2, v0}, Lcom/zerda/PlatePreference;-><init>(Landroid/content/Context;)V
    const/16 v3, -0x3e8
    invoke-virtual {v2, v3}, Landroidx/preference/Preference;->setOrder(I)V
    const/4 v3, 0x0
    invoke-virtual {v2, v3}, Landroidx/preference/Preference;->setPersistent(Z)V
    invoke-virtual {v2, v3}, Landroidx/preference/Preference;->setSelectable(Z)V
    invoke-virtual {p0, v2}, Landroidx/preference/PreferenceGroup;->addPreference(Landroidx/preference/Preference;)Z
    new-instance v2, Landroidx/preference/Preference;
    invoke-direct {v2, v0}, Landroidx/preference/Preference;-><init>(Landroid/content/Context;)V
    invoke-virtual {v2, v1}, Landroidx/preference/Preference;->setKey(Ljava/lang/String;)V
    const/16 v1, -0x3e7
    invoke-virtual {v2, v1}, Landroidx/preference/Preference;->setOrder(I)V
    invoke-virtual {v2, v3}, Landroidx/preference/Preference;->setPersistent(Z)V
    const-string v1, "Zerda-Rom version"
    invoke-virtual {v2, v1}, Landroidx/preference/Preference;->setTitle(Ljava/lang/CharSequence;)V
    const-string v1, "ro.zerda.version"
    const-string v3, "zerda-q-0.2-alpha"
    invoke-static {v1, v3}, Landroid/os/SystemProperties;->get(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1
    invoke-virtual {v2, v1}, Landroidx/preference/Preference;->setSummary(Ljava/lang/CharSequence;)V
    new-instance v1, Lcom/zerda/ZerdaInfo;
    invoke-direct {v1}, Lcom/zerda/ZerdaInfo;-><init>()V
    invoke-virtual {v2, v1}, Landroidx/preference/Preference;->setOnPreferenceClickListener(Landroidx/preference/Preference$OnPreferenceClickListener;)V
    invoke-virtual {p0, v2}, Landroidx/preference/PreferenceGroup;->addPreference(Landroidx/preference/Preference;)Z
    :try_end
    .catch Ljava/lang/Throwable; {:try_start .. :try_end} :oops
    :done
    return-void
    :oops
    move-exception v0
    const-string v1, "Zerda"
    const-string v2, "version row"
    invoke-static {v1, v2, v0}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    return-void
.end method

# seven taps: search for the dessert that the ROM is named after
.method public onPreferenceClick(Landroidx/preference/Preference;)Z
    .registers 6
    const/4 v3, 0x1
    iget v0, p0, Lcom/zerda/ZerdaInfo;->taps:I
    add-int/lit8 v0, v0, 0x1
    iput v0, p0, Lcom/zerda/ZerdaInfo;->taps:I
    const/4 v1, 0x7
    if-lt v0, v1, :done
    const/4 v0, 0x0
    iput v0, p0, Lcom/zerda/ZerdaInfo;->taps:I
    :try_start
    const-string v0, "https://www.google.com/search?q=zerda+dessert"
    invoke-static {v0}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;
    move-result-object v0
    new-instance v1, Landroid/content/Intent;
    const-string v2, "android.intent.action.VIEW"
    invoke-direct {v1, v2, v0}, Landroid/content/Intent;-><init>(Ljava/lang/String;Landroid/net/Uri;)V
    const/high16 v2, 0x10000000
    invoke-virtual {v1, v2}, Landroid/content/Intent;->addFlags(I)Landroid/content/Intent;
    invoke-virtual {p1}, Landroidx/preference/Preference;->getContext()Landroid/content/Context;
    move-result-object v0
    invoke-virtual {v0, v1}, Landroid/content/Context;->startActivity(Landroid/content/Intent;)V
    :try_end
    .catch Ljava/lang/Throwable; {:try_start .. :try_end} :oops
    :done
    return v3
    :oops
    move-exception v0
    return v3
.end method
