#!/usr/bin/env python3
"""Zerda-Q 0.3 -> 0.3.1 (more choices in the installer) and a smaller copy of your Open GApps pico package.
The originals are not changed. usage:
  python3 goya-zip031.py Zerda-Q-0.3.zip open_gapps-arm-10_0-pico-20220215.zip     (either file alone works too)"""
import base64,hashlib,os,re,sys,zipfile,zlib
NEW={"META-INF/com/google/android/aroma-config":"c-o~|>u%dd7XF{7IIG11GO93=Y^P1yY^&OeYt**9lAUZ80fG@Zln9d?W;n8<KK*`YW=N6pHM@XelbmzE&+*^sKT=2H<-gvNQLAuCNp7T$MJTB|noiC~befk&q^Z<B8Wkd3%9q2SzZbkn^5jb?O}C>}_9YjY?DVMPiFNjVZlB*uT_!4LkbbZq3`nHKQrrO(E3;IZp+x!S&6_*tk-SYp%jiU;;@gI<#GLl&EHUyftS}bxScWp2OHIT6@HIolDmPk|sS;7Q(`OK4;#X5OS4O>@%Ec-bI>0AB84T}W44%L^U<|XAne2A5WR=+W7ey*XDc2%_bZ1K4B>94bA;6Il^HiE32pCX)lVP{>%4Ef>zrMbjugc9_ePg=il7CkRe_1<!4cym4tGP2kOn5H3?n}VWeD2M*M}K=qosBFz%r}2Q@PgD3Xp}2_(6lx0)iNmwKR6&kcZ^N5^OskHL7$ZNkAr|NK!nv=i;}{n$QLpSnAUHW3qPGnackuylHb@8R^vQMVpwPaW2Ry*Q<zQWtCl~F{ARx7_{CH%_;2$x2~}R7{+9b=CIZ`a>zKshB$sr3N(f*Ca~^4xL^SAs&L?@p6Ht2nmVTN4vqL}JYfhZQmOoJEmsbE{o@<$g%4I+%lH5Z=&CU`0o+GJj4hiFP;8LrF7FkImj|e&#*bOgQlGF&3D4-*iu`OdnGJu?W%1voxhD2rOsNAyq&69TAu8S(_z0&MMk!mTTO(lek-m+Hr@W=7S(p-5mOw#!bUyrOyIU?B07H%%Wn^xF0lt;wMRE9=Iu+=-n-M)*ut>?*m9{g{G2C|AQqmWJZY_h{Tm>&p!ugu-xufrdKONA=S1m54V9ml`QoyC20Y>=yuxCh|r#zs?k$Mv*U`lf6qh0O&bHY8UTmm1D2M7xHmG}-11s&RN@gS?6;hWofgWr4uuIx&EVNX0QhLdhRf8AGL&@lq5;=_`muZ$$2BrIi*mGfK-=%vz;Slv<>cE>p1~uvvm43_&6c)hdU9{*;Arrr=Y`l2EG?<~gv$KP18ygk-Taw3c(4Yqc(=t^tnFP_%HR2&S}eRoGH@mWyJq0h@*>!Nzrt`t$oFk1WN`ObU(Grd*aUk*QRMTFShJJr|2Si4zAt3PZ`!kfe!$E0scaQQyK{YV=1R{`MJ8(p)rcCMBk%C=sbzlr`lRF(-^qw;08<kP4l_*(gd%VZjnv1~mMU&VLW+6eJ6=kf_Ev&9<4U3L8we-g@&VrWSLSA>@#02GxXlen=vz$mk@?xR3t{m%>@x)~M@WxWu{yEthZwp@<`}WVzR)alS~Ca!F+-v>`2v6cYC6MCy!P4#nSVnZv-AhRaVxdw|kvb>JZ32)6}hYndzVk)?MryM!ank~8kzhA%V(p#w{ZL%~612s<s~RViD!De}$Q)-cCmhFFY9#xVr4jK*JAB2Cadec>yFMn(~`fJ%l9=%<QNqMvJbmUhb$;sK4$MUFqZ3Sbv*07YiTcr0lJmKdj`W6AhDCOG5SjP@Dk<I9Q<qML2)zLSTdys<%r)_|0^a=9!oFny`qYR>Nqi_=JTmz_2^ZQ!tRSjvE|ONfe)G~kiROzEw0J!h^UPLymzYMsMs;SE%;`+Z4TsVtyRYE>0O+NhPT0IkT|W=vh7vmO;_>U(VatB=!5(zZ^B7^7*k`?+AhkO|jcYamrR`)-Bpvsuv^7R_SnT8C>it{pTCe_o-Yu;etC)i6USG2q{bhn^drDVD;lFd#Z>hbx3h=56idXxO?gqc^rf7Pbg+(Hh$0{o23&v(xdQ^?52WZD78M&;=`Z9Nv%k`u@-8Uj+olsNpTu<7qU5`55ffRK2g{q$*K8-lDwFf{U~(R>-_sW*anb>9CKPXxQ(&aE33Cr|kMVCYK0@4K3VN!O3whqhy7VX3%Hk{Tlf`4bOyLK#qasbI|5fCk2<7%BuZFr)>Cls(7fiW!c*VK2v#|Xij6?9h7PK>mzH6_K=h}Zupdt$*MGS{XR}o=>{n`2DoS`U9{A~e{{vd<{0;%xyWr1sRie%vTc~#dhV)%i(O$`GQQSxPP1uK2a|ag^aIQhn64_M+vI7CVGARydhg>%`#VT!_$0~!qtxoeRfB#U>9EBoL#KWc<#h|C;70u<&W|nG>iBpZ>8BQ>y5T;K^rnSmsy6t9Q~NC}+peBQYKKDUn$y#0!<H>vzp&Me8^xkEo41<Db~+FG?fIPU5<|0S+yb6WaQ{JqId_G-_lj!9<%@WY6$@ADP<Wc33pea__U-3q^o_=~qgCn~f)6~}U`OyuuKkA0-$8Ew0dj}`8@YoA$i4nPa>ECdt?YexuepcL3*XOX{{c3G`}rKS`0T_97k-P|itk1{ct&(rG@5MI8fk^S4L1tZ$))l;mh;K+_#N*Uc0vq`h0poudODeoTF1Wndw>t8?NcuE{^)3QKHkCgCA|hXJK8x$@%D%BPcM$g)7G&s)E?k`baHX}{&WY%)@2WIIX%6&YMr_g?2k_-lasTy>OP4p<u5O1ZPhs#EBQvVHf`(kit}W0)@IC}_lMKTq>X94Rq;GJ8qapPx*p&G#{a&Wj@kge-g|(nKgQ?dHh{0~9$+@PzBq23yDDBCU%}%iZM#$z+k<qP(}3|CugeFQIl*&l*e*#dzeX6-?_U$C*0QXzwBmKx=lpa2iKlxv79|eWE|qZsA+OI?x(C-b7T*i&=r<NOPsrQb3Ol+urcaaWDZM{E8_yn;XR8G((Zkdq3cg%o=w0F_Y!u%EF!W`@aQd^Be64fk3F`?RRTHz_qVwjny~}}?e#Y!}#?0tf$h~N);a$vxK`InEQv+8-2>Kc}0VRvhH)M)eP}W|I_*#vdq<2X}oL}3USId$gezz+-Yt>x&;<epA?NrA5_pkmR0*|a<{WWjCGDg{$y-noW&EC9;d_;2|jA3CYfi1);jo1LVm>l%~!K-Fy2SbeJJRJ`Xu~f=e2DdIoz2w^rFKxYa>_+Fd1$KvYtlV|Rt`wT#i`7`r+N1uzYiCcVTbao(i=Hn)&u*@;Z{antQ;S&#4@>62ACWDt0jk7FeV;sy5l)a1R-UU{$>zeH*WU2PQ*@vnMNV+YVX*!AnRu7XX@O8KO`Qn#jVuThyK(ysn7`qromx~^d=5n(1*`0?W5q8R8vBF`wI+LQC8u)FUH7UjfnC8hHw<kG_R_|cqTV&&(p&8sI9>vpIxXu>gD{nEVrBQPX(=J1UAxwDR^DoawKeZvjcG5mjxzu6z|I(a({$gyB&M!}b!TcEwdN@;=V)5p4%ZUz)SaaLFBl=hIR",
     "install/zerda-q.sh":"c-pO6`*Yez68_oz6}?2aHi>!0Np{V#cLZaH^78=4yGia`LX1F#9;_t%i0%LVzV4Agfbs5a-B!v-Gd(>s{rtMMuYM>;1II5%<J>FyqQaqB{1@$<`-(0*R4Y|>sp${Hz!_4tQXo4BsdrlJSF4pW{#5rV9xJ*H!U+x3*zt$*9tSgPOpYJLrt7M(1kO>crqMo4!(gDu8Y^o;(LDw|9vX$F7tzp+P0*QPOhr;AINXL#tRm|5+ZQE}O=$<y@hsXUPeqYAQiT$o1fzW_$KJI3{r7URWyuXj*s~Q(??Y!aj%mj#P_0sXPiFM<&p*@7$ce|ZLCFfdvW)y%z?P?-e(tJaJRDu^7ZZk0b^6#auF8X1bUz60>U45`#P6AX>T<k>QLWPjPZ{&m=8nPa%k}X=`!g60)lGTe2G*qPdDg(4RHoGm*!P5{w~^)@XfB23awE-q(6pLD)Y?e2_mpcjy9b&I56@6lr&Vw|X!bQPeqbu71;eL&IjAhx`qU8Vm|@_VWosNbma5ZND%u1J{Z9X;AAclJ&PRmeJLL`R{wa_7$48mx*W6c(v)J;~NGwFwKd?mkxS#gl7*|gs;D?JuIkNpzS;$4)b@C=dC#2$(K=rrsYb<!mMdtlZ0h|<$fn8qb>6c%~fEsyH`9qlmQE~z@VA4h{Ux#)2Rvo8t{Me>#ZFh~oMc@3y^yGOP%c^<&sevyU7j;s1PD~ZqdFBao<0D05vx--G<QHoO`yOu7HY8SMLU`9yA49g3lfDHzzMI7&FW-1&Cc3uZ6!3@IFQPhs=DNJzjAivJg6=!5_CDQ?Rj3H(a3b=8nIEg+E<ASz?;PA?JR*PQ4OFO|H&j+|qr!XgAce7cqtZ3Z0c%u9rXPSZB;WK@ZVMJ;y5!f%Zx}m#Au}d9rsbMZlvtF^49rOJ8c4OkN6wzSP$$P`qwpa<9~M#P)A%eQ^L9eT8)om*w(+*n@E=4EWW0OYPQ{{JyDSHFd^>>D+(_}-QK+Vr|Bq3nd_pNi(Yowwb+R3npB*Z-BEgxTtbzy>3r9qnUVYN2kXMJ89ap6{*ntpm%e=PSuVml~ZcIP%y@r9rO%D-~5<-2PDBxHZ7KCIbTaw{rrNnLm!e{4rl@G_7Kn**SH`PL6?qr$MfI;Lc2&J0RuhFm&ERn#C)@TIf^R1#X1lcH;r+G43pO(+X#~LeB2&;v9>R=By`$ePnlo!F)>`2(Me>2}9Y|3sJmo$hP)k<xTqKPwYRLSDo;dgC=0PLIOQ!%EyDizOYPmjlN^C7ed4=ixd0JDny&aUaZfCnN@va@LC%XPoq>nF+yRXhuQc2do0`&$JT!Or~m#AGysVhqD5BS%cl*cm|8YsV8~EB;Q~|A~;mX8ve*6x^G)j_nxR*`0D*tp6$NKMXin4QEzd(!21;VCJ~PbX*34Aa(;2z9*((!H-ykBNa;;G^R_QlxN22&X4@?cJ#<8`ZfQpzAh}T3_V4rm0ChFEKvv!EJh|`W0xSKmkp_>A}(!*P=~sU_ox`KDH}b^;y^mCvcdf^74LX@e$a-!S;P-yxytlmM_)P@Jjlj*RsQZQ-!vzZ(2?5la}xXuxvd9EWC@vz9qQM{J%S~UlO6Jd+!m1^+%_csq_>99lla3^Str<r6F?*185xxj3L+=)*(K_FT&r&AL{rziFF8Y=+Qv=G8r_uVs$~&o-`0#NHXS#0ri{y<F1x(#@cFf~$x$EhcfUCEC;0W*?-FCdtJsAcy!iX;#{}EK8f5isio`A=f>Ept`axnSycc`%T(CAmUeuVVX*?IK9#SE;9VTHQ$(HBGP_xd9^_*Zn=qk|^uSPyPY<5m4-yb7W;UCfrnRH~j=G{H@%>mNj2@v2C;w;e_l9A(&=+=w`A;!ut<+Y35@s0DwF&($NXYG^ZhZA&<dcVPJPLm%Vx}?iqyDNVf>g2`MA_c=Ol5sarZy7tdXm<N&&C|A4@}J0gGb9fvaXIZJ@z+nH^H=@c&?sVc=xs8z5Egt1qB8tl5tmWhAQ0{2xh?D#as=#LtZ{0YKC`e>*v{U@+T1AO5()OT17@p3y0%)2-XI5^A0GDFeR=~EE~Hy#@`MG?Z=W6YKVcAPNCLNU(QF;J4^~gsPfp`-Rp0?_0l-*5^PG>(k?Hs^TET#=0RAZ9Hi$*9>IR8BYJ4+3o}c%xjX_-}B}Qd`=UZ{aEgFN8<BbYh@=^Y|Q|bD|;WP0r@!CQEKpoMa$4tFKIdZ<Mb?aHqXkssrzVQ(47b{OxMy0d&6Esl75i#CvUSX_?v3DQdV|e9KiCf?TaRBr8xUAVETmfu`gzJV5*gB*BAVES0(A?G*#OY1!s3ei2_?e;XJk-^G`LW8EF#aL<sEV5G87Uvu4tr@~2*D{G8p7FTy>BI9PmGRn7Q1x$^<z02T4p%pCoW{l9O>p;bpUfipA91pLe{7^i((YA4A(p}7Ti1lWQ;jJC29_Q7-30jOSZ;15F7B67XU)@R+|hUji?;K`3UF7OLopU!&R|j%A8Ifg^b75)116Xd${u~g6npbHqri7_X5Bjo{e+8>@!mS@G&^)LVzf*gQ3!j#`ItJatz*mXH%C)puYg<ucy(Um?LiO-yq$@P_2~#2VCteV$7T|n=(sa5k7jKni~u{#G(k^ghs>Av2DP2KX&g+bP#A;(qh_AyA)bPyA&*{o$mQ5ODC(Vq-EjE#U~P$)CSLI&86K8=x%{6ZZ|0{<-$fbH}hZ$wNNK}E<VR^jXA1F%kAH?fI`H;M4Y(*IY)>$8qDENL!B7^sgvASM$cGn47LA4#-WEiVJCwa;^epE>!Lz~#U~<ENP+L(i^bc43wRnyO^CWuxxp<1F%Cr*H7~p8-6kxAvH83t!o<<}`O!(6Jja5Zcve3NZs+s!p~;+1%gtE`m+ZkWC5Q3a&z%g%EbV8<Olexk&fRCoP(R)jnYQPf(*^NK>m^cUwM^HVxh76=-Az{=cFqm}8#b>ybhv0v$xoX{XPv{&iz|A%dN?&lJ`lVL-=>Q%x}CHB^Ox>ja7o;o27${JIz~Ri7UGVt$5qHME9J9M?CWPa<(Z=+FKR*btHX!pL@nv0i)^}nJ{4PK!JTEKL?@c0)Xi3_-Rn_hqad1=h3<+oa9k(8Pgk{n?RT5KrClDf${(trA3C1L#S+`P&9-g_DBn}T9^=HOUp(PnU@1mF=egOg8bQ_J#`%vhc$wte#i(o~b&I~rrWK<sh_0jAXoSGR&m}l9hf()A`sG(tf`6LS4mD}&$J%A>B|lEbo_FI^to={z({}F#t3<%_w6<5qT8i^#%BOdJd3NxUadYFT={h&+`a>mSP%}4nWUi-TG;v0Aetm?FqxMT2b+$e=ef$kM&~o4GP9v+KO+}B(rsbkazj9}3J8dTIoE;Wxg{SS6daF)p#7FySiX0J<t89ejS-gw7fKET^RGgqc9g!vWGr%aUpd?*UrQI#ylx)A~GVRdJ3ub{#s7wUDJktpJV?w>fFabbG6*@&4gsgM}aV_R=q+E#NB5l%hzKgWNA_l|v0=gZ!^%4ktCDNIKSHwupbGVL*$7Zav2N#X9ejmvkt$uTk!MG0Op4$S1k#4^IkD^<&BVLl5rUG+ey42RW!(LJtK2rs(;sA{komD)!lG9WC<uHa66lRT0Uy6oxSfUXeFdbbvQ?*NnA`Uv>uOvHCZbx(<%t9^8!me&#IIFN>YaS94NSyqZzWz}9_v>tX$<6?0<aEb;)X#1Z#c!m2{FqO8<kKh3C0`)jL|7OVvs>vl#f|*AJ6wG4Su!OPQHH&IH*=@CeQ|S_Zz2fz@~^8S1Cv+f9WlpeJ|l?;lTLtCY23yxqO^*m?`(x6|GlDHd{IJ#pnkV=N;@#LN<mzK5V}$3yr<)javdEzSSQJ6wY7T5W;3mbjUsg8yVTnnfOcxmTt6)fV6BKjHx**$+hr@6|MAN6Zmk3sB=bPPyR>fKRclzRr0+aGpzh(mt-TECxBf5gx^4l!y8T1%`}6k~TkSk!J=i9VcZ<%bID)_(G~dR^&Q$sEp_(1fZKdCl4x7Ecd^x%}KR=O&ZX5ll&+W#$$~XU{gKv<H4|r-`T=Zo6u-k5bX*a6h{N7dbf`7L)3I!t+^?*`>6Tyw%rf<BM_6pp2Tbuzd?csx`Z_f|;esAwt0^F^kgKVq0-sew(u$Ny;Blt*Vx;M_GsIv^-HTrwKsG*Els#})-a&g;fq&*n!*l-u7PQNyEvqtxDHsH;N%u;FjEU%Rz0X^D9iGzzSkUizkI2<Ic!X56LGn+zE&|{VzR>vtRdlHY`j<~sGsU(a$^C+I&C~|{1Dn;YEFlp3j@#W)Koam~I<}9Ccxe}IdAn!9d2`P1KMskwHnnjmoQ5b{A-ri4@3>E7hQ3Xp&0~Wvuj=|^3lDLjPyW;_QkRd4aq>&xr#tIq}0e9W8Qt6c$)?{>`R<u}+or${7vL7nj1jZ|@&%}<W5GxDIZoH6gw#PR2VcX$&76I*R*frN7w>&(2!Ca`#cETv$m=DEXlADO3q)ot1A<<ZsGY*8GkubN^vR7F8{Ns7k>tX1XY*a_r)-1$lz2swputVLT`}Rp1xwV*Mvf;uuI$|5gf4w^bT^wh7BfqY8MiNW^OPvuG-KbIDRL0}mgN_HIMxM^juaJP1&6R`x!o0#!Qv6X6j9f;D0ywiN5%!$oAKsQP%7V-<nh8rinT0otzb^iVmAQY$NrnKvC>f)??)|1Lp`LZ7JeXk|*sEPWL2uAM2ZG`Ld`nq_Ua*6&>MT^*EoJ-?Q9UQ!!T$mY^w?J"}
if not sys.argv[1:]: sys.exit(__doc__)
NEW={k:zlib.decompress(base64.b85decode(v)) for k,v in NEW.items()}
# left out of the Google package: text to speech, Android Auto, calendar sync, setup wizard (the ROM has its own),
# restore of an old backup during setup, carrier setup, feedback
DROP=["googletts","gearheadstub","calsync","setupwizarddefault","setupwizardtablet","backuprestore","carriersetup","googlefeedback"]

def gapps(src):
    out=src[:-4]+"-slim.zip"
    with zipfile.ZipFile(src) as z:
        if "installer.sh" not in z.namelist(): sys.exit(src+": not an Open GApps package")
        t=z.read("installer.sh").decode()
        for name in ("core_gapps_list","pico_gapps_list"):
            m=re.search(r'^%s="\n(.*?)^"'%name,t,re.M|re.S)
            if not m: sys.exit("the list %s was not found; nothing written"%name)
            keep="".join(l+"\n" for l in m.group(1).split() if l not in DROP)
            t=t[:m.start(1)]+keep+t[m.end(1):]
        with zipfile.ZipFile(out,"w") as o:
            for i in z.infolist():
                if any(i.filename.startswith(("Core/%s-"%d,"GApps/%s-"%d)) for d in DROP): continue
                if i.filename.startswith("META-INF/") and i.filename.upper().endswith((".SF",".RSA",".MF")): continue
                o.writestr(i,t.encode() if i.filename=="installer.sh" else z.read(i))
    with zipfile.ZipFile(out) as z: assert z.testzip() is None
    print("done:",out,"(switch off zip signature verification in TWRP)")

def rom(src):
    out=os.path.join(os.path.dirname(os.path.abspath(src)),"Zerda-Q-0.3.1.zip")
    h=hashlib.md5()
    with open(src,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    if h.hexdigest()!="b2e01c62408e4f88a7acfeeab1d9b6b9": sys.exit("this is not the 0.3 zip (md5 differs)")
    def go(z,off,real):
        at=0
        with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as o:
            for i in z.infolist():
                n=zipfile.ZipInfo(i.filename,i.date_time); n.compress_type=i.compress_type; n.external_attr=i.external_attr
                if i.filename=="system.img.xz":
                    if not real: return o.fp.tell()+30+len(i.filename)
                    n.file_size=i.file_size
                    with z.open(i) as a, o.open(n,"w") as b:
                        for c in iter(lambda:a.read(1<<20),b""): b.write(c)
                    at=o.getinfo(i.filename).header_offset+30+len(i.filename)
                    continue
                d=NEW.get(i.filename) or z.read(i)
                if i.filename=="install/info":
                    d=b"".join(b"OFFSET=%d%s\n"%(off,b" "*(10-len(str(off)))) if l.startswith(b"OFFSET=") else l for l in d.splitlines(True))
                o.writestr(n,d,compresslevel=9)
        return at
    with zipfile.ZipFile(src) as z:
        off=go(z,0,False); assert go(z,off,True)==off
        with open(out,"rb") as f, z.open("system.img.xz") as a: f.seek(off); assert f.read(4096)==a.read(4096)
    with zipfile.ZipFile(out) as z: assert z.testzip() is None
    print("done:",out)

for f in sys.argv[1:]:
    if not os.path.isfile(f): sys.exit("not found: "+f)
    (gapps if "open_gapps" in os.path.basename(f) else rom)(f)
