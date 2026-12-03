#!/usr/bin/env python3
"""The World in One Day — Thursday 3 December 2026.

A newspaper front page summing up 3 December 2026's world news in one
1024x1024 PNG: 40 verified stories, 13 illustrated highlights, a world map
with a numbered pin for every story, and the day in UTC.

Stdlib only at runtime.  The Playfair Display / Liberation Serif glyphs are
baked in as 4-bit grayscale coverage bitmaps (see GLYPH_BLOB); the program
decodes and blits them with nothing but the standard library.

Run:  python3 main.py
Writes entry.png next to this file, or to $OUTPUT/entry.png when set.
"""
import base64
import hashlib
import math
import os
import pickle
import struct
import sys
import zlib

# ---------------------------------------------------------------- fonts
# GLYPH_BLOB is filled in by the build step: base85(zlib(pickle)) of
# {"glyphs": {(font, size, char): (w, h, dx, dy, adv, packed 4-bit bytes)},
#  "metrics": {(font, size): (ascent, descent)}}.
# Fonts: PF = Playfair Display Bold, LSB = Liberation Serif Bold,
# LSR = Liberation Serif Regular.
GLYPH_BLOB = (
    "c-riJ31D1Rx$wEOPu795w9q!wvKLAQ$|fR-Nf9JK;!*?z5(O$ClAs6`p$R^qX&;iHAT1z?s4OXvJQcKyOu!9jVFJibo5GK>D48T("
    "(<F2M^DSq&cTz;2+fxRbnRD*B_nzh3zwdmfC3JIDz!C7d>Zbj#k9_H(Z#13%wVU8~pzael)f{!ble}rsP5ajf{O@BmCDr1lOK&<q"
    "2v=s{mC~Bo^2$y%rB$EC2RXMj;qx*sewVvr@D+634e(vz=HM&fx_$6nMpuRF_P|%EJA%c2w*|h6+$~t_cI)6P?ry|lvzvskusevw"
    "T705>BtB7;jtY8YCw>)gqhf}7Rk)do9hLYMqbG`He4>a9QL&!B!t?@h3Vj7P(D$)ir1y#0;(dHVpT@6gG{7R)-Ac27ovv_cR%Edg"
    "2j;$pFSzeU`BzW(UO3%**UXgDy=TqdRp$ou(?5dKld|4-1x`iMs<|6i!|v1X;m?_N4Gw>)RY61kja3uDg&MYM;;>eML3Mrp{P~R!"
    "$v+ouk$)Ow&4H^{txCTFe@5k>c419oVT1LYFT<Y_dl1-@GP{G=lauWl?8#!Qf_n0hRTJ)ozyHswi9s)%L8}IP65<t=Kx==XHZXJM"
    "%-TccpV@cHKWbia@`@|1=U`7t6IRVb7Rb;Cdvc*wK|Q(K2A4j)K>Uez>IG73gT1H|fA5b5z`YRwr_~%K0kF7cTGc_piEk)pAkpjb"
    "<-g6vIs2K5`}dEpcN-K+c8oQP=-BT?GtOrJ2;3PPU5FPm+wrk6La{bCfsZZ3RV|fd2j5vfj(9i1@9gfwrY&?a1Q!eR#ZtJKmiJR{"
    "pTvu9iY^w=o#TA*cvwr<-EIw~#C1olaW+c;v&NZ`#TI?h$;#p%^u<8G0!O+Eja`F6@F@2YU95oOAI$VYahrbBa9S2e%*5AQS7mS8"
    "WO0*Ol@%`2Z(5b8EK0z8oR=&vM<|I}4=-5>_VG!zp0Zo=;vioP!f-{Vk}sCRvJ{P|#dckZtC<aau?%`tBuA+3l*A#E<BJ`@GK%Gk"
    "@nSiW%zil{xH!!P94qeq=-8q1;wkQ<(D64#DD8f|(H+Mb3rp<Te{`+;#lJh;Mns^}i%9z*BF(CqBN3^jW>!^s=zSyOHz%kIY?+|4"
    "h&mKFf9a=8Wg8MEC;h^O?v0v^(A~$%6|5asgsr%Tz)!A3Oat5vcy}T2W=FwFa5KXi3^9}AyNUI7xCumtO6zX9MDVwfgaf`?5N_7H"
    "?bhAi$~zMIl_3S7S?if4iov9<x8Gq<1o%sL&c0iM8E~*HaOCOjnneJ-hX5SK{bmBw5>ktEN&9YS`oq05k9h8upZ$LM?vI4`Zo`o_"
    "PEa|$WrE88-QB;Ope}-UpT6oYTR13#sXJxlvmM(l*0mbgj>Nu@`?R?m_-*YN(p&@naCdey5*ba7*5chmNbwW|MTb%N*??fAWQg(x"
    "q{O`_;cd3=mQU-&>D^-8EkUgZE4NyA`&+Kzb){$0Qbmb(7W3POth;5KA-qI5^9rLCKCO(vH})ELtOJ-qGZD@T#e4xL0(|$&2HQqI"
    "yO7XC-z_oc!qs;tymt$~-1gTn<$aNsluK$NYIdn9uX<%7rW`!=GnTY*ST!&54I}42py+_}?eTkVdm%w6+9{?m<A}IY2yq@rA%4lJ"
    "h-_kzhp9aP1o0TkvT<DE5H4y3a06f{@~-ka=D{fR4kAVZw2aUKH6ZpP`c6XT*n_&lCY)1z2Q9@YEix>{REx!>5#h49>H!0}ZCj|1"
    "?OrmOL5d(sa-Qm=U7|&z!X~4;XIxew#B3w%?w4_OwTQlO+e(yHKM7nqr&cqv;s#J^oG+v7s72?6O(N8q5+`Eq3kvsw>+n|~?WvU#"
    "M}jmQ`T527HA;m@@rlUVhZ16s|It!HC+k$t!)*m>+PZ12I=E}a?Me`!X&94VljOhpBrhq+!*I13DB@czk<fIN_Mk+OA_)hOnwoD1"
    "EC&c^POv72U(l)^W|qi}Y`#eYeFmVUIb~~lqF&b5%LOQ)$u4ktk&gN8aX0)59!teW#diV=u7hqj(^wrNtaz4E3MMwKJXo##bl0^O"
    "yIvEmS}B|9rAfOzriJT1NN<wMYN%l?EYK5|&0lc8NAeQ0EbYMt!ca!lj-@<6xPKOFb3gQB?k<a$ues-(3GjYD#QVaU0}$^Et6vx5"
    "_6Fo|37Ec3s5VzBrMV3tCyGmk>av4lE5XUkz-@7yr$+1~3VKt-zuZTUeSaK#qUIxV?4>n{s>d9EQ-|@ch&fM&R<(fHOIwePPhvU)"
    "RW~t(FvDaqA&O{ZivrOZiGGTc^fC~%*j5Tj&k}6$ATq%wjzXl0fC==rQs!V4%=79Qgd6p@vUbpS8#ByiU%hIt?pM!K&sXnL?~ieR"
    "RR2_e30$o4sPRP^(;XhaXdYFXOu{o?BF!qobmq-rZXnv2W)?D*I_vquG^SO~b9sw=z<VrmF%#Q}5*NC;qL|S=l;an4^9#zhDvFR~"
    "ioqAU`4P3_YEVif*uZ1h#5eG$`}K4+@Va#J{BPj--^kL3T8C}?;O#uEH2+2JIDhAOecTDZ)pgZg-LIafp0D0l&hM}1Wou?Kruy4Y"
    "GoZ#3=G)YGOPCw7RZVnk;o<i&^bp}HW0dKjX$<mwtNHJs^$0V>6gTVulV{-~Ph~1Lwdz=H(>lh(yp7_DkUMJARCml~@;ocD$M-eS"
    "eKpTxzjKu$vk5eHl36y3wn0#!Who$uZ(T*tR91ke$cv>-8F!4(A^d>*`IFqACyiWxk7e-L_m?ZReigpMy|Bi8ku8f^cXLTgnzT(v"
    "D((&Cy@jN4$KmbGLsCP5x5uGp>CMn5Ifu^uS5vQ#R+59`8DEg0V4{+DmPAdv_z(PO&^i!7YX+N3XH*?x%%!odzMI;byygF64I-=X"
    ")Bg&7JqVh&{b~9)8RiZeILUtiG#$jgj#3FtN7R&7Un1W-kKGW+{sL@@YbIO1#Af8zAR$(wHG=rag%9-;0WD<f^E)hIQtiQnvj-E&"
    "Zlh8p<>|_7rkOj*t{hY|wR%7}tMrF^!k>h{<Sf&l|MLibFwR3sO$?W$r1~gW5@bWCAWxG@0ZF~MKv5FKLu9#>+;EgIr^$L^IX-b$"
    ")}?o?T49MC5zWGa+jV7!<^&}hG#4;LxLZSJnO0>ZM)AmKjkUZ}L%Y#q28^1aDS3fWXAI?U)Cf_e{R56+k<Hr9P^>*3!4WeCt%;QM"
    "O)!S^1Y?MrG4vaq>o1H!+ouY&KJARX=NJNJ3~hD!6CIjp423;;aFW7Romo>RSGBBWW>u+X1cCFHU1#fIle3R~sXKS0@wvEfupdB8"
    "2I}Qf;^37l(lR*fgx%b>h((l$%hF<q4fWHt%{@y3SDV&cJ4h$Zx`SHl9HTpXjR`-2;)9y%QY0=#uI^z8Qu`7^^NaCXsc{n&BN~*s"
    "uA0#ze?{Icc@Hhc#@1`glvLHJeGlW*bp=waxM$rVZJr$>=~TfIYsyNz)l(O8SuZJ8#=&NOYO{KOlx92RYF0re|Hhn=)E2sT&AlpT"
    "vyLN|uem$rgOx*=0!&9(*|qAUngTc)Sz`)*_f4ZH9qf9NiM=@bmo5<<T3K!4?9i1#Q(3Aj<+Kc&x&9ZdOzAb+WGo*%`LiX%gPQ_J"
    "bi?3pK133>ch|kTcHO#ci=Nj*abEXi9Ne?&hiYDrUv`ULqbYFz2+wolSXYLhET{5Dyh<v`4V6M!9c4dK+{HelW^|zD6liDIa4kP?"
    "qf&Yq!g__}J+q|e0)@9c7Z%)97zZ5S;_J5VVH=^+cA?fTOt%X~wqH8_y6y3O+P2zLAz&BC8yscZawBv&wrw7M+J;EaFr2?Y7l!RC"
    "a=k4H!8VpTdnF8B%)#}WQnMef-;}Di97REwUaD?5%XJk{IB9pi%Z4(i|GUCz=Ba)%MUF|JH476&F@c?yrObi^TNuJdEgjF$U~L$o"
    "bux_{H)olEbB3^&j~fYbnkErW)iGBaHa5EcaRrCrFNg!(KiX?NZk}80S`VwYRkN(M`h|9XJFGs&Y>=}r6xxQutagLwfEi`ZG*XCb"
    "%#%{5H?Y!e{Z6|-&{Np2E!5&@Lnx2PjPWC5_qp$AXXyOTOdxO_#)9X*2n18Bb_rPEvZqH#b3GEgr&R7K+4u<KvyHfR$@#NgD!AJ&"
    "UA((h3T%p6rJ@$Q^lf34Lc?}xdV^hBF04}IHM;~34O4ntSfyB>T|&x)rE_KX-xR9!yt2?k38cZsKd+S^N$g(DZncq7E>e+I+6D|m"
    "e@2Xq;tFSmU9u?1Ke!Yb81Mkh;RrChqjhIm&F)n%TJm(rBB{$QLJ2?}#Tm(tGBJlwkI*D+j3667y(GZE2j$`C=fdYy0O=A-EwsXB"
    "N-dbO7{kGqQN^O~Cs|%s%fo-6*mdzzvdTwq2Ah5kNy%5P*=cXd^)*G`)1s(FR^Ud35w=7|8?1mhY?y#ig)I(NZ>T}kA^;r*p^FXY"
    "3R*O!+kMSAEp(@*8JaZ>WnKJy%+;QywsEG4&gtv`5#guC?^18rE16Fvj^HREQlh3+eZi&@VpoqVI%D&@wlT}D7Rmm~CN4Gu7N=NZ"
    "9ZX5eQ>ycj5ZeYe-OK?}T-)Clc0FFfe%E%VH@bGbTd~gs=XpmPknSTc|CC;gWGw5tqbc@M4Ica386ROmy51c>r4o5tJ1su?0;5FZ"
    "yIJa`<t%cwF?R%e=c;!PqVUshX#-g$$MnOG62*xM5nTG!#cn{OB6Vj00%ux*Vh3D|DflYDAN6X~Y3M>gb*KotTdd?p7o~b7)Kl!I"
    "!w-tkkYWs=8LBNIQdY}rL)P<RB~~2^P&rk@;}myve#e+zVdsL?E57Q5z9X6Bkf5@A)gwOFQ1iR5uBFefB8Hl#>P@g;SpVECdzBl&"
    "k1IkdGNPbP)EY_=REuxLNM2-toPpH1Vf;Z$09<Rqt^r-6<=XZy#}Z0A3^^*>VsX%fX>4BDyv>5%N+VSbS+a<Ex4AK7Nhobvxs$Lo"
    "V#z8R{L4&rz^H<9Nk=U?uGf&EG1FDoin}r5OTe$59koN+a`^lzGm!@j+?zIPe4CuWJv4z#Z@~d@v3rc*bd&7}PE#jYxmPTXLA;)7"
    "%ZVg}NH+>HL9eCSa+(N5Q#hQrnWls#y#no~!CSK<iXFiE)Q;(Cl*J-tZUBgFijG<wz<p@MR%dJ#CY1F!xudqwAdcBA8K`=!X#Rho"
    "tg^0!ic6y|Ld26qLmmo+bXB-SDe7rN6~yLBSZZy?wT~#0kiq#&Grb6*{!yZ+E$Nn;HKyS~W$I!KAECKl8~o6eCXP_mp(N!r%wkYM"
    "or)%+wlSh6g#>URp7=P9Awsc%^4{*;HHUqBT%+KwOV+OVq8Iu;!qB%L%fCk`=nH*gsd3Q<yGIxIk1IKS5BC|E%}154{4`G6>&$XD"
    "5-IMZ?v3)2w-D2>V`xd@Bo0|hYB|$l3aZzF02vgz)iU?P+-M^W{m}FuX}x9+MB=j(Glw`LZMR|$crmJ$jMz%Kl2!=DGTQYCoG!%u"
    "3z7ApfKUcpVhM6@%CF!Hu9}717sQEgs5p-Z#6|qTXyYezU7L{o?6g&DkJegX#3`K2oE?hY?GX-YJwnC79yUJBQ=0AC{>#R3OW+9i"
    "TkeU#LfgO;%H3php1?#l?4#MOKz5PR>bHTEk+6`VQFhZBl@bOzE}=s)i@~*Qn>qUNzoQf6Jw8Fw6Q|Ow7cc?hVBs>Cz@ne1eu$;v"
    ";C<h*r{JUP=O?W)QI#T&9sZP}Vs&g`+{kkAHYPG7OnbI4kP;Gn`RD&!_ryMx42NWZXlCNy&-SXU(O+_G(#3D*zwc5spV2qWLV^lm"
    ";eaW&y*p1a8^78EPsgyWdxo6MsWmfgrzd}Wo_Mj)>t1ti@H&wL9qu+8g#z8~n|3*rcAvM~hcoVT9udFa{k2_=X5F6(kICKrj$J;$"
    "b+5L|N4vR8JWg#l=N-Wf?sgyOFJy7se9m%h)dKZ8cib0!`B69L^DE9`t<HR=xF&3xKD%e#JH0g#-vEI`c&7lvz@GErQF_F;E`jg-"
    "^F3@I;~hs+BsA?^vv<{_h?=){*`EXfwQE}x|FNIdYwZv8=cxhvlMo+%CS2ZQCnOdTfBVKaeHG1Kk^p7`cO(x9xBHOrEAFTd3D0!L"
    "d`MX1j{E47AOG_ygrp&^>q8bvWqgs8k`DdMi(lQ|Q3NGn^Wo_8J}mytdp&S>-z)u{I>1Lwj`q=;lYB!z%Rf17eyX-d@?Q#?DiE6X"
    ";N75mRDF_IPvC;pYi>y?)6w0hev`-P;D*ct$(%l&M5+$t@oCb=P%xD8&L~T|ogf;Iv1B`Bq*b(i9m^tNBMKrjM4ksh3JPO(Vbqob"
    "x7qe1OE>Q@_BeQHgP2G!ma>@TsOcU{SXL_|M253JwLr;&l$UL!uzf*)<H9q4HwXxPR@hVajIEHGIWMv~L$Paois+0oq$F!At&^Xq"
    "^g&rALfIiTDG6n}*Bnx{)W3CV?^EYh<@Ygk`}oRb%d?O9P{_G~qV+;IJny9_ns|ktwAbfii`k!T(AW8;{oL8wbQpNa^VI1IfP#PY"
    "cB4W$hyUQ~_N`q1hOgcsd!*xUFAAwsk1?Pvm%{Ka-!e9-|K?$gEqihrO*-wCJ%vMB<$Eq<6AkWRr8rwBvk`@QLKAp(lw|G9CT(@3"
    "ox2W!T=#a3r3{AOWb90!&QIDa+(6rXrz4_hE0BCcxQ`%Xm=Kge0(Ju5O={gJn>29ZV6!Z3b?zXQF3os*h1y74Mh_}ww1v&Si|GkD"
    ")=cp}XGm>HX5(a<b<1xmY~o<sQifRA`im14B&)5%lNaezGt1H0%DD^+c`VyDD#`wVQ+%8DJG9{|!#sIsC#)M_u3n+ZJ2oZE8$j7!"
    "(2o@G*g7>)Y?%I7DNf$mb$ab2^5x(G&;jTBDLoFf$jxc1E0Xkd|F;>Q?jcae{R$OsZa}d#S|1T!0CtbvT8;IiG_?aN@!vbBcQ)<d"
    "Lin{ET!=rig9`<Z?%+by;9KA>kJ$aB5-!g03FIe^U3-Xd_W9;$-X^UR?$5gK{^H|*4Qu>360Ln|_Q%~nHM`dARrQ9gn7xsAYkjA`"
    "rpWcnu>m)4-)Ea0&|n$ZJfzUJ1JY-eYco28pxLhL9eK2;*%NjxKhHU?$1wts>hXNTnzY+KEBtJ<<48y}^aM5GXd6(qw}u=TLXxu8"
    "M;)WC9ga~_Nu~lb<nRXVvrwO3_?>E^JjqC{Iee_gI70aI=1lnPV-2}ht2`}cv@9X3Av+tjiCg*fuhLd@<-pV7@%3uRL2a4WHr-n-"
    "eo3oUT4^~H@poi{C9aSm><QZfj882$jH{doU%?hz%o#`G(PEj@pzDFGWlBqfRYOX+?lr`@oWsE%`{r)%u3NW0OOt<t{Jn1d+ZqR|"
    "5C`_Efm9-Z0ILB3E@*ANd_imLvPFu3gl~iCd}q;;ta3M^p|Fnx;-r=<wvg3HnXD^#$;;Ke2Y9T;8d}Cvs~6r;P0Cb&nQ9`G;aoS-"
    "pkX!HoYy4jX%bMr4&9_tA*^arpukHt3FuH0)g+_jNp9j~{%G7S?u?ywK7F*oa-+Bd16lXwuUSnX==X%I(mixv+WdWyy&Lg1k<h=*"
    "+r(iboM}?XXseshZhyN;m~S#oYKgX(CLx|p)1;o(#57UBYnr5q6PhMvuF5#WO=3(N0t#n?uGi@zf+}dIkUbhwxqKGBC&BK`(esYG"
    "Aj9fP!GHwkb#iiZuYAo*+^Z3=_hX;bepPd<4Y<y6^FQMy+o1=>@4c-b_Sv3bG(A|H-JWWq01~(@&7gkrv&ugh%qrqrxQ#bGTAM#q"
    "xM{$Wv8OY2v0d4`ldZ#Y{0Z7TT5eOw_;#L?l#e3?Jk&O@ogm3(CncShRKuSq=uX>AA4m#cFrKDueg3+%pYPxcdi-^+$MUamvOT}q"
    "$OmjT(MvO)%{gB3?6H`5xc6LwMVki}^1RtLfp`2YNOrZ8Znf5r!qJO7w>Gk0&SJcU+nFBP?&Ka}3+i~C0V!)cYI{_jV$l`vD#Ddk"
    "+g>kjDN%P^Oz+rrO;UVc>w+2g=jVMR^J|I8W`TEIvU<(;l0IQ+F5=Vv%qaG+N(PZpTz+}$;$>aSt}}wy>A-WwubcmkhuwEfNB}z<"
    "#C}<0UujhE7<F~%NQH*(W3~RTDF=+T-A5l`BDUt$6{yEpbs9^oItj&_^XeLTZSA@;Mq#^7!G&F?qzAiB1rXVFkvzgV5lNni1|y(N"
    "RJY}Qw%a_xJ2p+wm!S#zJUGGFdi`|;6U<97FNk+e$Mfd7UMZDUowE1XbqaK>x~L*ZR$ZB*TLy+iT8Ss+nk*OSUE=jh>Toh6mRN;Q"
    "7id%4!;uedOF5HH%e<qA@dF@P4M<l1#HD$f#&K-YCFGe|bq`8e%a*n-x*R`J)=DzwxNEw)x>mc!8~Y3!s;K`OXT-s-LYSl)zi*^Y"
    "&OaUN{S|lkE1LZk_5O<8^VY(yFp0vrqQYNMpY&C<C43eAzKXExtEli)EM4q+5q0H#wo!|2neDF#`YY@$HB`}<H<n6YMOmGH_zk`a"
    "{P-b1Fzl-c`*AJmN3;TeMaiHKtZRq7FfGzU9)OnUJIv7BsnpVq49a6)pF4N%=em&&bW34%9e)P0TMQ6?0)aTmK%A^<nFxqA3@^_R"
    "3>y$WiMnPWxZCvtaIxzh5&^Usb0FuNg8^UpVPCn;S8nuk4yzo5zFOtNPT$J5d&{LQ-g0e|x7_V5hg?tDX|^}%c$8IHuAcL`jN9S^"
    "SKs^EeC2Xq|4MxQFY57@b=(`5LroI^?%$$Zo?rHONa}qijkIU`2ZHDL*AEdkm0h>~Pkst}{CkW0=X!}%@Y}f+xAwm%D?h2KjzK@s"
    "ZW$@=D><=)BT7zrR%L7o^eaWMaHO%1MG~!mb0iZO%PWnz-^-)w^o#q=9&w+g21{6ukFwlqnY!zHi1}HfEN#bY^oZG*ucyfM#K)|n"
    "JM+Z-dN<F66`ep<?#>sfi`+cBmK0hi(h54?pH`69ESuk~Sd051cR&Kez*d-C)wjUmu-oZ}K5@U93eC1+lf{k(ZBrR*%^o$04Hey%"
    "-VrBpAZY7E9Xf$%($~!6$Kq!4aYO!Ql1{e!n*|IY6)0s$)+x5suc8yBxX&xy-J<EhSI99M`Ev@lLlB=yyT3T^OAkCJUu#sW&^MOn"
    "i~A>VE<7Ukv#L%YaevX}3tE@Ky8_GTw~|^`pj}`IWI`NY%96{|Mn>crZM3FVd!Z_<Nz15tF89dj+r$Kd`-hb%{j~DOwJKMtFc9~{"
    "S=vEm`3@@cL9yPVz*$A!j1+}?*Av<}bq+rDa7fhoW|iVs14uA(XnV~XB>N;H*(64?NmW-mHj<Iib@V0=Hbu0-TBA+CHnk;0p7rfN"
    "u}ZJ5HZq!JR7OR;USvdE|F&6}6LDd7shM+Pjyyv<SLIMRT!xnMWs(9f#{EV2BuQ6Rv^%X?Oq(_XHf!$mpYm(;J%4T2zee=0Z4><3"
    "s()?Kzc%UFHG8-RH5T`3EN#+ubseKWqNSGCwB(smW+nC9Mz-)yNvklQ-L>ebp`%9m4H0ekA*Z3?jnSnNMiy7v_<MoG-`r2VY_Xd+"
    "vl@&Js|_`VBXUMG3&(Xf2o3eoVd3*41UBah<1Y$-qvd%L`^5==Bcr^lM$;RFuTfE_U-q}Q)NrHl>wX0xY+G5ek#{?)Y&7o<kFnPw"
    "HEEN#(asB9d;1tZX`06(jIS%VWnt=5qpgQf$J5ppGHT@524`v%vHHMMP-yi*Sq4lW)MPfAKByT_>pmD)lkS6R6w!UqYgefIpb1^M"
    ">Vu(pjj9iZgJoFHEYt!x6EBN-?E{qU&7`J^kXqO4G(3rOI1vKOsJh9E0JhI?)C#t@WkMh5i+oYg3-&uuE}ah>`~w;|kN6tYCcF*s"
    "fCjsP-|_-^#yt&urXEp0<N;ky@@N1zhF1*O?g7RnZM!<|d`#q2;N}M2Wz*IA0k=T|?8zLSb^rqGAyx0PHq*M;(yhgj0KZJPZ7miy"
    "IKT5>48X%)iqxY3*^aMh)Xgd~wzH>5?GP1#EjA?!Y}MK-M0gm2dc6+PaE5K|wd6c=!whRbS!mF@p}<nlyTay%WUaxnvP$a)v(rdK"
    "HrO{<JD?vE_6_BFeae&e4Q9`3tk-ixScAYHh35wCW0Rm|-yr!r(ZhmH?+wax34uzU8`K7=i-q?FxhmMIsKs{!2MvHx)_VhQUb$ZQ"
    "Z=etuu=RRxpg@?=P~Hs`4zpb3-GD(crFD5XpuqvdMtnDfzz6fV$iJZkQW>W5Z;+zW7&)+gHvqD|DJHl<A{nK?^4$Q~*yFvSJjL>s"
    "%9YAD@J`w|mm@l=r@4jcd^?MAOaO}6h?d!?j65j)?Q)fy!&sIG0>R!_!EVXV$Oi+KX94s|0cwhgRe9pB4)G8(O$kn6H|7EC#ym_>"
    "f@MsJKH0ixLF>(I)?iFL>H$e+lpdzhwvGKrjjqA*BJM*)w{c!8`K<gPbF(_arfe_6?{!_WO;eMQt}E82J5v|bH=8=h%+TVmD^Uc="
    "stYLtj8zBQ+M4`z)A?q*F3dOEbs)_&`0L6D;XQQ`BCno0xVg?>M>37KE{ZI`TSwb-eRbskrM|ith*G{f*aKGSuag+w=dY9GV4J@V"
    "_ShWeuaorkIe(ob#$*0EI7Y-@2S}DzSE%dCQx@~#I^&g+py<Ujx|!?xU$f+@K@WP-Jy>@KV3LOMqCt`OaVl+us%1kV8Qy1Aef2%#"
    "Y=k&5`|_=s+;=^77;57z^z6Rcle|VwT4x!6Xqz!Ln<kG?g_ga$HF^b1j7+iRUK+7H-hCo3=0=%;>|OG(n0&s5Wrr_j94oiEyRw?M"
    "*+%OCi?~^jq?^UA1iW#Yq<us@iLsbM`r>aIad?GZ^E-ua`HbzP_xK`dD7?^DS*Fs<`6`=se0%<je6ctcDi2<t*WW|Db<i7$BTO`z"
    "Ue8f0VnI6?c*Ev4k03Toi)p0*3G?)LbczBtKo{9VDl_}GhpZlL@^}Dv-8#MD3`kSdO9NRw&<c})>|iBJ2C_Nb5gnj2+X8P9$>J``"
    "sO#B?5Xt0jo_l)scRnmUZTXseKAp$k>LymrIG*!dTQz%U(UN|(nMy@-9-wqo70ju2iR-|eFt2;S(nY<|9`&@l+erJ&%yokzdZua6"
    "?Rq`EF#-<LpiL{)J8011dqRQ#6&YV2O6iAg5b{S%a%LXgpw<^Cbg(ZNwUHtevB9A;_c}eR_KlI<BKO4C{!eLtey?r7A5-pk+ZMVW"
    "2ch3@OV)&S13i9#{S*T1fi;IQ|2RAJ-uwe1HScrZPW?p&;-o1h+@9`e;=MUYP^Tj(FhqVr79uPsU9HCZiFk;dK*I$>7Ovzok$}hB"
    "s$$e9<Rab(PR=kiAsg{UamJ_z6Y>$ueafBPEOx+1eDRk7!t4n-iLa?MVN(utcYWC*5Va=cB@&PAEKgw?`h?8H7v0GeVPbAl;!)pK"
    "tlxy}#N#oRRARH(AwThKm5A!4pOB%*o@_KczwbRcimdHXyybQA-Yi92Ow6R&yFVX!$_0L&B6hvOb+1kO1-`F5Zy}I`KWEMianw7u"
    "<>Yw;?OgUbPg;)z4CUo>?{NR5pBcz#ubCwJ<97pk2hOl&ba&jeo?Dl7J$p*dR9iYc@c_YYm4naoiJ(XNPX921pKCqWLwY{Vc6`zW"
    "_paJ%^U79j_qVv^i%H?-my=EE0mU%`{W{Z};+Y0RHP<v5C(A4gZk>-9_veK)7Ub=dFiN!X2&ikGM!qM-^EN_E;4v-DbFGEkybxUN"
    "c+riTwVhWr>d=5rjRK#{j@sdM@cGkMJ>+8kd8gj+a-E-LO*3aFs@Ihp08p<ps(@+~G}5waWHw<rW?#y-eCxY^bULk$z3*gGzKOoY"
    "*Qm|EuY{~QUVf{$y%?a;*@3h<l(tYLZG$M9;<`Le=ngk`-jfN-j*pVon2)1=Wc80NocIjl#B^5YrdM62H^l8#Z4riWI=2omj1ET)"
    "^>0gxK--Oi`q_xAHL!lkRwA4mg(WaeXYdIU<!sheaWf5-dsn`hrd8>on`uT=WFQwAIzn7zs_1O?EQ$CQn+Q@~9<kXQqhvECaOsa%"
    "dRn{I5qyxe%a+kGP2Eon1M?jK8gsq39|YxRJZ#vKMu3oed|DCLD_R}vdAK4)p&`RlCESEIdVDOQEr#QOiE^7^U{D-4tY-_1UI$RZ"
    "9ESAUP|yi!mV_s9g_QN#!3hqVL}1&9Yrf871pE(gjv~X46LF6Wipkl#=U>5TDgs~tTC#fOHC_qvvlDDl3octK>9mSFZC&;Q-1WDn"
    "Yq^~0uH_Jgl#mGjGojMehWjO=m8-Zd#JO}%<>ISQd!zb9>1JUyiI35_YbNP!Z7-cOtDA^1J~U4^Defhsq-nBRh|QiRu|CeMteadc"
    "M8eZVSlL2-Hkb<k{+th+{0*Db`kRFPsuA$gO24w?Iqc|g$c~%4)|jBzQ`9Q$>C%8b4*`2$mOu8bDhx{aUj|!hT5rMU$ltAt8-hzf"
    "CK~%5!YKTHoU;6DYeI}DUC<VU=m<t(Q@O@EFRL>CeY=V_-F{g0H?B%B@wMhYzp7U8d$VZu%6ws*8y73;YXs!m6<`|8;$_8}3}ou9"
    "rP^p29u|JRw6IV3<UDgCYPZ%=)~P2<Q(I%FZnV@B6o5lnBfL#@-Je$<c6$G_9;F>V-YiD@Nb>(Rzlq>fC8wKx`XH)*1mbL3mr`R0"
    "M_v3y6#O42b`||TGU;Po3tNL((2Z(sg*%K=L)ymr@?l{%MbVH(gkL45lY!c-`zY)sV5j%|qf!ogeM?+#ObP{^%1WlOccXSVsD6IM"
    "s|CYDRlL5=R2>*HET4b=w<Q<Ttdvw5&QFjL-e5^R1P{N+vr!mdgfdV>du?GIr|LP6HK@~!Rt-5}w&FAFZ!x2_)S|EWh-(TH510>x"
    "W(J0Qkt7?$5)UZBX(%OLI^E%phBx@>|Bx>;p&W9XPeg9c+hXeYBUh}mQEgt*;;+gM`)gu(arNr>WBZfJcV&JK(c&<J7IUg*g#axU"
    "UA|y3JmCO{$XN`ome|tPMGF>v6y;Dr$^%iO1-UqKJ7%;$SZDsJH@s{%Sk8hv4N!rB&=Af?MyEwEdb#7<<I}HgD9&~U#CFX^8K~&E"
    "@j~NO)|+M{gS@z#^x80aq639Yc$W5XiqZxqk2wtoOepIUUM<S7?fZ07>fBY@cC=N)Gj;AU6-gEv*5U!hA#7A=9#`@)cP_F)>Ek6W"
    "8uzesh3$%3=s-I<o*8mTWJveF!Gh-&VhG&1mn_p3bgoMs7i98SbLak`Z0<1w{kWK*G|)*b#hsQ-OD<WwM*(?xosGgN+Tw;pr`dyS"
    "EyU5#?zqNdck9Ct3e;?!EgmInSiHalvNK}iv+Nx0kpsLg?DhDB#-ke)(J5>43T_9r^U{yhC%wuYp9t3I<~(Pw$F=Le%x6Uk=@6ho"
    "@17aUl^5}ElhLuLj(_WVttKF8pX^wowW~&-;AxVEm-%+Vgfz)0^iv_tP9uKL?IC%zL{pN}IHBbJYzXU<+%>-FviX;{qR@GOq$sV+"
    "L>$D>cW#E7{U4A&U!=$=y>pZxx!-WMQW|Q7VSlCSm~zb{>zlL_o*(pzVRbZTI^$4W5#8x^#(qnt`z{*{0F*<o*^9i{a}zk;;kGU>"
    "^mKZ28x;W6nQr?y;5N@qh!Hn?6CxG5{uDiqo0m|b(e-nNB0rSD`^SCSOWJ?iOa9y9eF3j70_UAHd-E5(gl`+RZ$c72=D7(8wBbW<"
    "G5H;~Z^GL~JvVu7ds|a&M(%<kKX%o(Yuuq}3+UM^VJpbN8e>AlXF^%Sjx#W}FxZkWMX;N6goM)Vm1VdY8>gn@-F2@%xqe6k`{`;g"
    "wqlzza69%C*v8t5&>fY+<buU};-My35&mz?(q3<+$3st1+_pzU47r35GmDva5*;+_9uQu)Mqmq55w(O&p3NRQ-cDSrrM`=WPon&z"
    "mSYIDbgH3lmCmif$We8+D5;%6f3yG<dSqpSXhZU7HZ^0EnMswTY2Y7xE|sX);h#&C)OlgO<tiVs9rotTOZ)Zma(_kMcEJLFMeLtb"
    "5uc!<$B*lM{=s>+Wu5?(_8Kepo;DE;dx-WK6M6b2=vv#cThQQ(83nq)G&YKz`L%`+08Mj@Vl6VQsP1er;a}shv3de{M8*ubjM*fd"
    "A811RYncl+COi++tSPG4z*X8gGUhRUrF~h_YJF_A*kdR4@D<+!#l#P+_dT%WpZ>ti4j*_1u|EC480TWt54?{FfqGzZkMDuJQCRm7"
    "4|OsR6a{162L|xiH>-!4anA#T8Nhw{z+cnxPPZeYD{yrT_PX^0Lk3{aX4e88;y9htR^w-$m(h7c4`N=XSMKF_{T?n^usvgAUq@%$"
    "-nhFBawfKGGds94J5+GM$>=l<rYY&)6edT(G`jch*6X!IeE9Kv^zzm-Jt~mP`>~oC)j$4+ync@LNf9Zv&JXgOvrI(R*~$7?-EZLY"
    "4$5WsOKK8T3+xk$!s}AZbcR`57*jl_j(sqFY!2i6bD43)m6&;UFk_DC4Q?zZYeP!vLtyg5)ED?@!!kbF<tJ)Uj##`@ABq@!V8!CJ"
    "3jJ}?4d_AR1G`6vO>AYwtyky+Y{O(0;0&=*5=dEZi|A6XQTQC@+Q<C4fl3=ZBL1L9oUux??a~2TO(}5I=pnkaU;p-$e#%GT@B~$g"
    "yO4%Ll``mA=MtYn!=+jxbzJHofsjiXogt7)!&WJ+4^$dNkq-g%WGc~y=+OV8k_7iZh(JdjJZ&#ze&g9U;0UtCTQT#x`&I(x4n3!V"
    "<M0fU(7dEs&M$HX8OlYTL_KrnPCFm*Jud_FXyVS<KFvJnkN4>Jl{<Xpwtt0kV8JbQRyhPN${S6&<G*%3Qzb!@Wz40^D+uK;vu2rK"
    "EC18Na(HWnix*Pcq&an@E_2*Mn`IeG*<lIA^dQ}TJ`zipIfP1=If6u&IkBT%-r#HB_g?q=pYMOazki(Dv(1FujeF*w6MMFq!<9DJ"
    "Wfec5c4`-}sG#PP4+aw*V>_=&!6_qb3ru&4=)3parVls)4@CI3HQ!5kY1cVBI$K#1FLSu^<m}s*e_uW6Y>;%q*%t0b9nz9^Dzp&I"
    "N}){HXKbHkY(T`hixY?h@RB;<uK=e>9o-aOl)#y-v#o6#J-SF@2b8SdcS`e)4siB*Olxh4*70oM^(I#Awu8H@M8GLK?h$q#HY$-1"
    "jg}nQOXt_CK*_?bOe!F<;9}0EB605J`?Nf`5F~=%>ya*5drzfj{mx~1hKSXSsyFS_&~s)UcG@Fe4bB@d>$LgZ#vQ(h+MvHdsXr0V"
    "Ke@s2%dSmW4Q9FHtNMRn8ni*g%dCx7@EEertceO!(5F({4tW4fM{RL~LS;BC)j+(#(?DkqC{;(4Dd^z_+9y-0!^Kl}1D$79H82|?"
    "d6$xLB23&M=x<Q&dqrL!O8lMFIj^~a$&{_5*-SiO!glmV`Q<@1F<E}ON+EQs@^tXbEG$#HT_ME61RqX;zZLDkVTlXb(PSw^S`ua*"
    "xf~+YeMxlB+mZa`oVM&bZDJ3mM;E1ad}+rx>@DLcv#BVqG;=pHIGe>TC$<{lQB@-S8n$>^n&(9A!Efi=H|c{|d0MpN8mCoG>2>qr"
    "gYF4Af3K{f&(H0p%p+yKSZQy`n;y&ilyXlXNU4XK6?&{b5ig>d*y!7APZ$~mwU4W~kM()nsE|qW`$02ZNJKO!SMi-&Gb(v%6k})g"
    "QCPt%R<HPiXF2EdDXa$}Nt;x)U9+T5uKoo-B$EB^&drZ9e{Pc8=yhV{eK7N#*rTlodditmLX;ZMa-bbMC}BHv<O;b&9G($NW*fAo"
    "&6=0@uD%G)<6gTKk}n76ohor{-aMTKbRt>&Kc+fi81@#!PgNi?rh(snE<jN2yX)4jUAI1GgT<Gun9u2+m`_$z=;^yIz~eM$(b+&}"
    "y1%<X%KPEB@SIFMxplVt#@VSX06H3B&?XHuD@t?<*1TVmt`a4NZWgr?bZgaqg;9)X<xDa4dK<(j!#y+6?RHUL%`vWySzjv9Mdg%X"
    "`8mxbJfQX-v?$bmO`SeU#;sgkpu=Ev@Op`BpE8pYeamzH-a6aiD30|Q{hX}lNU5mTo>k;-J#^;GnF%8k;fM3b>!ap#bu1R?Q|MVu"
    "Gqw)-*=Ip(>*D)4nDrw}lJ`J4d(Y9N28=!t%xbS{g}hp9<iS!G&W1>sA~=wY4{8*aN)NXCb(rRMEwrTo`&C?0+cVTfJdn$|id~bR"
    "cmK5LOH0;2sAuOB3l^Q5^eO)5v+#8g3t!JmkPOV&X|D_GJc^&sn!1}eG8U(6i_hEYZ6Kjxi{FdjZP5MCYOw3#rJu4I1iFo43=N{A"
    "=NzV!kjn<qH;l#y4bFL;Sf+|=-|~Crwhi216{C#GNJy+KWR!+MhK@0AFsj7XK5o#?4aT{_R)2#AUxO|G77e_^ELQWtB1KSz6ci$k"
    "22KDk;%DTK&jStqj9CBftCIf8RT)?(e+(GE<OOViJWzuC&NYdu(}+1=`8$s|QO^Qq8;cOlW^*NN($BIq5UTtujcyQq9bU8Q$?OI="
    "9gfe6rCsz!mk0RRAS~(pU+{a-)<FvqX`Ca#tn}klI0uuyeppZXg*fRu)f_>I-gd4jty)9#9=!jDilc5))P@hO(kG8A1D(b?6^U2%"
    "K`hzugf+{bMDB2WMj^Y-1)+947pMwl$B6ywRcuuiO<b`>RVWkJu&PkXaW4;Uo1*Q?;@-#0ptfVPZ@fIGGKUcFm`#qH{nB(CWbo?="
    "A4~Z%E_E5Rl(MQW*hX;Z%)`D}=QTdsv^bpg(&~_ppZM8{kDK@@efK~8^4gX6-n#rzeK~ZY9PnKUb9aDG^HFz~jCdX%9PvEddD;8!"
    "HQslx@xFVtw`;4tU3=I*KA^!#_ga^?oo=aC1-86H1o<c{R0i(0;t}!TR-Q3@ccF=6!FNyB;S|)hdMy-E&lPjz%N#zWFY9O)9(P<x"
    "XUr>9>K4T+Do8EYoI*bS5yL3J;O+h~q4`9;l-Sq(QG@YC%q9qo6IBfkf$<eh6nlg{4`q1-75uHvn~(E%?89&M-EOm2+B_9FUd~_c"
    "(qxh3(NC@$=+%?|6`cG-*@b;*)j+`T&fqs#UOQnKZD3+%3VsoInbV=7-HE$84_|W_n%>WTVa_L&u>ja@aXUrd<0h?ULrXVwu|zk$"
    "2}w^*k)${Hgu>0s83@&;(?3^|X0?5oAJO26Ip9z^5DHuP!ZvlGj;$8$d|{)yknmkl*%4f2=jgQAuvX2i3mf>t*oPNB_ysk)<H|JH"
    ">9M>k8<vXkDpVvXqX;`LDal3GBt#IT(~)W+4#$cl2}%R)qC`@kC)a0%Llu1*6)t8CjZk4mRo1ak;ryj!NIY}ZYA`i?#l@2<HRL~a"
    "&7803a6dQayqqve768y!3ggZM2s(@9tqmTyF4l%*rrzx2)L^WPgW5>ThyB>8OX@7gnB8E5uR-qLqJirXQ#7=wT^?y>v%r}W1~{A}"
    "B{>}bTB06d;cW?Bz>?OFXjo`u(TdE(WmT_fGx6t^Ewc2GGu@Y#Xtx<`ldS`?#nyvh76G7{vluAvTsJRnzpEntTS)IwDdzC55;Zh}"
    "ny@y$5~g%pF2qXPokY19v{Q;g^-RVf-0PyVcd*aPScDPF!tZ_Af4A@9j`m5=))#-*^ub_7cp;*L3+b_?YRxNLKJ{&*dRU5-hE8F9"
    "hqzj0m<W>~Q>)TQgtFu4D%1%i7P>z_zu!9X9Bj&8^a<8YObHHPO7LT5ig2RJzKhvSaNo++{o5d7%ysd^?a-CL6=NeG-z9B0+_v~L"
    "mc33+#dW>Ha)iqnd0kks7ctkUL`|$KsVyGk+(0Kw81}frS#UR57&6LN?)61$okk@Cv7Of&JPp{b?)Qe<PZ;yRqSMoWXF@k9BKl<-"
    "FetT|G!0`O#Vf?bT{mbW$BS-I!gH+}gqeTniRx$IY-0rKHVFrAlWIdC%}1iZ6JldaZ+Ax$dbBOhg{yy2x1%VCm_K&?eKhc%^%wUa"
    "H`4FjhdT+Z+&39Jti-f|tR1F9UEL`^%;*x1OCbnOR<$bwc<}sXc$n9>*mB#STbYr)E>P|lFv_0!wCGks5Q69Rah=M!lKVX<jNePU"
    "Gn$oB!sV>8=u_EG!{Qbg44P;NT`twLLFEd|cRA?uWe$2ATko%2>nr=8U*>y%iLZZ!I`EXrCb5PunU~s=-NC>b*T>G~IL6K$w1v=z"
    "6!6jw@g7x<L9BCdZ9=<BJ}UW|oJ8X~*>CyEFL=C8elOJDq8#+4&MNd65u77HKlq~UeasD5kWQ@BNoZjGDgx^i7QCiZU2X|pyDj^I"
    "7P{KT!D>u~ykFKu@vvafIG1z&RuHtVR2y%kkTpFCAT)@r-fj`R|EwHWC5U_>z-ske7A7>Vd(w25TaG(VYAZWg;y?Ss;Dp@`+q*i`"
    "Ds=@5Lfg+laIYr^+PH^+e2v$njMwBEUXy(nFOu{UPiGHhMlZkqIojwKgX|x{S7uRa;9+zT0Wvv6Ap$s?jRf6s%Ku3AjPfC*$uz9~"
    "gr(2Z9fWc9giR(88WNDaVS%4XMpCFfOWe%;fiiW0Gx=F7c*O+noMIRD;AAC>871MZ1%1qopzqyE_>s31Y_zy9pOA(rv<gNQs;AV!"
    "b#eg)p@Z#o$2Ot%&P9>y6>Z6Y!J205WzqcNc~??qpm0)zZ(VbD%CkV1;sWi8n<aLu*`?}7j?enK?~<2|tG-j?;`YBq<?U;qlse1W"
    "wQGAq^X5q@V4nQ^U0(FhsjR2UgifLe2cVNYib-jRkF6q!M{qiU3ZT`~*l@9Z?!t{M5^F%+efi1;YXQH`LS`8YnSxpLF6yjH2<BhA"
    "a&;CSbj+GnPr;iaH}DyR7pP3TYQLP5RS8{KBG%z-N*-5qK_`haBGN`rfI{)VRfB-Pfl8TD#0|8l$lA70Iqg;M#A8enFl2K@D%U}f"
    "<=tMz|LC-|*z2V#;^km>{8P?Z&wyv;IlSc{GHA*M1N89Vk~I)4d`-fG-IpP7OsknrTl$hUdsh8aBKXvm_uksITB?)rH7l2|PC~%n"
    "$axTd+3mWQfEb}pQUVu($;bfvLQD=0q-6%$-}FSuRU|xuN{{Ur<V|rb#EY{%$Wq9nT$WCc9~QR5<Vqda0X(a?K{KRHR+=Yr)au=+"
    "XbdUU;xOn?dMh9)Opn>Ffy#1QP9BZ**gg<@FP<EEzt`c>?h(;F`_{Z0Rtr75PWgON{rS^GAtq)?FXyzNgzpDd-4@t^+pOr`*4Aa{"
    "(h#MD;;`6|D1Q6bDZ?wy-{;cqctep+1<=fnb2y4o=hRTUI|Q8tvqcFDtUI-v<hMG8+S%yEA!3VXX}%`GVJqK*ORn7Ox0f&oZRA;{"
    "!(-V|c9!Ke3l9ZI8Z2nB0_2vfqXvf+kR|Xm+Ir-ZXDMpEl{VX<AVl}`riLff!IHxoB$A?B(e1NzwA)q@-N0c41!^@RC*?~78V%}x"
    "G&rDaQ!2Uh$ws)^M*D<2++lq`1OdIpn9}mPiHdRCk~E9ClY|x8)XQTr=Z5RGacs#tY*HkS*#O(4#$rKZhZ6Jphiy4sb;aJ2rxPQ1"
    "k`2sIKMwK1?E)r6(<Iy`Yo=BGSkj^R%6q$(gEQ>*Rb8td6*ZiNBlu<4eKP?wH_G_(KO~V+pStnI$~9HitJoFhPaD=^SyJWCz?FfX"
    "zho$c1cv)9A#fvStzls8vxX#*;C71$G<)L}GoFyhfHw_ii6<9I(38B*d8f>dgZ!m^2$E=nb3)8vymi2p)z0VX?RNA|Q6Ir5dyN&+"
    ";GBfV?U@Pk+d7b4u}u*GMbh|>$gbTi%OUyJ+$BYDc<2}$%Li7?I=zD5;1%3oF_WoPb0zUP2<go4WcxL%x>jEe1ZM0q`HEe?4Hhl4"
    "S-$|fVKN0(^a?9rJ;0d>dHF83U2@D5l%m2sL7h*3rGjxB9`l3}q5;7{k45EHi|9*yOlb@U`(d9(Z2*<u8I&B>Nvc@0Har21jD{z4"
    "$S$2?14FNs)JIaH85`~B*%3RLPu3l8@K}6oAS?4GckT8VcS7D&8^vDRQL`udF6L=!rzH~JltgwqqTqd3Td9bU=3Zp+IoI04E>~<Q"
    ")@zS3_PX8g2OhQFaHNToHdNw@9qtWLI=@^!*hag40Oe81VIG_z)OonfugKb2s(l;)KFn%(={GVNKoH9DLL+g*1A<llXG-oconf}5"
    "!M`*C&yK6Ko#&|5-bhkx8|WhTt`f&{kZ+qEQeAFGO&8iKyXyE-yW@1)oa*>?yW<s|yfz2}+l9_gE$6M%>UhVf)$wLPDDL=f8F)to"
    "(hsj&2gomxWzL~9&|v87JkwggZ*thsk?4fqsp|J?{enw=&T*L!C8?uLOkR~MW<()p0|U=ykHKDtr|P4G`*|fwOs?4>;gLd>M6N@o"
    ")hw2(1F01`DmT$>%23|Jujj=|^E#EOJn2++&iomb&;F@e9TiR*RuE94Q@Q38OW&%XWP^HbO34MPr#;-$aj~PZ_(q%c&qu$1##EX*"
    "opQU@SX!GHgVit<ywxhXc9#1R591S;ngzcS7rdzE7`fm@HAPkDTL@dS`NO||ufN5Au(0l`39v50*<!`M-Q#sic4_j)kj0f$(P+{x"
    "*D+e^t$;nYN5yRKRYqrL0>JcDDEobp32GZsq%g@3Q&`6D4;o)kui~HTC;}x31y{3iIQTG;i~|{%Yt>m(IfZ|nUbIuEhgTS<V3J?2"
    "{k}WIx<Ms>dxvk$M<1i|n3}>)&zy!8_BHdZIy^GVW9*;?pX?`>aOkp1ADdjrd8u}l3ogH_u3)TlK5?Fh;fo+hbXW6lZLm~1;8CuL"
    "yN}-rmUf_H&a2qbpU7WeA$qZT?;B8Yqcoadp#U=kqW_|2p5)mpNUnqXUb#v9M}5??1Rnh%r%-}W<w-R&t6s5{^S!($uTAcM;=XrM"
    "w$OKp5PKSV!pUq#lX9JrB2bVqDRMdhTr8V?fY90K6$J$Fr;H`FB)QRY_#vC~rCsdyr~U2sSNL<g1^g8ue-@v-im<;T;;jhHI}^7s"
    "&C>>W*xob-hT<LF@&PLH9vYf|kyNba&!1ms-_qlMMyJ1`$zMU}y0@vI`96ky!V#^^9khijw4T`AK$J>PX&Hy8X%}!23QF;uUc(}k"
    "5Q?^aIh*@AE_4}EqLT4@Zj<AKqXW93MYz9#auNJ#DV`tfq_G!~tjYi~jn5`PZwHJrqcY;p;`1d|X&q(v<ttJ);Qx4nM0ug5kg<6&"
    "b_ui4HsI!dcLmnKG2yv73|dwDg#-QgGi!;?wK+cRRL^nQCT1miDN(!y5o(K1>#+p#m$XdHLr~^IlS;O*U8{%8CMry}cYe?c^}Ok<"
    "n+At0GtH3w7@-5xD-xDQgrM-4uvLS0%Xlf&UfUwu<&TGk*4o>u(8v6kM`4po78>#)=Efp#<UofzYCq<JWy@gm%(7+6)ZWPRTU(_P"
    ";<mQ7UhP47e>TPZn(SYwN$U++isI}%bLLDr*Ya=juXxV;t?_Sgf_3#BhZ1#tnQ1XS`3u$_g-8yQHNER2^LO*^Uy`?`Rt412e*50G"
    "_HIqm4|Kmb_riDU6v+cR5>?6l2=z#|aa0J-R>HnM>i(Fq(m8BIDI;RkPr4GTPO}MrD%iw2lL`H}*AUg?2^aC6pkyD5BNfQ;l-<-m"
    "ZKm5oRtn$MF4Fsxr?`6a?$oF0tOh#DA)TUwA#ndqc#Qf?7UANpS|*W=DmH5etDJ*oUccG6lHDU3j>e!P31LLa4t>4_Shbq<GQ)Pf"
    "a&4C{mG{WzqiS~q4V@gh#UnIyA~U6YGA)JtQzFJj-T<*qh2#N+Eab_6jELihJZ{aQ6@UZT6?|u2SeYJR)(rSVTWh7f*(jZU&&fX="
    "*d~szB=qOK<6{JEqf8|lkTi}k@u6cLHnV}E!El;ly04f6p|d#VW}fqdz{E9KbD%TFmfq(6Q1@fk1=m&j@Z(;N2B!=WhgO{zvhnb9"
    "%h#^FHjyVq?T*aB9sjDY{s4FE+8JW!(=xt;i(>9uG;z*Cv$Y$8kIXDJTc?MJM(emUC%x4o11%n+pi7MefyXajiLp+NTQ!BoSz4I8"
    "`4io5A|5jqP*$Z=V49t70RA>!KHRhsA;6ptEUk!BjN{tZs{^<?0VW%?881MfQN;O&aG~%x@FH5?QjTxJZemhRHkvSZjE&<%QbKQc"
    "3=(U_x+q;`KDry}QW@ARF(ORhv^GukvgTRni$<#*WP4h%Z(j|BWRz1VrZ?{^w65U5DDQ<$JGfA?={@dH?`ZJ9qm*4xP5xftIEs7;"
    "31J)sBO*VVuC0epSq}Tcmtd}Fb`3^<9OpEt)}up7dT<ywtp}~3&cK0QR9Zn?b1kDb*XcDUDB*pkakAev7`T!v@|;}2e)!FBC8nzc"
    "M`KS?OpAiV5Kaf~nMK;IVV9xZIqlY4QXXjEF@A`~vE+mp<-@_s_kpz_WKN9dhBACBk7oF3i6KD`@DU=k8))CEx#sj;$)s0&(eoHO"
    "MC~_L&B^WyABR(be{FUAS0u!n@#_&cZ`VRtrKS;#K5d)Ct83S-TO-L@h1ww7AP$y%^kn&@2!R1CTahd}z+*DV0ctn0qZowu3WTq8"
    "4_CEGrdNdT1UR6oaac>iXB1%-bT0rMissnqOg<pE2M+L&Rlh#04bM64Z(+L%#z0jndcv)mMBA9ELKudsVniRf5nl^capWbKXq}GX"
    "ZIYln3?*1{$le514$!C=3SN-<54+kg!L<abWBC?AkM58!Y8+Ck4n_c1xR*PW1Io#Ein(*D<!G0Gr+_t~3M1XMZB&|9yB1^=nAbDR"
    "1~OV=3}*3|r9g+pEu!xDEvJ5?-$OihhiJF4OS};HiTsl||1)eIJ&0kGY7UkdR$4Qu>OrzWow5FLoZ!HdU!2qdi{(H-!?B&{<RovV"
    "C`0PC8hrS;OoJ+AzEn;q2QFNw#pf&(eAWQ${)&P-36G60c$N=46VX3i_H9B<aoVB}Q$_x7mh^u(mTab6(miWtR2^c>SFx?WyV|@~"
    "kN;~8B9#BApAsQGsO+NZ)AVmL%pEjvk{=vg3Rl^m9^CG4eJpT#h>b#X*eLWp!-K`%-?(*U*Roc1N|6ZN!S|0{#|m>sJ&`GQfGr3n"
    "lYBil(C5ZR)ib(Hrb9j*Rn>%aniy46tZFuQo6G{77ME)rW4qv*sID30n&P|~lW}(g*EH*zKCbE3HN9M;hwb)oO*XH_%yy?$^X?j$"
    "&^lc+dhMY*vD$9ml^Ymn$$PSTPJiCJ(s?y)d3~<U8&_%G*bDRK$E55TQZt|R&$C`Ycay5oiGQ|q8z&VXcdOUE*1zuhZR6%7(~ogg"
    "+8Bm370@+-4u6esF3jegt{eE=lI2;yfk~u4P)#PUrr)>Y2Ox6PTN8KPoJSDZC!?c9z3Aczr=Tx`vp+|imHb@d?5vv7>Na`(xD@##"
    "NTlVnHp<9&7I5{Z7L{=dUwQQ7iN7zi`qeEQj#P%pxu#Lpbms@!j0$9<QJuCM!ntXCS_$X0+3#t)#6?x2qAp?4l%QypWHDr$8rq(>"
    "OQOwF3VAZ$hjJZH+oe?V({@RiVi=yHi&)Y{DybruxTs20H2rJ_MRTg|*@Ay5VI=r^%XfM6*-mnS52{I4C18OAc3$(OO;*Tf;V%ns"
    "R`Y*X*-cK@O*maCo~~5Y(!A-~(X?s8yyJS$H2(We=RaZDmg2IN;1<hWYD%igm?#ro?m@{v|AfSJI+=zka5cc0gE+)z_|!^6h569t"
    "B8t?CQ_89UBSbSDOc}iOl7EBQTQ=eB1wYH2^%*j_=Xg#UNHFQqQxl{walnd3n%fF8?ljWuueGPR4du{-D0AfGe+$^VoztGu?CoCl"
    "q78e<#+`2Y6@EtpVT_D~pwdS-X=n_PzJaGRK49joluTfmea;oZ?fZU8!6#>GlQPr@Y>OM>)u^Qf>VUi#<ZMBREg%Pp6u6&;ohdB}"
    "bffoHen>|?*s_0r!evLK34fYo_3@-Q1!Ydeo-*<R$`#uZA!34P)J$$WDQAuYB5h`TDj=OLaNGArMR@s@n+#%gQ;r<;7W8Ng3vo98"
    "Bt*q)R107zQs61@RE!v$JLkid{GiL;$y+_aU^lsD*Q)==*dBUFx6bMSf>Ps^?9lFzsPP*&Yv)PCs3!H=G#)k<2tFh^_SmPzjm~K+"
    "6Ch*czI7G4wBs+G<9sJ@!4sq_H0oy-YQKEM=t9lfBNa6cY`b#ARJP|=HtI_2nT^_-A2yZs+WZqTK?D`r!4x#H2Ibn`A23ecGNTt5"
    "_id?(?9OU0QnAs+G8^>R%_f@;?F){XNp3WmcTLPgnNcuIh*QuH0Y5+p*bR^JnOw75RhaF2&b^kKLp#_CjHe@HdLM8tCDi=10x7J>"
    "18ct!pI#Yy;v8|VIP$&}s`lFtOJnF!_?1f&mpP}cPWc}eF>_gFVxr28Bd*-e_PoK&cHaa)ON?W$#JJf#KYQQ%38hwC)?eyQq46&U"
    ")$~c~`ez{yL)*jXwKGr8z)=AQxntMPkv|~{qYBTMJ}iIw#wVI;$KJYcmff|y7?ox<HQa=)h=ZAa7`c;o>`#_3vQN#Fs)L+-qT+np"
    "9cvJlUF8|u{`R_UXzLS}S*gV`&E#w|+OTbVsU&L#S$%A?SyB*(aa9i1B0J+VncK!JTL&M&jwhXK-+$!(SHJrYBDi<qR32OtlT&#_"
    "&B4`jWu1A{kHBYnt?(=$$!j+=;d-4VR}TBZF^4()r+@-%qCAs@JXfV;(}{9&>moLpayr%!7h`-5M={S4yOUK=i8=xzvWmcD@+zVO"
    "v%s5U#`LZG*hMf4WrrD6584r~htL1GJrzg0E0+A(`0E2{ps;5@V~7d`qHNTVw1wv2H3i3`yskutC>4ZtL~1u-ZkcLOq0a@<hdWTi"
    "BO8>Ru+wW6cfE%4V&55q0e=FMMqj{KUgn*Q$1E3~S5I-Q^X8E>y>_jOY5Lc$eN>YXZ#YF>lv<fDfWg;bstRKL30KUYFJCc#{`~WV"
    "p=!QiXMDE90{<u)edqG#oybz+`VMRE@XcgUKQf`HA<@84cAMg-TX;B|)g$_tJWy{XWYRf5iiHQVxrAqt0$GIQDSCpOG&pyiZZlyu"
    "?vLl3K57|3oeNg4{3_$=&AYM%l!5yiqJ2km6zkDdtr)koj1CT6(7G%cUV3>eEmz?31&b+5{>m=b?dr<932<R-RABKA?v;NX8YIP3"
    "7YDkXc?gl;OaomE<b*jfUS;=B3%V$tl0Q~62>g<R`c|up-<LmDWa!YNt$cBXx(ItHS2Q9@M4#o0kEx5031vkI_Ne%4d~t@l2y(*;"
    "Ix(qsk`+j(Bh^;W-tXnX2`>sf{c`gTE<%V>WWx?FmPp7fYTv;{*ridP+QCKW(YM78F2Vs<Z|?A7y*o0r!;2U?xuc6QAgw#P=unEh"
    "oP`n%MilDahICy)<;kx52TmX=5vz6>V+uJ0mz)g=e4Tt%aW6$^6PC<Kz!p4sL_+M0$<3XegxKjnDJ0=PO_95<onxE!kYsAFntiJV"
    "9IwPL01_0<yO6(c7BMBVaq^--pO~iPM3!(1D}_3pw4B+}86u?Q<9?#~fv3f6P1WgpTFOz8Qfb15z;j|Mv;Nu4ZceTY{az^<L<?vA"
    "k8>aObAJ%s=FFM%&EEuXr`sHK2zPZo;5Hns58_@(%)t3}-DI_S+2NB<0xQLVom!G0F);RsxH6&jH~PLvg!{ArLNAYYiZ5%`ktgXc"
    "5m(by#N(fq5X$)yV0IX87bmJaZ{hDpMUk5O{rUS7BG~Zv0)`to79C<Xrq)cYdNmIin8|w>c9~~aOWUwVz_6u*LQi02vmKBOrl4HX"
    "x}=ZQ!Q59m>N%YK^DT{cUD1zhIQZm$N&YDNa{4=RWg;l+!=H!}yyBjIzE`Ql8w%=?ab|l2nwx)Qiza=uZIN$o+>*cUDXcS_;^RHD"
    "duQu6c8QyR7I>Zu$20}|J|^}g1#j}RqNq|n<tmJ)lue{I{d?hjpExOG3y@C<&_vxvs6n5D@Xb@{DKW+kd`kEQwHSaOCVD!Mw3q%n"
    "6VZV{Lg(O6Qz{Yoqx`c~J?U3~>jVl4LyiH8K#Q*CGTtN>@nUQ9#<QZB>40AR*~tLYl&p5RJ|jNH`?i%DCO%dde4a%;m2}NnmE7Ye"
    "B#N5^Yfn_3^o!~_b09WCscL8cEbMOY>Oz-3z4hepgkDM#+-;*5#2*#k<|M94+gqWA(ye5~!WOlOr(ao5mWi0kzsR5->J^-6C8X>w"
    "#Yw@6OI+#wi$s(`r-Y}{F%<PoMT+Xgas2aZe^;jP-HGUc#wz?3T*V6(ei1!DFH)yhCKRzmBF#6P1&04;)V(3Ot|uqxDJzqbhz4F4"
    "p_kys&<moVsi;ytCH_Co(`U$)R!>P>{%BZheBq}{I!`vD$(Q3Ff5swEUo5l`+UcvY2YUIV9_r=6?oy8eRrJ2;hc3mgR;8mW;eg8D"
    "rJ%IS_n#x3!hNOtorjfvLt!N23i6M2U2De%Yzwi7XRYg6uKk!-x$O5ubToSOs}fISdd#DfI(bXKxRc|oX5iBAUG-^SN~k<XNnq4p"
    "Q|RA5C2D*9HU0kJ%IJu{N!gIUrbFvuUG%x%g}?U-JF3bTmLeMS-knYQDq{KXe$8Lg?Pt0{ds7su;Th7#@!&jX06q{O1)q2Igy+3G"
    "?hnrq<s1Ap={jFUXw2WFc%#3jvD04@{nruXEr9#cUjR5EcJ)`x@|~|LKI-PY@N|+p?wzx<+%YfYUhIx~QDLFUnXY8P5zlJ^-R@i7"
    "vt`rno8D!~xX*hk!u?jzKT^M}`%`b%542Nm(dPiIt?AEX*Zq#KYWJ+QZ;GGZ@BYkJ70!6JB497mzFx|abo)kvp=#TFv+T6tLBF1l"
    "f7S%-?9U6FKJD)dO>s{Y=}&|mK*<(i3*de{A;3lQp4#Z264(v+{-z|AHzlKfx_PEM=Ev$9Pu?cBdgd<qK+q9=KhPl|+B={;IG6~c"
    "fAii?&4bIl-W{N`NSIMJ`O&w*kG{UyY8&-W@*c^582Ji&0PaDd_PJXDp9FAI&JO{w3H)zrP2~ItSI3|_ia9r8HPPx5#gP(dCEx6C"
    "5JmDUU5VM}+Gq>I*>Yth7dueGn<VOS`8p}3L=E`=N@}0IqHF}y1gIAm(FsNg%%zj4w&j{85yS5men<;CiH<w<!Fj)(ml8Ag`}E8^"
    ";iSwczDGdgCi)IaD2}w=(R#yD2&}H=$M_$Y5`i6({3+)rpkKu`Q)IuQHO18uR$_cRy$lN{Zru`2ist=e2fZfBTUuIb6Ok?Q%G07v"
    "7UGGBdsIv$MOm(|1?`;olHX$s*|<?4xfa#-SUj^$Tp}Oczaf^2#lo%>v|Cy#HpKg4vCwuYP_(o>oQxlJ`$1BgO^62{F+Je!1Oisq"
    "ccD!xyJOcURlkxa6CEMM8Q+Ba3Sj#QNM5ld*w{J}BGdqhv|>{8k+o%=qPbGQmbFn4ACfA)fUlRu6qH?mwnW4cEuBL^<Y!8w#W=mw"
    "ZJwC27z<NGaZ@3vTk%A6NYq0Hx;l}@bHwCrMT4Te9dApEkes4(CH!s@3lnHjh&?NX^a6YVBpgrrS8Fo4`FD{+j@Rs3{fuWx_dQPv"
    "^Dll*_Vub%tVLuyVc3;nHxYYIb}lBn0%BCOLDVNvj|@p6<+pg}=RxAS?o#1ghzAFLeYd)c+_5jn>3&2wnbB52Z7DE6aEXY@9yKOK"
    "Npe<0oH8=@#9bk=prcYmQy=Rsq<!$=^BSbSB+5vz{smBP;7g$=6X=0>y!8Q+vJa3#wNi)o{!G#y=~NhL7-N;=HR0-%oQuX(bfbKG"
    "Xb?29cHz7ak!H&INy6+s5J;lcpJ$pUb#tjt)QL#1aO5JiNx{5NNDzeW6d*A7SBerjJ=v5fmN1g36Y(t=1L4Tg6~c)oDKZ4h84Y#f"
    "q>7Mw<=*+P49n~BI#e|wtDz&`01zUf4z$oR`O~Gn>F~mhC=-_sVfwm?9ubkRmLMzP7m`3c1a>>I2ibtsEBB{NT{K%o)n8T4nF17E"
    "p~K-f<9(-e2D3Na3|sf^?UJh-Y`ynWBGCV{Tik}oNUZPd9%?D?!oSX6MZi^04x$)yqI0Fy3yfOhu;f2=$Hm~>xo6FtTO}5>w!YQc"
    "TKV3MO)*~!GW|)>Vnk(srpU#ZBJN9x#&HpJ2Swl{3E?dw(2nL5b;Dsal`(XJ7FDML;2^3)mv`@9GZ9C@b0Re%d~u|@NZgl<xSc^c"
    "`+Ms)$3UAnqjS9a4D}31?^OgC3dHM9E<}I_Lm<H{AQUiU=+7sC&ZM~TIaqA)8i3mRb-oX0N4>F<mZwy{u|zHpNHaSlq=X+j9&85j"
    "*G1sZ5}vnGL=a}!m4pMpDBFa4MvF&8H#|PmS%4|&w~02Ob=f+MO(+{g^nv@QJx#%cd;Df^Ou6YCma;lBmxf+~9f?<0(7<<jP((3L"
    "SS={6@B=q=XD9qoicx7T;`D)myVPS(pw*-C6~T<6b#BU&;6J}p)NT{81c%|^Xhb2>s1n2zN)(IcE}T+00wn=FLsGczfq`sq%s@dx"
    "z40V?V`0tC_{PHObA*^AZwNf>J}aC%MaPhUt-qKg7!>Fr8nof8uU#RhccAJHl&sQCXn#Os_OSlh0Xkzj5bcAX0n4~-wBW1O9M;ib"
    "cjm!fq<yjuA~2<fZiK&qW;{&=YrYD9Lv`?XGPb!<{&gaia_!E;K#MJBbakb-Kd7IO|5tJs)rZeQ9}1B26xS3~*9&7Ddv{%b9T)-{"
    "0^gher4$G&A_Nl=h82nIx~NWs&OHM)Mc6DX%E1f?Ybwe>d#(ql%E+t0q=PG^=yh4b4E;0`TL^QCtF7(hCj!nmE6@st&V|6+<QY#G"
    "HN1$=3fuR7DLvP3O-ijlCPBSqljs<PB*Xw3v2g_K=D|n~3l&4SApLc~5rSh#xI^z8j_m7ji+-F*6S5O-oh_)IcgnhT>t2PxnC%~("
    "J9qAlI|~xuVhQC$0F({_Mit>10Z@;DwxbGMBJd}s{{(($Ue>UKX_&HTmF&{=7D&({xpY|G*Pn#EymI8o<@z9zl9TO$q`E=(Wy%}@"
    "v*LU&BL^1vBW7h;FDGLo&RMp-U>hbV=x%`kL16N7U5bY>taH!bBZfQ2S<`SX^^9P%xcciTK7o(s>ucrmcch>{^}UdGx==p2d>9S1"
    "ZXK+D$yO|6TOeyf=~mI)EBjU_G7XNzCUL_PmyKCwm~ynx6`?V%00qX25TmZOY4Q2Q1WIsCqSc3p>nlaYxWvm&;Z*K`j(eJ@2VF!D"
    "+KC@@j5xDNl(<Qe-az>wCi-02Acf$B$ZitOi76l@&Ueruub$atNOCcgWceXMGx7?ib6<!m+~l_baRPUsw)W9C5uT%eV!i7tY}p7u"
    "$s%eEYl^`KSeZK@@fSGOrKF-1(jlwWrv=D-mN!98D}It<E`I)MGnRVa0{_6d=LKxn3EaVo>g0D=6j{jDn#ilv^Z+yo1s}i}srjQd"
    "ex8na>iu-&N+RK;{S{VUDnbjsCTBPq{&S*ilL(DNI{o6!pfYr~Ya1bgUn%D32H-mo$j*7Jp9!O?2`eL?a>h_77tCu1y4<R)zO+yn"
    "=Wenug*CfXlS}US%P;5fN%%eiSL6g%I)qY6z<|%8XHq&2Gze$Owf7}tM`SOi)fJ2b-T5@6OM^5cUx4}{Q6NRjra&E7-Am-FS|SP2"
    "+=Tg9nxyiWse~}qa59PlX+J2I@>y;&l&ut3!_Q3RZdu@u@@M@EEtyj#q=hR*;M05%yQSprXIV9XN`+}WVJTaEbqA|*4JAI^nNpG$"
    "NQhhpmsON_u{uIgS(n?`&K>2T=Ez>`18(8O+53v-4YVqb%l#`v<@D4!bJ~D87tEb|95|C4`7aLkWWdFWjilp?{!S4BREoNs<*jzB"
    "^VHk&LDvtwt@_+bC<IgwI@})Z>RPlE-c_+(L?Gp!Bxfi-m24r$0DRZ-H%M9V4R&?;9e`e!jDP8Nm?}vVcUfCU*Ne8&H$?8jH-M-8"
    "4H-J%8@O26HryK+eRyEm{STSBy`JWl_{L7vUABGb?#r(c64YyDFHT>;f#0<)q73Km=b`{7GtxvtjW|-&a~xevg~N2StFb_t<U81e"
    "9#u<KL0g}iq)aJLY>m><g-xOej0Vn|QnUwYU^y68-mW^nVKQlm7Id`32zKU~-nshD=&fCg79ecMsTL;z`omnKqW~rY6Aj@HIOza?"
    "sCkkg-NZk#?fgS7w(p0&#IuaKfbd6Tlpk0$%s(3IXy&7k$>QOGMGJ1Wdd|CWspqBDi(*|}OIvUKvFwiIv$YMBF-YE!Z9vq<2kwJK"
    "03=yN`#=^oY*8|@&w4EWCOt@3i|HyT<xq@p5oiKFs*s9-KJ1}*SX}SE-MTnCsJge5c3n~TN~#xP_qu+J(>i$z_3k(HsISx4aq#7c"
    "N$>@h68Tj`F9&I`BnK&Npj1L%+$56Z$?|`dq5DTp+b!0l-A>C*0K0RwZR2#VxNLDH4D(ok*z?)33kOM0-@xXFZlpx#E4)8S%GU`W"
    "(8kpd4YhdbsMgj70^9oS94aqS5!Da;(cH;DVD0gT^Q0WubdZOlFI63XH4?tSakdWDNp>rm;YroYC6V~92;JIs3xR-04|Ccm#0p$H"
    "*w0(?{;Ec1&YU?5t9~<Y-n{<ze`9_X0!Unr{+k1Dr^F`*{?w#~@FN&PjE4}bJ^_aS5CZ)!`2hdqtK^D*S3Un8(hhf5v_DpTzF5+A"
    "j}#ffJ_V}?xkBIHj}$2s^kW!)Bv4N!mmzGqD3lC5DmAPV8mv{ikJ%5C@?|*0Gvq&9q>3A9tl<`(uyzLEs~O+UVTh&(fo#Lk1ma^%"
    "9J7~Fwxg0QL4wI_LkvS;0fV>mGb*<5Ls3kCw?HB=Se1}eXJJvC2L^tnI^5%<E7)NqbL4s~<^3+%1{>QxcroCmD@9ZcGF^GfPgj0M"
    "g3ToC-fq=TM{m6gpLNB(b)3!Hf!NYQj0}!IqO3S1#S(E~mvPLjwlDq!BokNTPh`^V_!F|Vg(~qUB(sVO`YE;F$^28Q7GLC_@ln}p"
    "`WbX*Ht<i;-<nWAo8K1dXW3@@IgQL|nLZJF>gOWVF3uQur)~nd<rhS%CNXDPjsta;+$+};BXH$f7Gyz00p~&e7Mwv5F94{7A5tl!"
    "AEJIU|0tA@fj>YS!5^Y=6aOg6@sEJpPCrERM*dMe&Ob0Y7z#0MG!WdR2g4911W?MUY6z=|LJ_r{RQ<5We{{<?Xj7SFRe^Uw!h$TC"
    "m>3U`O2j04B^g0Z924A3Crb%27yf6n1ffFMO)|-?A7)7*;wD&BXdXoQOQ4`e!h$5dnDh*^M-+uX3nh6WjxlP{w+^ZKfwC#v3)7pA"
    "AdA4r2nce@vm`HomXC-=Pz^nUqU;wINBJs=02O^$JoXXba;?ki-Y@zPhXVv|vby(c=-w{4IR_@)vpd0AeEDq+-dPXBL&}GRHSNUb"
    "9Em|@-pP_A+6JwOH}h?NG5?b?shRp9iFkm9dhSVv##FCn@*Sxuh&xg=`-iI8kD=<A6j$DhK1!!kOiF&_-FwbG?v6TkRjTa{!6o;k"
    "^gKL9gm)4X-aFMY;W~Zn4HoPWEMPt}EKL_E*45o>#AK*IG7ka=L?w#s_}X9dlHd$N3-I(2o$aBDFiR|ykviKz8Sa3t#mAf^a>Ij1"
    "IiMqCtOILFbehDX)3qY7?D9+Y!MtdDK8M@GoXzM45<jAtk#o_o0jD!($W?MMWg-mp^9iRMjdTp}9qJfE&8omnf<r-)yfAb^mWFV{"
    "SQxA_n?>Z*AJ6%IrIg5mpG_L@>hq~4v$~cpS-QBZrQ#=|af7JuDNn$6taDER-@(qw_$@jo(Kn`CVLASP{mro5K_Nv~47~eark}sJ"
    "mw%_~JNNJEYLU{>y{S0D^m0L@L~7$91k}SRzo!V+eejCo2=P&QMWykpY>6yjD{KH0BG!oj80(zw$8RGLpY+*;g}^Uz&yB)*=aeqV"
    "-NY4L?bA_ooc;($gZ%_`4y4J*!(>kgqG8$l+sSeOh=_VJa3F*S$%gjj=w^x@lDv?V?6$tSWHWJ3;Ha-rHv818xGi<~V7zW3ZTnT|"
    "{AAPl-K*b_oliI*M8vx8a$sj`1;A`Yi)fTMUkKeUCLbSeI-E?YE(0*GbC8Bh4DUq_28wB1(ijwy(!FA`MBs2GQJc>cj1gxl+alVf"
    "SRQ9;-y-#_dBhBMsgyX~P7=ZeFd)Lb^a{C1+leYdg3|()=^;=}MPwBMpH<;~P3%mWX!sj^*m3%@rLb-{h5-?sQ7IR^MsBC++sSqd"
    "CjcFeYw{W`!SwC4Bw_bj4ijT2FXwQ!r9_iMb(uc$64Qkn<vOPjo<X!gmsa^U;jBgUPn|U&dGwNj=T$%7;C`xQDy?oW=<2G2B?{oy"
    "xbhy+3@cuokg5Rc=eQIKumVj)?$I(;w4J~y=q3q@(m$c;EN304loj>@p3c|~z6*$XgzgxyYz%Mt*loD$p4QeS_lV{j0f6fwur&QW"
    ";!D75hA~`RjvLMv<Q?K6-mcu=V+XRA6U*Q>>KrDJnH*{(0Snt)N^OcNu}x&N=zpuV^?J8Kb??t)pe|tp_2;#rjv{_z7}^~9A*RD<"
    "a&9L-(EgPlJiKno`GYhgAq+k#t)A|0hZ%fQ;uwlrRCjGMu_@qAJ`wgCbk~WX99{5DIqXNsVD-P~*EX68<uv=E#A2}32d+Eym4pcV"
    "3A`PmaWgou0s~1wLIIt#b`-$${trQ}=I$mT3mq+xxEU_Wg8aW?6Cm@E^4C=N#pw8*=v7YYH;)m=B+F|_^>^odB1xfFl|;;Fx_9t}"
    "o;`Q&GDz0!o`*swSnDM*0;KJ4LI0s7nQ%i#AAYrMuuFU`(*R$N6tX4llKfL_K7Ov`pR${W8UA@8z*nAg5%*X-w|{nVLQLxw2ls%#"
    "rDG75=H&Jm+7>b6HYK6wyuJmT#vK6;WQ!X`?Izfg66}8!OxS_B=A|KiX(>-pY4sg&^W5V(984YUM37rP#5}+*&cxy#FPsmI;NU(a"
    "lSP}5;e~S47!0Peap86<N~zH<g6<=WksQ4UbZM}bw)KiBFu~0)EUw5&>Ky#Eux2a99am6Q3{XWo(r5i>p<J+o+ac7VXb5(<hsH78"
    "cgM4H=C}=oxw#MmfH}5##>nAJ$%rMP-G+8CsX0O9#mTu}w&SE3=ir4!{PF_SU}80~>T}_wCE2~lgPTQcNb;%D!RS^B?X87BV0zuZ"
    "d)qbi>#zIMEGOiEfq|R!>l6HXk_2Jwk|XSu5Jx7(+1Gsk_~s2#PAlG4u|W!`@$I3clrw>j7H<W$6oQ}8CH+*g0tOv^^%{$3^RbfM"
    "udan7TIwm4&LPLmyC_FHva*ywY7IINo!7-|Nor4&!#?e@`NlPO;Vv4ec446U-d=~}3j!+Jb(&agoQoZK#hF-)bqxSE-ID}3iI1ny"
    "$SRQw6eJi-@fNxlire2$5t5!~+d~fw+!=a!;5(|rlexoD?r^mF6M&8I26qU*Obq4y@5=evfY93b9$#&Pfjb6%t6ngbUl6OALW~vO"
    "aV|21qHT28Sdn)Vbm)G`7>Y-!6S4RDx19poA#ZDegp?u)GUat>l|0^Blca{3U6>YLzxQ#tCcCrwhL@z{J->ptuc?DlK_^xofRz}l"
    "*3pU4Y#qNvF|gxB+z->y38I|*LTOI6gu@}^ePDTzOHt@1PaJqBId$MU)y=*0S3-8vffJ=Aj>34`{@Sl}U-19)_9lQ)l;{8WGc$W%"
    "nP7l$NLB>|M6=2vRWz#`lnRnX4pGo7prD{;5in@gtS8}+tcpq$&00|rsaX{jg*L0w7A%^m*ix$!JX*1s`yvGP|31$<Gdr0LRon0H"
    "51W~t+4nx5=Xsy!^Sn~`hMK`JC4)Z7#@r`Bo?TDn>PRELs=4Z!Z^b9EEh@kBi^<`%>KCzPv;JK|@<;Oe0ONXjPve=D_BHgsd@Vzd"
    "(h)|g$;0dZ?VnV4$h)rY&uXDZY7@$%=+)eag+7gjqvfRoi1hwXKh*o#&<pVrb7cY?i8%Bzqo4hVMX5@#;k!+IrEZg22A?*7_=4-9"
    "GSGr6?wE-_k_zH5=wmv`vv!gLVJRsSFnluTBoC`0az9lcp)D&JR(``)Wz$=zm+7FRFbZx|di(q6zsSaQceK_HCn@cK5Ti)avFTzf"
    "M+5!?Z^>v|W@nqUS{KI7*^Y5{3n-mpEH@4dlwjavZZkdNDIY!-@j>Hkp}5FP+m1eP>Gver8iIs@O<4_;L%@?cf!O!9;)ssoSv1bD"
    "L?g2f!YR0_NPk)Q$jM$Ph=J{ZjIG6*$;>xOY!P--Hb!hMyme~7v5?qFjEg~Gvz@JpMU2@&M(D@ldvO<*u2A-7<)(ngoI#V(RJ>rh"
    "TE6j0`JBp#at6q~xR;G5^ON5|<+uLoxaD}5krhSFkfrR5#9mvDpZF`1$86mEU6WWW@@x5IDEUmoK_h_qZ<j0&iya6>Si+X)kd=|c"
    "GZ|mtBL!bvP%a>37<=+-n9JybxXq9JYANogwu4~lfXAO7`#no&%tfhI&)4>4&fVKpb)h-9)u9`b)MZ8W_oY6=yAxkZ5<ra|WqZ2F"
    "rfJtxtYL>}GNnZmwUMdUd?PyS_uqs4!$y+uu-Q%8C@2f4iclw!a>{>vR089PlKlvmX|RIKAo}vf^|{B{xEt)#lSY%ZvFG8NO$O53"
    "&b@nl)}627;st|96oY5xNLVl7)1HK^G71WyI!x?aVJ+P}Ep*mkJF2kAoQ30fY$+4wRQ^FF|13ox=A^*dmv=l0Vgp!qzKUC#vk8lU"
    "Lnfnx_<A;&&tp&XNWgeceGr*RMm9y+gv6uj7E>^%5tX`ZN9>Gvv61~~Keoh>{(1E#*0%SmBaw6kA%`W9OFWAMok@6mU`iHE*C<Fg"
    "71JG<F@EoBaOYoS^tG{?m_`)OR40%z6O+qApt;?0bMCO3c*Xk)kyV*V;^q;6TinSJWG*kS`z`#TPUQy|&C<H1m)b4vz}=1=dxGYz"
    "uaSa}+e@8o=fprhcO66LKYmi_DvRNnCL13%u2{%LHODz?&D}0R3D<j2OiBB4tG^{&1&{(BSV^sM-mUt!n4|F?yvtmH>5d<7TTmZ!"
    "e9Wrsbp+AFhC@d7#;iDyp&cC=3x0-;P2&Y0hGX-Cg|kF3+@Pp4x!{KSs351HqWdihrO2Ta{oFeY(jk7%iAsQ|BT}IJAsJkVi*tk&"
    "m0=%iXiN~zp7FUP%zwvlNNyJ>@lkM%@?#UyR>Rc8#YNXC*;^(JVA)$HSprj0ab?^8-RC*2syC!p^>jZ1Vq(#Q{CpQp7Ev2fEq*R5"
    "wx>aHR<RkIHj0+UU~T5_@plYYsQ%T^z6E6=@-a3nl<L@<l<Z};8p5PrljJ~9)0gg#hD)Lk-W*feHGhr_estXWKJ=(k^wUiKqHs5="
    "-;Pv2?m!&0>hj<K9Km@Z(xzct8CtH3$Ge$qYC9`2V^UFa!8{U%zDr=i3Kc#v*-`4%vkGC<H6lv^)M?m??`pwSzS##kKI?C#svn+i"
    "L|1F$lO3eqz_>`Yz{|9@(WG+cZF$KD!?tYV9`}mEjCf@Ck&1h{rOF`yt&~A-AkCN&Rk}#4q?L}#a6aCKKMM=0lM8UVWae~nV3iD7"
    "GsM!eBu4{sDMu9Q-NP$p`2%D4w4$!i)+#=V$c|<x<*-J!;1H70r4*z6Q6_i53qw^UWGLW{IJqaKVT5it07fR?Mf-g87x*`%Cqf=p"
    "Pg5tI#2|*wrvPuT*X<}Rln!)_!z3!Xwo@S&-C=`dv1B9YQ&j38*<XPVq>tfbRB&3jLdSdDsnOhA$j~Q1R%b(3sH#?T-kg3THz*%~"
    "a&OdX0pYIz6E1=?*?4t@;O4o*BjPszcc50Ny&X;DzeaV_j3eOko8qY7Z22u%V)l?Cz7cAjeo?VZY;gIMlO{Om2&zJ#23uG$+81l3"
    "1hGF7SflVMLFkMFw~yswJ?66{SgzoRz%|KESwdC3w+STWa%>J8p7o62uKY%PzH;LmDw~*pwtj9zlorTT*cz@8buM=~WBUBMML6v&"
    "pKyE!)4^+B*etNh?h{&tc5?zQfSh1P#N)NZgtor#vYxpeaytJAju3m%YHegM&SD|*f*u+EWa@w;ec~W}eX3WS_BHF<Z&`wPrX}uN"
    "xt8O6^}bI2Z=`sO?$?$wE-JJIrbF*}AU<qCTb(HTyA|(Z#2kV?|2@{Knq8^3p8WrB>micjX#i%CBC589uhmwJzRHS$rbp+#{LYpL"
    "_XyF>q4cVoxbUQ+i5sdjN`f@|88b|ls)bG5$psr|Imu+*mwD`dY;*B~T;+Y95{~`uP{Ny(_~hdQ>Fh!1e4>e5D<tcixSg*8uyR_F"
    "0<@B=-1!l=0-^_SWpVKmwMtQq;pPS@*1*93q`a&~TdyrhntYom$0dM3466Wdh!^4v5^9KZGsRv<yizG)HI!1wQVKZ^2{rkrhr|Yr"
    "gyMzu1jY#*mEJ-k?dUHbWgE4%i6_}7FiX(D?!mHmZ_391|HcTu-=dgCesFUtOW;?)b@gLt$Y=j5$kt_%Ez~Fd{4_UdY4W|y5*RD)"
    "knPEsg)Q-;<0#LZm;!bA83}Ig#!A^!mKVeDoFWE~u%e1lR@fPJ5nFO!vXK?|K!O!n`d^!8tClmbiX(6}tIAftJ^6gH){^`**~lt1"
    "IKiqUL|LVVW3_z$Yo>7}Q#-9~PR==^!hHtr5V$%M6Tx<;-`_v`8$o_e1hTRu`-xmUz$I-7Jd5m5_zyZ3r0D1Zm2hv~SI4<OmGd^O"
    "x?CmO5x52594s5@06(T(?q^iaq5MAt!F#``SZ{EUSNisY_AT|p-&y(Q&%ac*JbwKhK5q2IlX^i*Ue^TMHCCM~=sN=!ur1z8JAaHo"
    "b|M6XPtJfE5GwQ-!IZGNocDq6#7(<XV+XmZT2^2fZ1sYJHO5w-g(Y2h6g?cH;aXk?*;@@}&FP1f8QY>nkEEq4DSdGv*}HrVPV~0f"
    "M!3HSFN`=&Wn6Hn_zG6ER{B(SE?B@S)+c#3(PV|RObTn0n^)>qOHhvfoC;xv>OlB=wHIX~ApQfyI*j)6*_RPvlr=3?=UqyH`zvF("
    "f8Yo4rB$0(M{ax((dT{QK}WL%En86<B}5&~5VKZ?;7+z*gxEva%1HVr$yFW8$$E0LbhY--x6|g(9x{{JsRy~@eceM|4LzLMf$&|f"
    "Fsh(Pw=D?6%&<wGx$ys`uRFC7c56hBi#3AGh@J&}|0ZWFY=&5nr~fr8*F|iWoD~Ey6rs}&^K=wwCLg@{Qta3ZnnAi1wH{Aqp~7Kq"
    "Tq^{_+|J1&`A%4Xy&6|5lL?3`5K?WPO*Aezib@5Z#11%~{05|@5E_bMLMamq6KyJ1QuJC@%tH1ZI(0rsp=nlA5X^od4C1W{7@02X"
    "n)JF0AoJ??wkT=O9i`Y=M&>EDfy-ua{RSw${I;^>t03IF6eOhF!%GkkiQO5WYG*YVWl_w$PE_}O>2;U9WcD)??bbyhZ1Q`B`F)1;"
    "^?_-|t(er9D?zma1(BbLhp5CM@CvK1e_^#BsSs?A0^(6Pn3WhdX1!mdlDOrK9N_MOdMV))KsA%1--L*F65C;ud-oE@RHM@(5lc%e"
    "(Gp0=&u{0JKw2z?Tp0SZhT<0|C=y?20VZ<*wQD%m#m%Jstr$fK>mKQD_hkA*NHu&?WPFOnR4Obg2WSUI3MpwKQgWqMq}m>eq$<w5"
    "au0MjP!iUudL^ob65Ooda&QwRIFH*jaT_I=^I12WtrLJ&oA>G!0kZYj75z2rifoQuVWFkh$_R_`$PU%}@WU9*YBo~|O!iKKi@b^y"
    "LQbcC>7!EXt7UUCD(VcAvpHG?7nV8|VW|&@&$ohE=0lGL)+hp*Sa|o!;(ry>kRPH1@^UB&v<O=8<bqok%!SOpr)1ufNpE}eKqfCI"
    "=uc?AovnwbFmtwA;Dx4@2CO7v6rRKB+JEbmB{6Wv!nbyUxy5R=#h}a|4vzp^Ckqyaf_92imF!CziyUUWBuVIFTS>vrig55j2p1=V"
    "cG+rWEdOIHpNg;}Znd&iyV4(C(g}`VtvPc)E|PD=QzcM}LuFHop2hWm`;ZK)SKv=-ugZ!gWIuq-=SN8c$X+9~ljcfB6uuylE2B`V"
    "NRq+cd_>EaI}V4)VARxXKFEa_!-{1M1y04I1kF8yPbdy?)2j=;56Se)=LD!`^@$w_gTa20+UY<tiewRcgYXVJ8Lx_i1kSv5vyvLB"
    "LCA)V$>ub}NyIN_X)3}J5@p%9O$X`Uy+dfoGbLzE!gR1VprYn7wl_FxU=DWp3NUd6sea99n!y@xF|zxYJ`+5>8WCz7KIoq$h1oaR"
    "roJA<H|9phIEz74nri@4IHQf#-qFYk>1t&JG@h`YyC7uusd}py;^u)9&e}#N6+f(8&7lG(F$zhUr&7L8Un>Q5q8HW595_=5L78l8"
    "gd#B2Am&2wr&qIV6>_2<b-Xn&i_7blQ7zA8OJkT^;O-@Q6pL2rS1}(vjda7ON+11(B<o)8Gnd7~=+svC;YO+EH`tIL9yEnHCI#Y6"
    "pjo(rH&NyTa|dBch{w42HAy#-15My>EC_~dqj+u~rh<uib@dyTGCQ|%vvU(y3Bn2C_ry$K?dpGPeNcGj&)1@P^dwxUZ~EIUe+28X"
    ";Y;iNV#poqgQ7Iz>@EIZPP}Aum<f-vK=HFq#k0b~pSU@9?D&#=oBm`-euR610{Hl<i?|Yf*{a(c%4KUZYSP%bOH=yv*?LTgUWh3H"
    "r?P(>Z!k#gto-w8t;3Y)OPCVnU`>WmQErqLM!}Te6Vo1;2?|>53GpFFxAi_F;)GMBHR49Z2}xffzjBgAd!z@Id@RMt$e6x^f$x&t"
    "pul*YdKvY@NNK#NhD5^!4Rp$!*T`=T^s=xPkENk3f;$%+kZDY|BL43=cM|Q9?@i^b07$qgXM5m$!ctxMbR&r4@l+L0Y6Jzo;zVBx"
    "TfqEG-F}~%<iyk&3sPj$L0pZD%!-+eb4Ino7OXqh<>%^e9IWzgoE!pS@i@E+Yy?3KF$(mRFTXqxw5I@bwc;zV5t)>iGjJ`Ko@8Wz"
    "{qeF^6kM0ou>ICVqFnL`Lpa5KF^NkT6Y-Ht2Jcl7O)gI=AgF%B;Q}nk6<x+Ao^_c%R|PR5Q>ozsEI5(T9AcL||A?e|WkahDxD~Hb"
    "5U<%}=W!2SSz8oFqq%i;$z<)~9Xpao<BAnXPuHP7E%)guxq%Di20(o_W5&(o4h*C(zx+zpAw<yXATT1_vhW$KjzC5T<l2%{zzHD&"
    "4;Tb&C>I-Ueb^>znXjwwtQ0PeO~J+CbnbcBM;sQF&Lp@axIAiwDnId}BICl$#}=G>6l_T^YZ|nW$Z2$RA_56s-R(9~aY8M+j22wC"
    "b8FDgQH38Y?Wd!R+;nlOBsy3K#L1X3bjFMs(-0P-ZOV=vJ8DKF&!k$6j|FAknXv`k*do`eupuPBupqyTh(zFMS1;m{RA!;HYD)o("
    "w(C4rtU@o&$7(v?swd<o#@bfOQ1msf`p)AMv6U-nP~C)%YX*i383*<u+MMAAQPPM;;~CA)Haxtubs%z*P=`oUF!J@GNYM_~Rr@;Q"
    "fD;yOV4XW9Y;Oe-R|YQ@z9NDL-9<I1TUgM5-wPTL=B2O!kJKw`g?g`eAPxf#JzhmD4|gy__TGeLF5)&LJ%tU`N550uz}HJYp)G+C"
    "u-a=%#yF|l!#~}xY6?2Q2R8veT+N8I<79|;Lga`$e2{yb4WLFs7!sni!pf;qg;TmhE>%|uvLiZH<vcooG5wy_j5(Z>s8X!yl}C_%"
    "udFB|I1&U1Dw~rX`H5{r2lS9ZKo8~k?+Ku7>C{sU3d!dno5%h=_+LsIvQ?mmRE2-K3WvB(fN&s~hJ4Yjao~-gQve0vfwM@?z%6ht"
    "T4b*Q(_xt{>XuH#f#vwNbcjYsJse2)8GK%g*k$*F%F-(oKLDgjQ%wZ1PhP<I0lZ1q?-35()>{E@`_h1_vGBHq%Q@waH5-N*52I#5"
    "a{~oG!A3d*rg<m%ILzOGTW@Y<tEGuikYNOC8pU2SzMm~bChrhD_e12DxfU5Jy}+gpvO%5(1R4`UR-^&(xEGnUyc*Q5%4Y$D<1n!U"
    "4PwIJII_H8{Zg_)F-?UrUJcL!v_*>l8;2qS-W{gf7A)vSQFljiKxNZ%eXU(;!>J&}RmyRXO#yGP3{d2IkwR`gG=>{rv!W_T&S7r5"
    "gDL{3X$Q{Y;=8f!#gJmZ6;`w-ZKQV1vH!>#mRPdt8sVcuKGchPO)YaNAFr8;Ff(HP=y37NA+C>J66c#g7J{)Es04<OI6IRZyNx~K"
    "fh&9LjiQu{BMVk<qDRsN#lWcPiY!WHf*w)(jUMCl$jXcv4QL13M?bFm-E*n7T$?hD!ZXU>692-RY3;lr_uGM+jm)l5(2ky_17NcC"
    "_i!sp#omeWF=a|SYudAleks{F>NV(8wd*j4WkSM`P*8*#1wQ#MR*D~4c9U4P!ta(2Sw;u$WP7HSJjzR+so+gKj4gWmV~UEu_@PfB"
    "s1WXnjA4!|FFZ<1L1m1;K%;zmQPjX+VCm>ZiShz<sd<!$l17t~Xor&MUY@P6hXrQkSaGkepz94?Z>#=s<%(BoxhcZUN&*R<pj~<N"
    ";v<=0ut(C&Px_qn*jdreA8pF7!}ueFRT6SEPl_=?^tg#<R1maPA6vPivP~<Og37?l<p~s1xvFakG>dW67+K&q;G>9f?(Ama`8fD("
    "5tXT|i$6Wt?Kitd)EaKNG&9*yykFN$8`DRksEour=M7npiS1-VVlf*MRX7sYDIOq&T4f}<RNR&zC+IXhHci`K8HuAtji#|GUYiVZ"
    "Ek+ie)@szgA{g)@HWKTU7ZM({JcT21<5HRt?9~LHuH-Q;mC00qB+9KH{TKmuxrgJAp{X5JJfr!Se(5YOE-q{SZ=<WZ+tl)?1y-OI"
    "c!6z!d@3-8R-^xtKNb%&P}5dm7W(kT8IzwcJXH5*?xl!22-URyi!Zebx<WxzaVGpZ>ya(&<vd+iY~^GKubCVurJAif9O8pI%1hi|"
    "X`g%eo#b8YK8BA_kuxtX9Jw#!2sf?EXeLc&b{FW7h=ngY$nOOB!|o);$8?L7ws#$usp+p#ZSAr-pn`7BQTbG$x)aQn|L!({->y>^"
    "0nEYFs;mKOakg>tp_f8F{NDNzEiRV2w^(hc-e?ZwptWxV_QD!+@{6nzUEqFv8NrP!A2sl7xb)j;Lx|)tiXcocp*jNd_)9k3?7&~<"
    "w1^@8lC8w|C@)RPY*1dhkNTCDxDMk>DMqYHQ6t#CdLEo!Hm=_4fil~kLfOELflWsQHhN}1h~%$!Jxdbp|4=Y_ANJ)uEcbDl&|@N~"
    "i-j)`Es|cKF($nb>ZAOHIq9btj2z=HAm<2w!69j}Ls1>XrU3d#xC>gFsL+t|_LC~`&J?<X4bdHRd$8?~ry)cmZNd_&b-5aqb4lW>"
    "ao4Z+agY_h4NFO{VnLY<D*JFU#38AmKI~B6*pDd&Zx$t%%nwQtgs&3Iix9Pgnw05=dohPR?ElwOIToH_Gft$9>%+xQg=t(%$GkKK"
    "OE_i1h6Pb1ttw$cFB^Ff+F%eYG^1nYMx0Hpr~K4l?{P2Lm4b1`7X62=MPcm~;|O3;Yf>U?NRXtpDc?}ouAnulLfmAug4U{}I!E@>"
    "TC<X&60z=DyK;JwXgsZ9iO3;Hp;XHXzneEyk>`)t?L`M|whuNEJNPPy@T+6nufOqo`t>f=GayI{=cTH=JEhlXCzvqofhBxt5$hCc"
    "2!R%;y_K~)M_Kbx|D1l0aa!}=WT?CM13z!)GoR&mv$E0=OM~}nWyPydC|IPYaiPg+miVS~OgZ@*EUV?*%THfUQj{9+R18C5?X(+4"
    "kbC%(Yl#8BoJ7ZrE-I)&!d&1cOSUA3Qsqt_&GiKJDOB=v`@*DGLNVPD1i)rxvP1|-3oYDA!YI9R*TC}IFP{7?;TY(+s2T%>R&aFX"
    "M{li3p4Q6v6|gjpB=Xe5HU{<xv7z*c9F#*b!>;59B>&5!n-8Hibw7kt<=SWH(_wW#Fox@+H&EG{Eai)8xWWJbbhjx+hjztq(XKdV"
    "8LNPrK8$L+Y<a|WXk_Oqj?|JhO*h^4cVoz~3Cjl{poRF*VXuo;nkh0t(h;9TBDW=+N1;VBw;4FPA4&;v^+em4zRGm7$cln+M43=y"
    "IFr||@Qp<^VMWp75d+v(fg%ZjL{I$t7u>16R^~o|>H&4%gQ@P{Ay`}&#$uCmMR$nc4hZ-y&V4>18i<|Kk}fvE5q1EBl(q4*Efyre"
    "=uJB(H*Kb*YzlJFgb3q3qI_*0&8p<!6e;d{oYgICh=8Y+%PW!(vRZQxJv6U1DITeCHh2^rzjn@#sX}5?q-RM*t)3>z2$Z7zzwppu"
    "KhZ1J1X(?hj*{yrnIN!64)NA5J7`k|XTE}qsL<7w3IN12d?hmHb1j=}1#BnEaRSV!J>W;>V*>C)<_HEIVdT(bAU#wUQ_H8|4`ix6"
    ";R%#FarFGEE<xZ_IDrXqVi^!`j7^BX_z1^>v6wbR?~(L19G$%ALUIg0#w=6(cPRil8f2CG1a}XY4VYi4yEoN@-y2z_<C}|%tD0=h"
    "gn)p4y==#2E5Z%5kq;g&aWL~ULl4in>>#(&qMlYXwF{edh8zUe6~!cQq*W)-B?KkmN_dVH7vFxMMlH_alo5*?jaXF06)2)^82=G&"
    "b?3oD>~<T#a6S)&|5DP{!0T=%6#-A+w4U_}$SFqH5Va*`*NLZymmsnkW3Pm-SZV&ub?g2MJw7${4&%{^RQv>M!56{xHR4lPj^Gvd"
    "^=V|9$cPubUbUQE?~brHwhnxs(WqP*3FYd5S;s-FJ{+um5j~^|+OE}=GNiSlA#L$$&R=#jy%SDwyW=su4L_v}kpv<rT1Otjbew_+"
    "NiT&=279{s@FpfHB&!hG0J2R?{C44l4`ei7O_@q&>(B&JO#;Ji3lakR<ua7{86l2`v<JdyJ$#aaQ|{JXIkJGYix=FB2RTI_!x?Oi"
    "tN#!;UTIn?J5x9FVrmr(QOX@#p2Y{fo!@Nfw{aVWv76&txakNT8@P`U`~>?=F>gjCJa$97D7^6}EFcCsN=pHfS4gn4J#=yx%AHo+"
    "fSzfxE)r73wDr^~6K`h|#rZC(a#niTkR&vU1RgvTG`Ny%u0{2&!Z|<MuDC2E3MJowEeMwSzkFtB6<0SUTGW^?WSy|k2U4@6iS=Dh"
    "8{{EjQb^V&>@uYCk5fS`d(F#f#Gie^m3DaD;d`~5WlcZ3m$EJ_2g}O)%)j@Zm9QL})b415jHcP%dOv~=d0Mz_d<fYG=_s0}g7_2)"
    "B*Dr>p<HxVy=BW|T)~~y{?r)@*0qUv98(y^6E0RI+z(d4z~?|>+m*O51qqO?K>~P`mhc1~xb*fQ-$wXCQO$2vJ>SN?#G0h4c-{q!"
    "o~+tLhQe%FMKNAggoX+W`7>_^qKJ)g8Qb1(u6t80UkU->Bn1W~faWboh$U;mtoZ=#eMtzW93>J2xucR3-0WSfJAUx1sSngr&*u9Y"
    ">QPNcC0CIx0SIe(hgVY<yAJxWmpI@nBV@~+eru<d)6q)8FHamH|5#6;0=}A~*U;YXzylLk{et$E@+aU;DBMLaN6<^M^REh%oqyF*"
    "!osWi@)(bBfd57eSXJ1HJOPV``xg5p_XxH3l)AWDzQO73J#JM96@alr9sjBFJ>6WLa9-UZRbfRl^6#zeioFA?SjS~=_6c_|hJVV@"
    "b5E_l_|Xw8YQ>vuD4|U+VPO?ClS2x|n<A%&yTDOS1>^B-oC}Sce!)u=I2JbGDlwcD?ykBw%_-5CX4CIc%IFEqW@YTVg^@}1+wMK1"
    "oeIYmdz5!5rBYJ=nYW4r>N{i3lj`=Xx%#@<ZMZou(Zm&K6!@X+`~(nRCZ~o7%gPY0*KGN(jv!Bfs~>9?JOL?ez|m<rP8?!c43&Fa"
    "EvQX|$p4mq4k1&nF}m45I%WE*)b;Mcm-v6RS!P51!MPXU@y7c!H!Eui1r2Fx#vdcvAe(4-V+=Rl_!IlXTeTl=csS1pN;~Q_ZO(rh"
    "&p9HaeJWU?%2S!@+i;3y<>&iTRD;e;Un>|R3QD~efPo*wvOUxujATPi3Dz3eAa=g}up72W>gMDxaWi5OkO)9huOdpmk8DR*T!s5a"
    ")<yPiTOsHB#3C}zGqJL%1xwlIyA=hFiEMNX-^2#*=_fZq#amL+&nB5Y!lm2RqpDcp1YZe#k?j!or0VYP1_9tE2mtHK&{S~8gjZxs"
    "3mR-Af(~0P!;CO<CSM~Or;QquQA@0Cn&A<|L9&Msvi@moEc=atbwQBzn_#|XTG2}pF;69|4QhglDE~5{>WvxVh$E+ZwKxCiOIZ{m"
    "rlX9pw;z285Ds3=YhuduT~!zwJ<})VUk`ngA))XHVJ%{#SBEI2pLat#gKdtCTfv-Hbs-UOdp{&D273if2}`rPcdK^yNMFo0=TDH$"
    "`M#o~J{bQA4aTLMwjl>_c&byBAOr2B7kL+Z2iZ~O*3#gux<NrO1x=j|iTLicuV!$6l2Yqlfd>Mkr=pU}ko+NN(c1ySlxI-`3NhAW"
    "C_T3@n$t#Js2)FxZr-d%U?}7BQAk&7l`9dPpG~i*=@_|y>l_2_W;#-0O;AEKU1dzMrZBM`*-4BZ0)zj$2in|VX^*WkV{m>DrU!(|"
    "Hjw`9#Vuk0QBx>Ku^#V@E#T_nvT)9cC5gwpmxOFH1k~CbPR(+15V@zze~d~W9aiac&C=ejGW3|`a?_}MuQ}gec+3aqeM8IXSR!i~"
    "i-x;MgiaNZwXF_fM_9V(#Ld$*kNCAxPVdnc%AHuDt}`eAiXyRGu2#}UKR}%(F4s4~ob<_NUNB?kLT}YvD5-UZVNe^qicpO<1(b|V"
    "OYxKh$hm-(@dpIGa4)XwE^lr#n3|l&X55(cqQ<jU^-zk^Q1(?u;9eC(t;>vB!dWX!u&NQYY31I??5t`31|s995$qEc!B}8x2f4CA"
    "I*ScY<eLbK7D!!AxL(apwWK$bGcxlebKoL2mdW4se|fQKRk<O(D#KZipk8r>ANe)hey|R#DkzK0O&};V!5?E~R>)99PS+$}TdWF3"
    "I6{?nG^3<dT$<{kl%>2~@lP@l%scKSR(Z?n<TjWHLI|?!QDX^*{j^`qqiPoN9!20upfGUhOq|`$sD$i)1sXS_N+Zh)c|6)HI`no("
    "{AMai7KhWH_+&xw8krB%K8!ZP{qJ$`tYDcv33r@w%hA;xE)?`6KPKn!`C9o>2JzaF*#&j`Ww^R7!l}l$l|%by`8g(<ejp=6GMD-w"
    "D*Th2Ji<jNB8eKz$GO-jGr1i{s<@!4gDY_4kl;!xuIMb*J*V!98J6v%!;w@IuFx1bJ}6uPR=X9&e)K>BFQLd7#q)<jtdsd!2vicX"
    "?OC+La!K*C1CpPBH4H_^z3w1L2ND@9jgy;@1u`{T8SO1JKt-3=jCd_=!w89nR^G}sP!t3PlNDG!>TYAbUq)Xp7S#2-a#^aVcWOi^"
    "XNkEtMe&Xu>v{doe_lR`j&tB9pQ<ak7=#rIy=Io(1+u9P+#$w!x%`YXW#p;bCnZpUp|A$7hLr>Y!3IvP({Dbm*wMVF9(BL&@>!IZ"
    "zUNi{86R7sic5_%VGwPCcJ#AV3MaRLErgB+_d);TAB9kPO56v+C=l>KjXYhMxjo73?JKsbrY>VH)(`E7Hgq^WF9$ZTzFqS+t(Pxf"
    "ByD6xb=^AZY>BnO25Zas=;a{Pnj0;R&Y&e`ZnV~zW44I7Yl|!;*u60)Bqhx3y)(fIeUSa$;PS(2%l*O&H{n!4Z}50ZFn`Pra$j`g"
    "6W(7w8&l@&TqI=+1YzuaFb6F`#hg8AlZ6N@zw&>ygv-`U+5dmlC%2Ka+Sk=GtkrBN`zoM(ze|Pv^?@WKXN0O`vOW$1dZO<{LzZL`"
    "vD(<}P$#4R7~9VtaYNnHiFWJBqZKhR`T2u0ex*IquW$3fUF@-l$Ax;Hl$7Ktqp$n=80mj1$5(?5fPj@M2FO&rPtVU+b*MFib&I0y"
    "ZV6<=YT2Y381>Zr>$^#PTwLm-nxI)C=<ae6`w~N#6<9>-lH9N5jaL)+3hs+HqE}3`1vE!~s<%^C>ZrWWh_b-h++DE$myeu{+9JZ!"
    ">K(XDb3NSre`BbbtusjHCKr~#Slsm%pkapnI&dTzKObd{{Ie6>l%AltnWYo5CS!0(1Xb6s|5+F_YJ!`)*@W9jw_D(4ypoktjIeTA"
    "m$4jfPe!cC$C7bY+B>}eW3y~c&s5wjyu@<30dskQ<#I`6OqA8e>SOg;fHji;*S<&@qGu@(W>=FV2gs2L*@iS4%~#Bu0j0AhMnEJ_"
    "hHRrXw<%vp(XoK7yAmEX=ONY*hRMO!AP+v6Ta2rgs+n%<DO1$BBB<hbxlxB{-rP&zhFO<B3<4Uo=dpP}9;9+mLB3tll$Mk?($sq<"
    "!0iiWJ<IjX$y)PMu4}GlnzA={kcq4_a4wiXd=^jI5NNs{?agy&eMlw=84=%FzIyG%ZP(q>yf0armjjFlgJ~1mu^_{mktE#bvPN)s"
    "p>-kI2>P`o5<QY=0{Ng5x1WlX{aFztAklSUb&N=~(`63uuaPc%!|hw&UW_J-+$R`5`L*8^jZ$t;!6`hJ3Q95%8@C`#IY|3YB`Z~N"
    "dWy$X4a@r}BwD|~XQm@}{i|Z?Gc3VZUWYSSxt>EHNmTL-yKBup$8oS$`k)v4Arn@&!Uh}-ZdN8+L3~UZ(gWz<DRN+#P5Z%mB$E0e"
    "r<s00+^K$yykev`{CdYG=(kM@PkQJ7nHjlS-`yHrp(&Gd!;N5&EKSWP`N%S6^bkfeHGnxk1pSk3H@yBR>$I{4IQ?AI%VbS656SiG"
    "(d1kvdQ}L96kBxJm}PgXai?N6&i4yiQk*1EDk4)DT-3$#8*bYm3;3(7hOq@xw$!(wzi;c%`5}-(b4T~_g2iVFk~zgtxqH?%>9sZW"
    "@^P!cP?+pCVF;tL-8jAHg}Gfuzf0e|85JRxvh}aaOZK8j@`t99Dy?*OkTjPC1FDyr<-QZu77wBOAa~5ZNd9mivlmY9GZzIFw-G_q"
    "CzPruH^#-9OOKBYtU&lp;up$@Vs>+IWuGzYl%2RoaateN8<?saEt!y&mzO8YA4da%!C!L&0tYF3j2d;9VnA@Dv=pbRCEOj&XTr}K"
    "W?yszSWOvCSmN9g{I}dlKn9(AOwfdDn$3XD6kIhh0B%LDCZ+%P8zRs&kzZ{OW%z$?$1t195aeaZ(p!M{nPgThz_YjoxS5t53*+(6"
    "fJdMpVrqxnkkASlJ~)V-L}%||ZdE0r?2)yNy4q)PgKsVXvMZ<5{9lO7lFSIUB4l0EHxq;zZ_IdO8qRVHw*zOt&zL=9!we8k!ryT^"
    "gh2Z}y*snGQ8x$YHnVN}Iu->-%UqU{_-06k@_RSOtu=F}*Er*IgK^ivxxtXFYe|r`VjBxGfP_s4P@8Ce@}L>!&S`hR-04T$^4u%h"
    "-O;%-8yzbi-RTqHv9OXT_)`_lN&(cGRe)OZWrd^G;+0-6C(D6vfqZV{dEHT%i$aS%XxX0Q_mJ>uu{lo89)|cO#Ufal3`=0NOg0L;"
    "Mxy6pSc7)=R@oIbH=r1A4|>E4gDq}Npe%3TwD*Y15PfM)l+CqtWa8E`1Eu^|G*%vQ{d}lAC(QQ#K{eJ-%s#O}_y_5ZdT6NKEyJ)="
    "*&e_cYV(BX?Bt(i)HkVqYd#=&+Hbt_R1_!K<Z5piJ<8|X8trsUHTnt@+lNubPCAH(h>wk4jGLxZrJ72U1({YpGL$wEzhs?c3Jfy&"
    "Tv2Dl9<unv6VBr-ZW(PM3m7w_I=R#De2^kIKubYr25STQ?C`|VATcM3ANGZ<Q1)8dCm5f5KKJU1nvQC+gVU3pMmQW|g1~gHCCF`7"
    "TXzD@-JK2iVP9Cf8DZAP@Ed?n&_77F4*DmH+c`UwIywTA0H_JjY#{n#|B$6?`B#20z2pP&mEs?~&QBhn5+NB3z=J<;|IFfM%r0fx"
    "xdKx_Gv4p%YFV)O!39BS)UW1`@}4M6Pr3N``d}dz#T>|B^S%PnZKN0sWm8)XHk#MhLgbz!FbK_7qvDCIlhs(`c;Y4{aR(+IV|=2d"
    "g&5Dpgt8(g9LE8c#sYbQjFAsp2ieIHf+Lq(-9z6{7mK?v6XaBme%@#<Wka0Eb`f;EJ1}VZh7`@8kx}KmAcE?*ISHhUGHU5sgKu(U"
    "mR3@}`3t}Y0R4YE9Ov#yzEt}8yu40I-x@d_^<Gw^HF6`VpE?_9!su=Xyp~r~--ub<irAqP&k-08=9P>Hy8oIsu#&KoETTcez1N1D"
    "&Kc_ZVa1HzE?pgUv4)RzYvjqC{LfIpukxYKN*RXFtdp%A+yHfnoH6d>#yUH!fL_4?+}<0N94pwEdCDtXdB33pgS@;RrMyTDAy+RT"
    "u}oequR@XSl}(6s!7g*zMe<vlysiZ|A9;6OT|F+x1cjQqm_N}{pU!1C8H%UK@n|n2=1+(+(kyN%Ee)AzcVT~`7t9N*LmUy-+RjlM"
    "5F?54E#jZSTr6v8&f+DOm5CYTcEn)2SHYY`h)Y068N>itTW38F&JH;*;%;UMvXNkIXN_X%a5jOZ-P#JaX5rts7F=*En#7Ds<uiwu"
    "owtlFFm7;uetuChdF;jo3zmBceFu+U?22Li$E*|y#c(0Q*)3$k1_ibBLdJ3nGg<se@>ZGc(>W2w8fHYrBM3@X9h`&ecZ6j6DkBv}"
    "9FxTss7yH6qSfrF0ZXf=7R=4ICa}k0<2iT8-O7EPu}4h{gSay7#KVN#NCsPAYxCl)bJ@k&oReTp&W3SDgYd=Zq6C=c=i&a1;wLi-"
    "XBW%d<+Pgm4Sd4$@of$aVuQ9MVeRT}3#q+RW8IW8#dVS??kRZ8h9_;ObYEA_#*=Hr2>TWJl@4hsgj3Vr!KXcMe=vW*I>WLD&!+aX"
    "OEzhY(@WMPJ7`UmUMAs=$d$AOZ%+%^GEM^7m4o;5&1e+6zI)-W!gqf7xy$<sLy<YPAgm>lPq>TI!Z&kT@tTL#pTvzprNk0(aDw+l"
    ">EFqh1y1<c1DC@k#a`IO7}SC|o9_34xm}Su(5z(bB0aC1h=o)Gdo6A322_zi<p_{;%WWj(X&LqNiPp}V&f|@pDvTw6o%q;CwTcz}"
    "xRzZyI>fS>3XV`=9PsOt$T^41veb<0Rmg&dYt?{X*dEWuir2yhr|Ae$j=2$gD~n<Q_ovHS#>(uAa6KR>TnbN2JK>S8KWD-fihR|p"
    "Z=U-Vp{}ab<0iI2(XBi~v2yh4tgFpukubnwC%(V8bd*!L2V}Y-jJ4_U1!bh;&L$4km<()z&fZYCUm13Gvf3Z`r&@;6l+PeM4!K&)"
    "L`*w#{kGZflPVqCP|AWRPhi&)y0Q|L1yP1m_WYf!ZP}Z3e!Q}^xQtM4@Y;b_XA7oK5bIn2w>$o%)p{+jwX7&|q4;OQRK{Bho8{i~"
    "LI{4&7z04S9$N@)BEb~m_4T^Ae8khJzbP+Kn+XIz_pKa)kC0Cf!I^BAxiAF6Qx}g#kT@9ZO|^bBB~r(7+$d%eXK1c}{gN#{syhnB"
    "%CL%5KSa~O8(W+4#wv$5mM`7-latzjEnjrYrS^i2l$hmJ=v)7%1rMYOus*%%S>v1Q|CoPs0%M4AiXNe>k6rOpy)1~xCuJ|x<8|(}"
    "^u|tCGw{;RrR&3(f^e{J{a+V6)THLPA>~T}?aZg~9Ix$~e&t~dZi=IKDF@G$eGMv!+uDaR@}%ssDsta=4`n8kCn}yJhk9VWtZUtk"
    "C+KC^Ae-lfsh7_RkslyiNaDS0>(<Nev|c{F{yhf<sR$7uJInb)emgTlEi62F@z^V{ID>V>QY?iOW<{hhF|!v4nVE2HmmkhgP9+d^"
    "w#{H=a5|Os{Mb2T#w>iCo0(bgQ-SULk+nRStG}1kf^6bcTZTeqj=_RpAy@%0fwKR6V~JvdYGRxD&VQ1+a##bCf%T+Nc+^MujX(L<"
    "r2IAVb6!^s#~NM3S~-|%ysi2v;>Ib`i)F*6$SxS)A!E@IOpq0CG<5_XIxEAJ-5#df@2NM-rg!m|Wba)TL<e8&hNd92u*9eXUF}rK"
    "Gm<g20P(ab(u<}j0n=3kwE_6EuX4{*WSurewiy^(fgnEF_1aF-;J6poHF9fiE8^u_**v_J)y;Gvdx3*A%wB|xB49x}4vvFa#usb>"
    "3)73dSZ`d4!*HN4&<ksOn7_zr#us)XY?9FT2fryIRdo7{Tk3Yhyb?00bmsavh($}_p;jXJma>Lr-4HH|(aqgLH@0=+4Jx8^^EA`V"
    "bc}9Lxsq<^Kr+m2*ie$T6N|#lF1nRtX9`=}%CWVD2^W!K{5|43tjTbKvqczHd&Hw;+m3S>#lLJDp()OGCd6HWf;i1_(@{JWM^qkK"
    "%GtO_YeC$A(WEXfjEJe=Vgp5Z>Y~dy$mBV?@+3~Qk4^j|jg*og_IVC1%pO|7S!?4PTGUI}@_Oqyw&RtpKfA}VQxQsA;dbc{tTXVy"
    "T4@2ck)46o2uc&sR+byr+JH7Q#z3fzpw?c!^Y=$UZ3f!XTn$<~z?pI43~^WE4Pjd4Mf&KS)yupbd2>?o%X*>$`|fyDEAMXo$Z-e4"
    "yoJ;z!Zt!ECsti_pTS#+o@(h<h?~K!=VHjR{da_U!yM(eD!vF5h3J;YCo|gvaWY#wBg)CLT8_PZ6OxrpXclWWFB`3|nO4iDM${U7"
    "1|`qvks$<ygj!Wan)4Otp9!Xr4wWP6Gt+5r6t`uR<#xgjJg&0ec=4Pd$l}GReyTByj9$3uWfna@x$Vlsm*I|m{sg=_rs37b-OK!v"
    "s|(LJOch;owH)^u<|xY!=V;&LBOv`DNL;UtGr!hfa;xSvF}5~aZ`puGy+3yX9j1WzVetkUd!ux7V!u+36n%-E&W1{+jjdxarv+7D"
    "!5ktaEUV%)gzx4T1IYry1XxTW)}jc}<2ki-bF_@2k*D~#J-}}zToThiofG(iAFOFb=@p2HZ1|nR_N+|VmW)72hgU3%Vu5gPa1kB@"
    "YLN{ktwZ#vK9`!>TJ0n3Uq*(PL{P;}I1X3j)X)(^m5;3~q%Kqx30pd7AIkaGCmbVE9Nl77^Rt95(oVzXLi<wAFU2^fTzb)KQ+^_`"
    "3FqOo$;^}v>;h9&7?qc;L9#*#lRYjrL|zRwP8mm;<};DQ?MS~Sg{v^x1TP^y=?UbTbPyTxUUS3`H~r{WbN*JzS#2~|U>=e#tl=s;"
    "yfCR14)~C@XKMy_8*3cws5}zgLZu%;OvNs01bZ7TVmbWqkONz|`NIJnl{GxMDOK(74bz6@oY~9k>X@EiR^wz<I^c5v>d)B}3s0;C"
    "D41{@7#VkU#c~Nxnq;bO1Pd)hQSr_i%jsCKpfaxJcsK<g?&R>{X6h}RWm5UaI8sf|fhcoi^`FV&Ht=eg=t#m9$kvCkB7AMId-xVE"
    "2gp=pwWCaAA%Umj<5_bCfBxZP7Pl$W3))Oq`awzvhfvY35-jg?=8g?$skqW7ejr!)JdE)7<wn^hCm~h)EXSVDdlMN#jf(6_!SY!U"
    "mT$pQS|EvCrqi+_{nuHHLv3F&@?%uO%#EQ6;{jacoy``4^<-fkE%>#{%f5PQ*rYPGz;9-b`6GzL$SS#N)?oU|2<TpCiq91k+t`?6"
    "gk-;<2f5P>WHWKopyh;iJHPNF>Vlkk=xwsz){-@8hljjA9PsZF(op8g=c3^%EWCnUul4skiqNo(%4S3?d(U!WSC*-E<!>BhW-fIS"
    "=+3pzFHhcsXZEQA*m|tjT*S)0#V58xM#9m+7!gm~g2kUum2~xDBjOa{xL1h61)W=DVlCBVU7Bi`tXM0u`Eq>_+!uWgC1Mv;u_AoM"
    "V$|n@Sa&J_g2SBXuO9X8-_nwnyE(*jl0&@H7i6xHi+m+7v}M!?oqdEZ?1PMifGmkz$g;kA0}AJH><X<Yna@ck*>7Wu*S4G3dgzIu"
    "`Q$ffyn7p%9+){b)$du|PIs|`LSq-CdPnHtDy{Id>x@2aARP0-F<hQmT?HC?C%O{Q9!#nWXCHr5%{p7t0g@FbTRu1&g+C@$B$ssw"
    "^kv_VQ#%<xN!DnOs7VdflFH&MDIP+OM;TH{0%ryZ2F1}qp)7&qU`F~Ujxfi$LAX|iZE$+3qrF;h$jXGA#YZn1<0(y&qyK6e<zrt*"
    "?8CQFe7gkSK8w2;n#ttE*<v6ZMYbp>&X!2lFs?S!AN~cE|5CFYoZc>Di*ZLo8TwCsgkx}C-92hjs+m(SWy$Ron4fitu);60F6?`J"
    "OrN$(STDlyARG(9j|7rhPvf?ZM&$vut^f0vBn7UA;q?#qJN~GygGXv(%c&fcT#UH~G3%@&ly5a<S|wvrjOsbjHHlZ2zO`<fnz&Ev"
    "7?(0lE(Q@7EbG_eKf%-nmS#*hH-@zCaU4S#4LG-xSlEmjMtn*gC?S7FhVk<d+f_$UYUW5TWe&2<@w5q2u@|ztrsKFz`Y`Pz`IYM;"
    "m{E2uh^4-lgz#D+vwVf`0gf%5%=*4dLe7KOWMYe9SZNA{Bug_j(ocM`IA~@y5^j&N{fVt|YK_EBtP%TKi(l*UE3Sl{c<915<tfiE"
    "LnTTd9l?mCF^M2BaQiCtj7YN|vMZfq51f;AiTI#U^3C*iI36kqdz!$9DFdzfb^0&Zq_|{hMfYooxs=4l!nxO(*lao@;!MCS1T+nq"
    "&?mYXeRc{}&5VL6OE_`Ze98!1$Nj@T0a>@c=4<O~hT`RSJgU!8<FUW|WBI;b$4-^i=N|q}fsYVzeRBx0&edcmYW=Dm-HpnJ)AFHz"
    "C-m#Y1{QzD2jOkI$d0S%!CTpe!!k&1IFnQ3k}pNL=Ui+Wb&(kG6*Yt98)WkOpj_M{qwxVUWd6adO*)Z|b2j4UUO<TO{{YRrRyRt5"
    "nof*MfyNKv@n{f6on6=hmIfFRb2cKSXpz~zZ$E-`<58IU5hC7K%HbkZiz-+W%80X!Jb#w$O+hk|Caf&BAL8jHY2+<Wqjoea9hHD{"
    "1THvjw0znqu{tKK^$K;eO=g=h!sj|Vuo?siL>8W~1VM815mfmM<T@_@UcUC<TDr4R13%Sd)1*=72mxPVt8Ds~5leV-c?2mI7ug^c"
    "hLA`3k#x11F|S;b7ZC<L2ev@v^J&<mIiDhRzRItw$eeVdz&t&FhCkz3Hc;J2P}uPdP$29=+}^nOGZ!I|tNdb^%`<!0-8P{jEa=-O"
    "l-h-qg?l_2kmUNIf>^r)q%g<U*(0cD(ASS2JmWk<FTbJy2#U)nd>@$ZQ<GIqXiNm;Z<=HZj09PV{k;ETR88iF^wOP+cIL=fWBzqq"
    "W04I<R#PuXOF+66a((z%4a%nQBL)^*V4QZMs9D9hN!uFze2rEhdK@1e^@~BX*HrZ*abj8CpQfla3mBKeTa&h#WjfA+eZs#0{S^EO"
    "kY2~0B|WgbC^6^X;rUD9v#4KJ$-h4=b5xg;*i}Xr`sz%C^LpYp`)7Q6atOvJYkKLW7MgKOH%8FQ7(wyCcOVqKOH<@ovYoNgU_h*y"
    "3Q{#<yDpx<*xHD5&L9^X3zBW~h<~PsN_vpE@_GTa$DHF!QuSV;4N2ZRsFP&6ek$suoaGgppe)Sj_F=Mso@k%~EvqLd!(a{;9tAgu"
    ")$v@Jk-|ube1|H2??F{7Iw4M?PS*vU<ZZ$a^B_0OILQn=+L;W{XJ%N-{!Wch$W)v~AV%uB<pfs^lWv7^sDfi<1Pu%bqG8*JWyOq8"
    "5)y2$EesB1%ap4Y%0ldhJCF!s%%y;DCtMtN5x?+yCmh}!<RDB@a|ErdLJl9iCwz3pA~+9Vq-=RPEWXRuB6P7b8*6LbzF-X(K8U0T"
    "qLw+LY2tD^iH;ynFDDG^=Y+*<8G8KEnWwx5QhbWoG!pFoDbVEfy5xfLpe^W>r`TdPzb!aLYH-P7{BG~R&PR_BAhNaB^2TYu!NJ<Q"
    "*!Q#eK+RIbs&JLKU5$}psl{hy+;bShR_}a}rv5VB)-25`gqtPUQ)UVOyLygg0s9w{5M9})X17+G04gNFo!IE7GXBMSAbBhZXC{*e"
    "qUcw!vjY`4lVuT9!ft1D6uKUan37-Yc%uUfj(_o&!U*E2w{?&|Ft&=8C6gT;WH(Y7LF0~N9UPhrmulg3Znst#Nuj}>UjBs25Nq}v"
    "X0mX|V3d8Y^aFo2@cM2`yMy>WQbR?N1Uv`***rNLMYk`b69PO1>@PnG!n5G;;dBn4peHtHTa-mnML)%XqJ^Kcq;1qZJy{e_Poo^a"
    "+-IPgT1;yVzDk(`Lm?AR$0LC+BhF(m%=Z%sZ0aEaA5=$N$50z<0)krn=L9x)qs^?OQj-Z@F>I6VEWUgHUGF-N6*i0aS;D`hVq1Gi"
    ")+foXj>1~kF-F>)C*8|Zj|hJAFKVy2mTWJ@z4AnE0_o>|vKY-`oq1`{bS|SlJz=gmlYu_Pl|MIIdR*vY*3UJHQDe;9J&SE8$ij}N"
    "M}AUlwqAcp$TT+JM~c_lUxeS?F%Ya5$&SY^i;xmD#=*E^imKeM5!iOc+r)4XFev&YLuY$M$)wMeOg4f8U5uLM_s|kMHOi4|%E<wA"
    "$1Sj}Ubc6lp#eF@pu75Bjhg6bSB42lQ_b<6A%m$INhNn2&i6qf^*S8`^-ex810jn}$;9u=r=k|}+2kph1g1PB+siKxVhVURG3g?*"
    "57%)5yEOZz48=(D8R3-7UUDW&I1^S+-uDtC#KkVJRo)4a3mUN;erLiYl|)ds3_Afve`G>UD8`3K6I#RSOV6J&l$ZW8nZ2~uEfJm+"
    "V}<Yk-xwxjX@&_NvR+|JIO(;4f@CeQ#y5q*VkWl*^Ux?^`Qyvc1FO$811abr^d3c8dD0NBBjfcNGT5svb#7&;yGW6np#42Uo<U*q"
    "TQE;OySE>en%F-Y7O1IcnGpnW?u_2DXn~Md3UZa4RN6HsEWFuF)~#@bk3ist1i-;|Yhn50bB?p>T;fIR<hdc7UQ%x&ltfXd;-h7-"
    "FTL<48HaR$u?eQpr=8}5Av3N(YhamFi$SqbV62w((&ln68|M*~N1A3xd%w1i@jbxJwOY>x1w0)16uYYYsUxIG#gPC}Db!qE@e(Rr"
    "Svc1fS2eRw(8XVLgDr5VTI<}b`8*_GOr$<F2XnCOr=yeexA8<b@+`7Bh^KIu0+Xs{F%$P^5NUtb@~cg+m}E$XFS$xyT%(Ks$TOru"
    "ah)#B+aCS99o5PZ9%rpIdD_M6C)xCx{<cXXYWgqg$H-gu3n}|cw3~^Oq=5YbA>m*HRZOf;g>i9?g@-W(Tz0E{%$?i&E-C->lBh12"
    "%!488Ah2Mv=sW-UC(bT>*8KT7vsY~seY&7oe2L{L+5*|mS8Xt2c|JH_V*|l@MjVDtd=#Ps;<_l=oF?N@tbyLvmjQOwf~|F}Y0vi1"
    "?e<1-`%|y#!jnq5sDu{-mRUoU-c|#6dChG~&0Xe;;w$W-$E}e8FijV1up!tIA@26>a``_QV3l>jh8f!E(q-3tcIh&0h^fIw^4%H{"
    "^(3}iyCKRp`>Xb_&6bND)NnptdXbh%F(8&M)BQM_7fB>aSqezM@#~|G<52}As!*)^ZM;%S&YEMpxELo9fr!~>W5lg4q~B1V0k4*p"
    "zIexrcdRHKpl{`TL$DDstMdPheY#*14Z&`B&$|KMkmCK|l|#B<lMTUEyytxj_F3Nd-ch<s7c6K927fevW_@Gc8((z68@gcA4Z&{t"
    "HUtyjhdaEhN?+3jn`H>*d~k)hW!H;~OBWB=rVBR55NzGQePbaiFuudBZ?}*k*!iz-D82FV@$bK|Xtus=*BOFMdhN~9H}9DAj(6n>"
    "ee>SHd)h>@0x4iYEkjX1D{kTe%t`<o1~AoJsxML4IOO`tSIIZ9B~xbKbm5kzH1AEQd4E;8jO(i0ZTzk<Bz8TeGmu@b?-uUPv<{bF"
    "6#i;wyNgr54n+7mU{fZw7gntD+I>QNSl>_M%U*4a-~08!@Us1%5h9uCiDmj6?&tCko`Z$45ubxt0k)i=!xcMkO~do%c3t4olzTOi"
    "6}xxIT7RBBmgfxTtqJEz4JB)$-KXhVL*mxWu_@qPLmF38;1uijXLW(2`ot|P@ioCbu_+H)^WeKYp{axzUS0V0Df<a5Oh!rReGNjM"
    "Bz45{;Pj5wx{w>vLN09p3>nQseRf^QjfMhSHa|B7L{{3T#D7eI?bhx3!57mnrC8u;KS&MkP#*kM>R5+2YwLwEUHDCgJ)&?)Q_d+("
    "IYaa<yxGv<=5}bt|Cx=e^n1isW7fexN)5L{UO7nZEs$qBXl-@t$9LS=0wIaD0MO;!jy1ZF+YDPuNyzib`H9)Fu}!ODqu;qPHoDLr"
    "yWKwU6J3<;hDIy7XxoUI@R04{A%kK=EDg7VeiPhj2yELByB0RDfwk;21vaxsUEqYV*lSN~cqz~EXvcfTj@xAzJjP_p6JYtPF8pp|"
    "nb}}7*XCIhc@^F~XSC!BeW&cz7sC|D7_rJ0_7=Pk=hgb%)(sI|$QpgJj49vT`JA^U6Iy_O%t!QP-e)Ys)NOeX=ARrnY~3Ez1>SE6"
    "T;Y8z#}{@+L*{?V=*Rp4eac@LI<dl+xIO2zrg^U0UWi!#G&?Ld=lCJv)JLf`q+jsJd$vD$;d>MyTL(rK*;;ggzcrRTvda~Xn2vZ+"
    "L+d4wzVPY-e{bl-8`nKzYJ~l8H{=8-b{l(#4IzaX+~&1eO}>b6|8L+05LN$0rT|JA?dAG8(vn)!C0x^g1!-hN2cK;wMTTsfxDPh`"
    "X7`$RbV0fdeg6{JqOj&kTeNXij^!O)-)rguy7Wfg_XNBM<8Rf4GHId)ElDT@v0;3L{oaNRxzg??U0_>!l9LiIZhQIO^OxvCsR!@6"
    "rDfm)iD$+pZnEj7sdk8NqFKUr!+;0GNq>8>bk6%lN1k=x{+KRoR(dI)LSx*Uwpw0mSe$GBOkc`uEq^P~tYW|^m>EG9Uu=m#t!r-W"
    "NZK^X&O1(EW$nc%wi>oAH39$M=+vzM+F7%)AdAni?2vEXZr|6e3q07+5Msdolr{bv_OaLKf(_Fole|@}0nf&*cUxYsZCad{G5oXU"
    "R$bVUTK;MeI5zgw2EO#3I{$Sf^v-`>7ix63+F+=RtxwuwjjMBPdm^imYt#iE*G<NU{l&NwX%8DDY^01YL!H4Q-8|DyFLgzD==p1e"
    "Yhax|lwWHjjT&09`t{TIm+HdgYhkp>Gr+!&_2vbBU8sraO|#_|+osypQ_SBV)P<XzUak)YTt3(xvxIe_g4$6G4`m6sKFFRp=klqZ"
    "#Zmj%kS^r(^z@!t=#JVCKKHpU)GRHO+SIO{{ilp}$E;zqyi(uJbJEjW-ROv1n7MPkE>x)7Aje7ObVLpgvc^5~LA!n#P>-fWg&Y$D"
    "wt31wU8oz<le-BT+`iQwx#1>#>2A_mSt2nyE8XqcHhZMoLZ%%N=_rTs53Uk#hiig%Soec2<g)aTI|p3O+GX;t$-A7oomxA7;UOhr"
    "OP)P5H137TkDT=BuYaoxd8gKQDZ;5VG-1Q_GyP`vnXq9wd(?%G^cen<f6NGO9~1n-e98XjyNAC&eSw>G{Yv9%t{n}ibhRnq7Q)b%"
    "@rCR%YlA-M+HPwhwt{EMUn(|SxB*J}e_hz9mOJkODPSIH$a%dXXJijRd^BRIVVCYfH)wSiRka+pd9j_Vd$5g~EJzDx3pniM<>gUh"
    "wPWe6lYLT6TI*~|4|bLmP7Ag<eSD0YamSmGws~s8X<f+KPt07}L&$h~Yny{xwphcKkU41bi~99xThC!FVUyny-m=B4qlq*Lux>3Y"
    "xwNHw-a9oxw4jL4O=noc`b9aBUJu8UbA;c8eiynxw3q8b?$XlID62a+)c)Ci>Qn1oGj4d%AP!Sw?bc%P@nd70b`XV;NkVDRh1{!^"
    "L><5mOGxzc|GIEBJ){U`^dNwW&H5DgrKhN-XVK5F{pnK&`kJ4PN<qutqtm(-@{1mV_JbScVqll6Ds`-|CY#d*U524xB)fcBo=VlB"
    "m#o?Kk~N1aS<{xujNmseIR@~p$FGa;O6`<Hc$;U0?!9l_Gm&`w>EGSIG<@Cl`pje=*iO`nInWm(!q(SI?;YAD+mk-qJK+bP*!o+D"
    "=woE@xyX}u1WvPVftlbLbV`g}hI_%f<<ci3AUxa90Cq3CTnbM{bg{E}XIYg&Gf?~>2G;i)z;rYUwy(}@DX<-h7eZOcvH7J|U9^FQ"
    "n&(1|!#KPgT>fUF%3!EoLe%A-0(Zh%_BRDwej%z0tVrS1z@DY>wLN;5we~JY^y{ViREHVb^VF}i_U@Xz_u{iof%GDbOfBXT$q?>C"
    "*X6Uncon}~VF>I?t)(beGv6iDF4O-$I`unB<;)M&bdNtSCAGu&(lzE9-LHyd&Z<i0SRKIum%zgiGllH3L!Xl0P)ElWb8X8*?o~B^"
    "f5`nnZHr@zK5)Jvu<)5s5kv!Ve#!3i=>ktQ1itKLlZ>IP3F%$&wakj7zE36_0$;Vm)T;#wy^~)B_k-~LikD?w;GiKe<ar%U<|6MS"
    "O-pmnOdf+=uP*R(L*Rns;Hh#xh^yWM_v5gC#Z&r}XBh%p-^p)0?ICa+`gEh~`Px19jrx@57y=h1pFd?eqFzVfJ(vv6kiO|chQI?i"
    "_O1O_LC!^g|9GRTJh5lwT7Amb83K=d(vkRXtNXsc9|F$<Ld%VB=~KSJAhz@Pz5)2gqwk8FQhOc-v3vaAg7}?dzJ7j&jpJ8(R(ess"
    "Mh13e-@A{$WjwH1p;9wu?|79UfnH6U7Ap+N&XPggAcN^3yUvmgf$ubq0va+!eliEU2`mYH;7ID+Q>1gxVWp3ukC9ETUJu>(TrBa|"
    "GZxOy7_)N4a}5t)c5TJ2KnHl`E4%f|{rW}88W;!#j8a*{CffteVD=pWd+A5$UEW^~MG0NBQqDQ4qQ-%Rdp?5>S53w}-$U0!;fzRu"
    "zr)m0xO=yudTV(!HMf4!+pEw19)=Y9$OxX@ghS9*e0#NiO^>E!^+)J1w`4>zq8;#Wx``~SHw{^>H)K_~do^@GFeBoJt~HPm@v*0i"
    "3U{y75B?1X@loOK@{EX$MakG5!)pWzcj@!kXk5`>S{?R8AdDU_OS}L@z6-t?6misu@2t^J^_U@A;d@iQ&4{=X^tXFmLj8{Kb<s8%"
    "N!3r?arOU{Pjvw|8wQbB9kew-8Q{fauUXZt4qMX-<Gv>&vK%r>Ly%Ed0~z;sveqgK7QXM&?@DoF^Ac1#=?G}IX@=(Arr$p8fzt|W"
    "p)%@f6{>^wy|$vDy=X*U(C+z+UF@}a!8zwdD)g<k-7r!M6aAyEcC+7JHpFjt{nc+5kNNFvs?6~@^uuSTp?=c#C*_=wBT?kFG?jSG"
    "Erskph&|(bU9^O8DC~JZBk~XYeDEo&UD{CC#j~+1*$h5GHZ{`rtujXkJo7zW^xekF?fx^%qe#w(JOdefn;_%fcJ^E$7rvMCsxI1I"
    "Ln$4rqO&1X@F>`lQLr{Hfri<uLb~uZhF;rVRsNv0(So*X)<#fnQdL-Avwg;%ey@L|1LkK$EI#G-7kF6Q`@BBRenWN2qSlxvW|I-n"
    "N^GA1@P{bSO5^eBqkUnZuS#Mdyyb~`<e0soC>%4j?EE$eKR$3wh6?#Givh*@*tLdCFK@XZXllI<;1vb&rMwBu!7tz%Z>4@*eQStT"
    "^v!^%y~&A&9ON{EKsxcS<aK>+-y53c{L(JbTjE0{Kj%S0PdE%yOEy2GA5@18-31S@LV@{GuS1BQ3$e7Vqk-okst(=E0kUY@u_LYv"
    ")RH<<MM0XYK)w=spw2o{Bsd;Ox%)pYL)+zLHzwMyEzvhem!XUmfLQQFcSVZK4MnELB1`S%Yg62pLz8!^Ni*u+xutKdcPm(HVZe4>"
    "^);cVz6Bf&U~O<d)lg(@c-q=fVr>}sa<eXqEj{%CFWEk6e5EwI1_o}|RZx?Enlw_`<9svk?6PQ{7yp-pbzx;KS)0PCX90}b)4JBP"
    "^w7JPF&3($c<5iZZ_>rcN-sNG;R|FaxI0#GdISHIT-KzEk`jn&ePfXhvYoDAa8tqQy2Vr{5p|>_qFFEs5D5Hp_(1u;XMk?W&}5>9"
    "60y(FR}0RAg0JL)3!^1hwdkS@P8T<o^=>SrPno_`hiOVxyxDDmz9n~W{->#FoikoAtab-|DY>lqOMM57)C#0gMI|R}9G{_M*@ztQ"
    "RNtC^J?(y?=3fK#B&jAY<rOv2pu8(wWZ}cHp=fQWh_sD$QO0!xx|Rs&8o;?l8D@90VYa0KO#&SH!8Sg9uoc~WPRBX9ez65rb#+1g"
    "-8gEJdS13^OJ+f<ue|g*UATOM^o)%Gx3}bBJ|s_mO&4-vdh1m<Yl`g3=d70x>H<$rZ@uc%-fy1n-heic2lXWlYElBTBIeHegDk#V"
    "&}T{5bJIV)ww9wH);y?>F+Dx;vPGf2sAm0S%@YN>#X=LWnw73$#75<q-?q$mZKiSvb|}{`@S2cS*TSVgig`gsBDJ1cspkMRNvlbr"
    "{7eDayw4tUMQ-srqK=q7ChgOOPKjIXs?7gV^`9=-4e5zq<99~vap^lp)ERX~uF)|Kn$VRCqtQc$YjGqNpB*tSuA1OgM|2H%^3sNr"
    "3c>VuuiXppW|ky%YqlnS)rGGb^K9!qw*6AYqf#@wSUdFTujsa3VfZY^YN1(nbV{%7yKu35ODr=db9+n|<4&#HwT(?&`5?MT3D4cI"
    "J`}DIFUC7Qiz`>^^NRe3m|NZth1Vu7p1XN-PciRL7upSfWXb8nA4%ViG%2mh7$Fn;Fv5~7{&yU|%!S4JT}~6#>RMnx=Ud6Eidv&p"
    "SHbeAm0xr*qTR%TD6q94*VnBS>kXw~?3oGtj;n)k2-wv`=)t=18?-YcDP>LRbne*ELk%}-nxR@)N1&GzF=OLB$_O1g8LqZIo97-J"
    "6iN%YDLtSk^u)OI6gQ_2H0#)z&(&Nz#ouEIwx)-lG9~!_3s;Woxy14GZh;1H!OkyU&B<inJcun|(Z|?!;uvm0t{L#*UmyV)`WV~O"
    "*V+qX6%7~03}xAw5|%3<eh!bnT&ksuE?gqLj+X7eZ8lZhXKsYDN1?@R>Nb^jY3XW&>FR%!oZ4!No&Usprr4P8-m`tY@ZRszH6hgm"
    "c54YpiUmsskn`mO$t2J>UEsal4hJQI1dYR@5CN{yMHjfHhm=X{liW<=H(lU;J*2E9YIy;i`oQ~pn4hNb;t%8SEZnjqKFnChFM0?s"
    "#iSSECK*gGGBPICeLmNwhhNA-Jpo{@k)Dv*cYS!LUNX!oo01GWxnx+kpl3wgVQ0|cw=o9X9dSo=iMUcU0n$s^Vl-i%7kzr?`_8_8"
    "m)-l!E6)vg!Ik|%7e(e#97Mrc0)rp|jt?S>BcWSjFsREXRMo<LP0@QA7Jm@b%Zi;`R_s*rat214U-sI4uxo=91=m#(wgSw4jle!f"
    "40wT2CVii)1xx6T3qgnrAB1$tWOFjirtr*z;qCVr=j4ij)XGNOptgaZxYvIDmZ`~A=gsqZn&8eS@A_01eV{?#GRNECNE@L}ReJ1D"
    "+As^2+G07rA}C@1iy+5mi@{P|@WF=QOW|anJz;JzHJO^s4fe#zzNPxqhZ&k(*yX)>dyV~=pIzB^=%GM5S+a>_aT9@k=6tmqznp6b"
    ">`N{4HeBX!>GiEU+ouaKnwM8n0Ff<a&4v_o(qv3Qnv!);_v?6Ny-G=wv)E)2VlWdGz2k5tqBzI(>G=&cw(a!hj);}m8p`OyzOYBz"
    "PFWWv-w*}1kVBUrx_xZN!n!CE4N=bD=nJ?K;H&{p1nvaWyKrW}SC(whMVV}fGU<2zfIAL@BGQLmblhTXj5um<->7fAps`?{D6ET0"
    "4@DiG=xu|d2a+xL#uL>=nQn-ZmyC`ZC65Id{<I%+u{E$<7In*ImLZCHPc+9LE@6cIGocFBVwR@da~rHXgSsel3{i@bO$$aP5XIgt"
    "vvmUAK-~y?RNpTlLlo!MU{Sx?g7f39Kln>*wa-`@83#IGt3H?O3{eJb^_Dr}udsf!HV)j`2=>}5T+yqy=ySOtwOipyy~7=Lqqz*b"
    ">H^)AqLeU@hX)!IcEoMrar)H4#;G6_i{-v4K44e&z577ciKP+2C1cKB6v6Uq_mC?L$^P04;%Yw#yM@*MUwaLK?=&>RWl#GqW+Uyw"
    "xY*_8wg9HD@uQ0p;ro(9*)q=o%Z4Yt*e4&`SUp#I;Ev|2C)sB-thg~ZyXMiW3tSIJ2A#F_PpDVb7hutbus*T-^_s1=fS0gH=ClAj"
    "dV~=eUx7JP=694=#vI^ocuF4Gp^I9o7tC1$g9{J+L-r&JL!LyL*K_DEUQfbP<4L$0*ga8rXs5B}YYjOITg&6F8i*izFv86s5>-J2"
    "WY<AhB5W+zZ&^`;NU-pS&solcSZ=mvPr}m1{#rc=EBo%MDLk}AHsrkCDEB_JF?bk8dlJ2%?x~<BaT**Zzm|_3FW;hzwjnLr)4szn"
    "-;+28>Nfg3iHntJ=HuO3c%yNj+4$sZ@FAFjSW$x1DGJ)UPC{S^*FmuZY<phz>!QaD(F?!pchq|r3c{X*sU7OdtN0i7jrsW0iq~|}"
    "HyQTu%iEj{ssER^>4I)HZYGt_B8qP66ATr4IpV4sWougD%>RVL!fW7p_ceeYKa#=oucH8m9c`>(+)d`=p*;N_8aKA+KS623)J@<W"
    "@suvwHa!902#hRjhMW$lj#>_Q9aXTs2{yHjEAu)$dxkYZtSrvHimkRL^JfmJT2HfVHw?gQ51K!7bwbQh;*U98wK0cygbn+m8V9&)"
    "uL+7Zx~Mx1^%k~l48dO@FIW(U!<JTXH53J*T54x?aK)uo=>K-NW=o`vq`$(CY`E4G2J!a8-_YpYQ)3)SyLhe+CD$|mbFOXB?<MrL"
    "LD-lTF<m;l^`*z@bLbtJ<=6>0U*ShKnmj)sJ^-6}o|?Rv`FOBG-)?)2TkuQoT@LdKLf}3g7S^?T;qCeG;^cCDjx`4T`8}0;-eVJe"
    "9zlg0{=|x1`bzIJ^b#9l`&cPs`agFK#OzICMEKp?`i+0TA!^yX!e3dd#%wL7kl1OLp{gH1;WiF3V(Ug@eqo?7OBii<LHI{l1PObS"
    "tD!#>+<M^pARK<=@WbFZim)67q1-UK!g^nyOs$~=7j!sYla4StvGO?r{zYgvc=SuQ$`*#N^%s1ni~6l0YEirSJ6oG6A{=wdP_}`C"
    "tGR0V-!1L>T)#IAuQSUJObzDLAZQi>%2s>P?3va1@vd&`+hHR)avr+ogiRq!Fy@3uhQqkDt**Nm-N9m^7+u)A_s_aOEruniz$e9e"
    "<ma4Rl&;%ko$Er3=(^zPnhIyll#O5OLUtJnTj9e)PW-HSx6s#7==-72*FOF!-5@l`(^2T;cI;W$Xs!TDBRD?SktRBMda5<d?dVWU"
    "Xm{*xFFd8aOlU7UrQNx^Qy0sYp22{veH*^7D8I51oPXC5Wjc|%)-0Ai8B20QWv}Ok@PE;>y3lgB;+VM5)i?5$M46-Jtlx#kv(cCQ"
    "<f{DdX6y8`ojSq#|JT`<05(zO|9>;dBr`eMkp<;uJP_oJf+A30v_%UoWf0|9kd8Mf&_NLj!ZIMGY0KK-k``eJcu)|3hC>9GT>_$_"
    "vP(c+*;Uq7bVdKWQtpEI<Nscgrr*37{OxWs^X5(R{k;49zM0Q!8px@nwTK_9zaDhog+U|eQM3?8B3-v0pV|n`j)VK$ppoYWjlPH^"
    "+oq!HZ5+S5vRlDDKsmo4s}}x;j!3EDc*F50)TgBs?4DG}+LDlwc9I6od9Iy0Xl&4V`8*67Tjy>VgnE9YXHSK0-pF{+Xz0-Bgi*Bf"
    "q`kbZX!Sq-*z4S&hc67e?|g@6&h>ogLQ%=Z;kbyTE862lu;{8O6|@R_H!Eb+OXeX(VyzDkb{SPW6>d@a(%wR)p-}muP`Oa}dW4kS"
    "N<5@asoFiMT#s)bwRx>h%AZi*K_>+ec30~0eeQ~IDrH#<V&UxY<$E#>Xn?{k*b{{jb!7*JR(ZF|124JU^<^uuXpZ%XU!OK_d!oGh"
    "KSPqa)|9Ed<6L2{_>q0C-BFxT`BvdQ%DX*v)AwDFl7+s9!;r3Xr%&cJ-xGvcgGR*W`*&S1-Iv}};p-k4alh61c`NpMe*niN5Gs}G"
    "_Q#R%7;7%Q`OuLL^G$DKSmZFQQn35ut!W)P)T={SIL%$;->gO*CsMqN$x7dhJL;+R)V7ICP=pw@aYvDSlj_}@RK0s|NqvyqM60{Q"
    "G%+f~+@~FX6JkP4j1Hrkj}>#~CR*G^;ACssj9+(WG;5zt+nmzGqvk~16)p_wMKa|M8uk`=NMk)RIPc17gqm(ez4_258OwC{PjKgD"
    "os`Ff$zMi2cS<YoPR7Wc-A1ekX5J-<KS^!6ga=+5@%>AN0@WoN{t6iZo0RiSGn(R%EJ!fF_s}vyKjQG{M>tRKq2&Vo4T_5~+V}<Z"
    "+!{g8%lGKRj(d7fdGJmf^g?T!-g?C&-qtJZx;jQppO}9>PPY!7eCz{i83mIMzK`S=Ta(0l`IDlCNMS?7+Yo^}(+&hQ)0Di4X|oY9"
    "ECE_>4Uhm2dp3mW3rZWp#GWp1(b#(k#OFVFP`5^Qb?PPZl&mkix!;D51cAcV^yJKd+(8MLHqx(Hr2{6ZR7Phzw`;7$l7DDPcb_t)"
    "gE}xja+MHmwxR}(i})AS`*I?qT1i(yMXWgopVFO7H-B;b`p;w_lb-$YjZK$Ok_H6aZUcO;5%``=EW{*sicM=JcUrT&$KlFzJq|M="
    "+nr*VN$BT%*}j0@BRCh1a>qSrzLQeyr>T*)b<mrw-9V`%D&M9w|K3PP$FA)NwLj&2Y8+kM@Y`t7T^$@R<kmatJ@a}((Op}YoxLil"
    "MWagxQZDgHM$F_+ijH_uc=O7YC^!r|<U#8aH%Ttn&N%H3IuImwHP0ZPMTe5RRL!?~_Nk3$>E2L}*JH@hG>9_}Arf48@}Uo4Ax!=9"
    "12Ww2o94@xHZ6x^k+WK!A_FmreKH<@GYbN)#wR7KgTQ^xtqKx5miOZY0Uurv@HZ|9q<Wb^%pdWFMZ=?0@(O>%A3@Ie*`ga=<}{;g"
    "zW83eJL0>^T>FO){bI0-Ps&B_rTZIK1$@a>f$L!~2nY907(DGa55S;HlIKbt<Tc2HH!dB#WAg6}@-M<RPb>;1eDr7E;rv*Kz2I9|"
    "FKE>43P66@+O&(OpWjX24+xBkf-@W#9R<I{BR!};u|(iaI_S;r4vRkk;La8i<2>C$@z10h^FJOgjC5G=ui^4=b<j`H!EpZ!{70LL"
    "_91uLGEaqPs-O65%DKOBwZNZD;Fi$GSr;&SDuwbq@-38mlD5xT2YnFaCI<2hv=53=*J<t?cY%D*@u$UTd%SAkZ(KD<<qTIXO{o6X"
    "b44d6S1sGtL4RW5z>_T59x~7m0Nwm&*jLA7`hH;`wW|`sp!EYWzJ74`cY!-`3ZwOd_)Dg1FETEm^#kgHb9l~K^lx(gKx|q+xDEsb"
    "qR@p7Mz%m(x;5N-%KMH$3KM<)pxWW_Q)FmbdE<r38ye=_c%iWOIr0nn9iejA;#>*duSnCw9>U3G2$jpAx~<Xf5Ke>pED$pghQ+`~"
    "Vc-MzRbIJ(Q27ih>kVzNcnX9w&^G4yvj+S*iECKEpL=qRflw+NLa`ot*2Bhnep0<ptS{|%`l~CK>5pPPLfy}xdS0pT@_<4*%{FUv"
    "8ct_}<h<~-`^>mC8bXa>i_nMrGK{C`6y^`%wKtuwy#8Y0T^BQ-Ip_M=M5yr$s_@FCu@AgOUr%+Ll<aCCKn<m-6k<5PGzKLcG=@KL"
    "wkYR(kC~^v$HIj-p0B*-V$lufy}QE*^(c$ltrgyJYHjoLYk$>HbX$Y>iwod7`>0Txhn~ClH!d)^lijADwrTOEBE4;!+%(dlVp5}6"
    "AR^Yg!+mk+^`<GDGyWJjw31=2>iU4bkqa(Ll08?A|Cm-tr#BH0P-?#x4<0*4C6X6w?JQ=z8QthEY47+`^g`}NTVQjTRO-J*8%#>3"
    "=L~c|1wYf8M43FkrE_zHGMX4!xj3c1vwGEhx)qf>M)v~rtNUHQtF7wcivCS}H2Qg_et2BwV`oM=V}GiA1v271K*J=uLqY$IE7C%<"
    "kbUevzFEm0lC<}eswR5Ko!K)2<2IcHFWti=0>i_rgTfUBxshCz@FoZFou^(psQ6E1*7{Fn)ca2jGW?hRsQFKM&ihZfF4F7NOK%uV"
    "qAX^EF?ZJvN-k!0hyur7jBf-H-%ACcLkwJWcaktn+4VMd!(?=|Q-AuB?s~RX^`CNFCKehP_^Q!De<@O@UP|tYjNDnyEOku1w2AKL"
    "Y0^DC{ig)*U)oHrJf*00kaIBk|5F4{u30p$(a7ZQ$RSDe$M^I!{g*b8i<Y>92^VGT^J+E~CcpCz-Lou0Q^AE&Vb~>-3TuP&RPhW<"
    "-u0n`+z8_il%_%he{u=&ZjX$NOPfy0%x`fy<jyNiFO<=zO0FArNm{FjX8{}JH-xCMG}qr!g=^XodAg@Qc^8iJW=nX1mL6Axq;G$c"
    ";AiP3B0v93lYWmujP_?};{Oa&8>Bb4Aa^2ct~E%I$T7>wk@FssEuSHHa)Cok*00;9UI6}z{>K>nvEH{f*ySW_yC@XY`vUdRlMtD="
    "A*0^sxFQp)FOpF|)p)>j1$PTOnS7jZ#<4kgDCRVLMf#l(Idr4p<9;F*&qc!r{svO1dKyy=2;p?u&6b75udjzUWq%#1jYZF11m`7E"
    "76!d_5nPu#kYDt*vcDGQY+i@mh+2x`NAjU-F4KBRFPFZM4<!=GS`_y;k%m+6Z~H&I*NFFZFy{@*`hAi#H_pH7$gu-VT&7;ytkIeo"
    "B(1?YICRY+$$#mJ42N2tC!y(3Oa7|VCp0+z7k7ULnYg%j?c`2Dc(~$lT-gr%$p(O_r>=)VEi_kc*2Zl(E-|KPeDvm}&1Pn;SIQ*g"
    "bh`M;oQ}!{T&_Q5bF+clEPn+qJwV@zOj!;Qi|-VSB6ZX&!Q3wu9E78c8<pR{ROKtlrF+hk2~LNom$bPzslYeTJzc*~5-U1u)7qsk"
    "nX&e~Z%JG5UEmZPhnR5A+2Aytm&6}ED*WiH%p>EXMLk~!C_ELoK%9(_?gf0RqZT_@%LFRxr<+bd&*%{1`%`qk7lm#ZNGyLOC1hEl"
    "3Au1co~n1fjNATiELnTa?%=$zSB8_#BH(FQMm+y1x$RbbpFz3{*Z7~(66XYyKkYZ|sTW|a0d!9u-+72{H}jPO?w`PsaT*2}eZLAf"
    "xc_8I1|1jk+sTwJ3|=3&wZ~wKBhm(ZlC=x3Px#C=@{zl<<C_k(J9g|ak~+)G!3OGF^eXdaf8%<JJE`4k=35gceS4eVpRK%^9z8y4"
    "K*E=qpjT>iO9RSg?Yi_o>Tqq3>%4G!xJHIhzF60H_91^#ODm0D(T5@b8X2zXl`@cnIN|vM4Fpr`D>$LJlZpMv_Q2fV)eq7RdCvIj"
    "=LHYB&im`dAHE7Av|#m3{DW3_OKs&wllWGsf$;xOjZZDM@TpY0j{j2nLGEA*KkFS#$3=)6h411hHLbaLle6ab0Kf9?K2y~3?7WU="
    "+Z{A}NHF}$x7{B9Qx#NXZCZ!0&8^WZGJ(68*wy*+n?_Ib@7zUyeNXccy%g<Bi(X4co$Dm|rqD-Ki_D(MZ_!>P-?R?nZ(4_G4|$Ti"
    "j;_O;fy$uJWSr*KI{t(vHfS-%5?FfiuIsrp%w0MPJ-<A~UF;byihhOBH(3K)Wb{n?&Wj@X&Z*}r6M5&&ZeR3H!wb=#=8wXep5~uD"
    "$SB%(vLBijrB-Lqu$W-Ei-Fo?LXwO7a`!U`5@d=BRch`w$Ru)JuM6ZL7BZVa^1ag%gO68(cfNI9@YN63*WPqNJT+YZgX{7e!Qnd4"
    "-9jt3;Od4}Y`n=?@{N=~bnY9ZJn!+G@saXODv_^V`0H1R4Knut3_$bQ)WQua*~4F}%lvK$-76-34F42+sH8o3O64=Vt`@_}yuZMd"
    "vs%Wz8_|pit>1W(>o*yqS@d}alYTS9-it^!*P7Io5C7~spAj3b{fk}(8UKPmzwkAJ<Xe+^kMZ0f<9UB=n7^peZ9U3x*wxemojbWe"
    "*Jh6nZAYH>s*%9npE|?5>Web>Q)Z0JC#o>;eyd0G_I~EOpmRUR_YWHwt?=Qvj7d|YQu#J-hO2vqm-y;Qz*HKrRg~^E7=}%_D@ZNv"
    "pxh|m6IS-f&P#L;sGbqy&0R4hucdOsmmH|Jh2P7=W&Si2%HA0N9eoF|klqfL$sY*$Xlhy0-&l*<kZvOVK=Ko<KII!Qk1k{vNzU`&"
    "+ebVplF02m$k%b4CZ{r%PwvRj?7{v1w$1)v*!Cc3)h9KS_I$W+koHKSN;e|T|10n&Ri_1}XV1HG2?3{Dfp3OabqKHXo;JCkgMCjf"
    "g}+0>be+U4O4HhpFA2P!-(+M4mB1%t6l?~@o*pEf&iul3oz%cr>vq=qU&8P?X{^<W(dw9xM)KFGw`^T@Psh#%=b5$xpro_m^pIah"
    "$@H(d406W!C1(aLzPY1(YQJY%=7&%spQ-b-95m!LTW1zBT@RVNh#Oqml2M|xNxw?3omv{g%C@eQP!pznbxfjLadwR>+ol{lhK7b{"
    "g(#J9!pYwc`rpw-|2vwP?thJj0DB;K`Z^J1&GGt@YK^qeEw_fwC-sG44@z{u(*X}kK52+eq^g=YRT@d<+}VCQxUmslouYzH3H!5K"
    "5aDA;-hv8S*Fhc2d}^lYkJ-w<VwLwrJ*QmJTO?cg8f%eun$NcPn1y+Jdz2oBs|IYd71(3Zao@ZD5cDIXMdj+iNZKHTiw{Do0cOJH"
    "gCF&(?nO5z-9)$RpbLf%&`szNcKiQ<4N?1T)i=Iz@NdKd)fl@oZK*%53G4pNyi47`v4n7U>RlWzxm|?cAMr(f(S(U4qt--ly#9_a"
    "CS;nh_Cslq4wZkEGQ%L&ity4V1l*tUA~o9xUEFz2IIA8X`LVYijysE<rRLDB^{xib^3i90fhE1s%>yYn`6Rh~d&+D~H*JXP*NU!O"
    "X=t>wSi2>qnc&<MgdD&Jg2e2+14n|Do3y-@SFW6Iw6osXEh?pZM7^GgAxG1m97(Djhmzs7L>my72~+=dOnN!djHG+^r5&=h1dA2^"
    "eQ<wG<}#Gmdod}pt*=d+m!wvi5c2Ux(e*&z2qhPCM}BlCkd*cNzU6tM9XHVqA8}N)a1&)vQcb$ebmEPgq*NL=5vjy(59s<+74kH7"
    "_Qo6UfDt+tPU9vbGXYQ?FPYOH;CFz#0o?o4vDdw%gNhN&8J>f&VGo2CWW(4nX~F3R9@mZygC1Vs42}&WSWD(Lc29)_(di)00>_%W"
    "KPhQ9R#bW@T|*D52$LiO_aq<p@GNc82PP$CW+{nN!=nUcxuA@KFo&IDnTYO#ut&{xnYkV{d>?kPGn0Cf;aX)5+2|0`%6?L~oAos("
    "59IEoo3qR5l1XOp#L5nr?HnUKjQ(Xwh~is6qyG^(I7K_|MgL{tLP5DO)e#=h?)E@hJ}XSL#1(Eevdq_7UcbzDtr`(mVBs7_m<u~L"
    "14QY<5jC#;3l`30gvYMn<5IllFu;I{O;|Xe5gzg)748c|$l#>~Y?)Y!g;hovazQlReVx6`cm5D`n$Q;u-_Ho=ZE#6&7jR`p+~u)p"
    "E{|b^g>sjnE(9?Ye%^bNwq6Kf;qi>{lW%k+Y1@%*tYE-Mx-~Bn))?W|rEWEPZ)?X!eVMOSa7&jommg(>yQ~o9$a<f1!(Q<7j>wqx"
    "SU8P*h|3mki5JFOu*l@5qCiD_36Xwaj>J+rTWEQ;k4)col8G%XGSiv2vvWh_|G1G}Jc}6@2Lp6cz^!&t1~Za#nAdhEzD#m)hDVLl"
    "=?0OY!RVbJw^(;+aF6JkCFHc|Bs~34jxfz!aNGT}-j?Z$W{#>E5`r(pt&N)u7{`&eX)nNN4MubYA#@mYL7fGO#jYeK#E={ml$ilI"
    "9N;1u)H0JC1tHv`EoS8Ts#m%KKZ9;?1~X`H!t+(HB6*VuQ$g7}i1CpCWIzn|#xKrrL1+n1ujOo*LPh}O00$Z6K+FIH3qlbjU&X#t"
    "8!}=X5j+tgMhptlTJqIQfcUBvWHcQlVW)$z8L+rn#2MzRUc{I%8;RiSQjFIFFd9yj$1miL{zx#-c5Xzy!gO2(N-O~MC{U2wHB8|U"
    "_NF$`Gpcd!Zngws1H^8JKqr9jBM|Uv5Nj_NDC2SNM%a{8s4fy6YI;g;XS%uJLGG;2^u#<-axT0(=IN`)JOMS9cb)4S1l!33ZMd2z"
    "Ee72)gS5v{-Qy|+-Dl)UopGA(W-#v15@(o;lt6&w!(MWsckZgRf)Qmix?GM83Gl{=bpfzs^nR?+a%ao-9)w8!=s_Qc#7TX?QYmzr"
    "bIwS{3sOK-102c18YF*^370s#g(eM9;K3+}kH7;%%W$}2jN>(bU7@b$>GNBShw~_w|CC9n3BkN;qM)}0kAqzNq(zQ7G}i_LV~#SI"
    "-^l%CA|+@VbR{kLHidGXF^%|_iK%X5-pj8`(Dk;k07ihTYXQq1e@t?fw$&gbNaoE3AH>jF#=8N=2GVB({9Xc{OuIq`ObbZklIo5m"
    "<{JhxFPJC2<(9da4s`2<{_(jk{5H*>6HL+#sR&Dc8O8z}29FNyAh<ZKIRBIF(p54;;%{?Fn(np?Ytre?#U$Oi5L$?2ST>-c3FbxC"
    "sRrhS`dhZbV?*9r_t>N|By^bx+^cl=pGhGyLV3)4vl<<;2)T%O&r^=JE?wwY4-26+3Ls)WZyG>k0Yq9a78KIS3c*O%IVcwp`FYCS"
    "R?D8hrMhGxbbT7h`K^=)LO3!^i})Zi40T}^?jQQPGskU=Jm%+iX@i0Lc<(fKPN{(q&8<N$1=8ycDRb$Odws+x?~a4qk_igw@<|i;"
    "Ye%@XBRm<^Vk;9mm2E~J5p+c$@eMn|eNkhKn9x&UDF&wjceeS}BFKt57wJ#6$FaT18kR{8vsL^^3rpuTl^a!<G%I^)@=bc=v3q^)"
    "`^lwzKtG%)-K<nDWmid$pjEV0Daq*d-p;{DD?9>3)aZ@c-)7|@UW<(KcGM!jF6A{S$K@EYqc>$HIBKE`eO@{8ypP)vC6h4j2ts6~"
    "v6{#EBFmQR_qz0Q?5+*J&k$o7bTwgpF&b<jj`YMRi^~=}it8V9s}DH0BC%X+3cQ#_qvaz;w<$QW@~xt~yuD1_-vVaS2T75r%4C^4"
    "yV*wY-e5*FUtUKD<w;I0jOFjQIz6R}R3kYfFi~AG5Qk!nH6K=aZwqT=%sz>}`Q98#)AC`wHNA@8b3{d@t7B6L$=R^_z;>tM)IDk&"
    "*`+%T$9^Pj!|HQi;|Gb^u==!CoCar-`tu5BI*m4H%897d8(Dq4W0aZv^Gp+I;q)O%;4SCEYHM(QkYLRizX>PVbgTU9-dkguxWu_e"
    "Cu5~Gy5|UXpXKx+Mc2EKB(3-^_jIJ|y^tS-)?675`J6PJW`aPobb&(yeMHr?oWbB4u~NTF1&#cOJu<EeQxD9~@osmi`?uP_Y}kD6"
    ")U^?J8rJRvajvJ&xyS5O=$xC!T@+$nPi5ECcTPTj^6?3eL-LEHZD@RatoO^U-a9~=Ki_c#hyhZXa1-^qvx$0L6yh7sr#rhk^@w#!"
    "Qp~<a2$2t~uuCFr2z)$}5wHr{5cv4PxXvnAW6g!@I!-g5SZL$>W~*%O4B@(mr`gCxtfh}ko82(8M(#qJ8G#mX7e;KqI)Vrr?k5)z"
    "gn$t{tywqx(evry*qvIzNN7>SY@T%3SaD|I>xnA{ZVWfyY`6_rZEz9ZvkG^4`%_LfGL6blzP3LQyq{kd=9Mu+pi0bn*Q#?(q7S6d"
    "3AK-yodI-v;tp4?$Z-pjJ!oxEN$35P+(@f~L}ND2f<vYI150rWlKs@`Y@>@$$qqb>MvU!E70=V6Vj<}KfrTBJsC{W8%qxB5(E#_#"
    "zz<HVrL|V!2LL(+K~Opc$ru$0d#|b+weq$H<h?#1V|MUK2+#7iJF}IC9-6#ZGmNJy9)3v6&ITlG;ceF(FTMQu!#PKRKPI~;X^*`4"
    "`Z}EWUW;zD?>bIfdanRW?|m5hzC5WEgj;;@@GU-vCYB-?OW4kD(!h6X6x=lm2)l$WGsT)<DXf7ur4!#pFjhTU^2mK@8DT@#uG7`1"
    "8L)_)LnyV3j)Yki=}1`WGTT9IJD0hBBzBc0YlkpjS|Xev2BsEG3U_0PILT)kJ#u%>rxt~gM||y6)kz9wIL&ibRXQh<j!!-z->53("
    "`r$vbm_h=2Z!#~xDNR>uC2AMTczt0BU#1Kx;Y;*|Vi^`@iP~Wc{Eq~C!JjbP-^obWLeyTy!z<tmlHPa;%!kDXRV2(3wf8IMrB|Sh"
    ")OQK+i(ulUa$K-2MD6Xs6LWWWs<GeiF(C#49A=iNJ?r4Fg3t@N&^qe!6GPHmW{KL}t8R-lp8>+kZ8Kain?r<h96^?-ef+^!<0?|8"
    "3MSnlTf)I$iP~G2x6q&M>%FyRO9>xR$8<?^nI&rPQYI=3m-7oYRD*j4Y#Xx@yUY@`w~3d^HdrK0S4xUPLZmx{2V*G<RXaD0dzLZ*"
    "aCD>K`RPTErE1R&QGtY+F3D20-$7dD8FZRY%s#B}9Hvj2SVf5y@?nhRqKgdfv=+!h)!wprIoty9yw~wuaG9=~;-j6sj>mhC2y1=1"
    "O?e2`)9G|*ri$ILP_=g;{yag3W7A^5soTI4+DNjrJv=21G!ZPsjQt8i+n~;EW=JdGM7f$FWk_{UR}gv)d&Tm!yJ{*NG0=(uD0vUL"
    "kh{B_H5Ir(nihX{Kpni7A@Pwq$Rd|;9lTW#dJ+3$)uX<gAvMd8<cu<fni5|S3L*KbtICJ;xI7f3H5scd@hB%Dzcm$)0rO+<3W*0U"
    "(P1_oT7gyvhcl#rbRtwoFXWE?h%gpKs=m)J)1v^l<g6l<KMVEoZ><)sR*>LkCZ`LutYC&@Kt@XmGF}KmM)MeCNUKO>130HGx>TJ="
    ";lo`JT8ZShGovIT|C`_%@I{4f{CFq{FNg{mIo-fm%tiBV(_RQ7=uS3~%+|)@;C;dXUN%ba6X2+9xK8H<y*Ocavzbw~l8eHMVsO>y"
    "kVP)*WALi0Dy@J-t$I#UUNfZHjB+gztMm-t&#*laKcE|kDseqr3eG6GM!JDlbye*I`Wg>FTLZxlSjzAgs1x*zYqrCQ_aWm~QK<82"
    "1$qyhSu6*;7}9eg*n^Co|EPd7b{9nZmtlE}c6E1!I?)XiA$4%C<D~wSrG{5q8)V!jH=Y^f^phdDb7u)o36_GrNEJ*UnT_#u@Kr}f"
    "B&DR~Xs-f@X|39q3`hU!Ah`CmgZn}E%bR%F{q&UU!0~}F6W{=MoNk+LVl+#^-fc@(kgIzHV6p~~NjzIvM@F2pVZ1yXC;K-{vKQ$-"
    "y^KsQjz0|i=RoP);4r|1w47!&t^Go$uko1BUV<I;ZMA^R&rK`r|73e&6GllMw=<~goXWQCS0P>xg>a}@RqKERsVD1J1FQOa4IGhv"
    "72>UtaZ_;nd6@~|O8QpduPa*UPmFf0(4Xjs^i#I1>)r~FCNHON6t*tKqAn}lDYQ}H+13@KwUXt+7`3ELIf|AY<$CLoM~$uu5vSYW"
    "GG<4)?pf%Eg82cU-+^e@WKX$%eNEkH@2xw-oxt(s=a0blmCF#Kxi#Qr;54ECoL`v>`wAn?k~wW~z-{=}sjA8q^+VLpA4if`;aiVy"
    "YwwCd;v0qN5Y)z7G_NE$Ptg^CuHL)1%iZ^LTcQv8P-|>Qwmu%>VS(rbRKZi4S0P2V-u$`6lOlZuCDvC^qx789b?G+<(ap-x{oLGm"
    "qGX#3(-XypXT4SVb=nilT`RRGTH_I=MfXY~_*_ME<B43?a^s2oa+d*f@Ho+;d*u_l*SBT}W0jH;VZ_c?!K1=XgvesFgwAa5bIbYy"
    "{UV*eJ-hnS5@@|o8eRM{lFP9sF_}9p&M|UbMqAY8TJ*1!{-kY=u{>8KM!VUlleVK)f1O_!z0cPN@>Gc81hAo2e_e7$+6cF*zE&@S"
    "d&~Qz{7uIQ8*23lU6hdGsDtT|(snrGY^c>2w+P2Zc>BOm8V)yv(sILwTD|yn@XKz)5xeFkJW@kX05?%EznyrBgv>rwXiIHAoG3Pm"
    "*qp`>5}RmsSTrEM^68Txl(1FdP}@+f=jytCr_MH`b`<Mk*<CR{0L}xlTOw1%2M^-(v!PgjqeZw*_q@neE`WMs@aM4mHWce(h@^w("
    "9}aVC+aXdn1N@FET)|n2bs<5N?g59URxMRWm~fj~^}I^&>F)?>`~q^-7FB&JLXf3)NE@YW=LNc_^8#zfgScB#JGD~@gC4mD=tDqc"
    "mY<8eG&`2{319TMq<^)+^*0@6(j`o4AcUQIR$>BT!?Ny#pr=oebk)Qp_H=oBmUW>?>xyLUS=Qq^TEkYuXV0>(gafig&`wDke6*$2"
    "#Tpw8rQp6@`Snoy5ZEYc^Rm3&`*Un$?HJa>q^K0v=oz%0igCgYjM#p4gcl&}DK8}mFGkohtPiv(jS$0nLXYFk=6%xRjtCO5BUi6l"
    "5Oc42o{zu_&qK`3*WgNIL#{sQ!v`H-b4HiJVa~Ye)v!A<dchI6ioW*WC09=h|9j->N#TEwTs<lL?~$t~h3&}Iooen&v`*%Sj81GE"
    "ZOPRQZaQhMftbXeUX5+Y)$d8DGMrSEaSx<bds}k#<UcIAx=*9j>S9okJ*1X<732s@t`55CQjE!~)(d=4@JN#vFAzky9W4;pkgIDT"
    "erSx*wDCIl8YFlw2HIg=i$1wa!3y0ZxjJGt?Xm(M7J|`Eu+T38xA6hepg5l2q=2!$4di&Qj|kB36$EEV)wvo{)>n8HaEJE-^xWIs"
    "=+<423P!tXm<=5a*jPMZDT23UHg=x*Kz4eL*$}EfEGTVZ5)_l~B+|hO3OtR(Swi(}5QAiHTn}H9Z#@?kgCnu)ETK9qfuRc{?*Atd"
    "6PDUk6Cc+1Cg^)e5xJQjcfM3YEjKapNZ(5tP51#28I1pDDb?qG!Z?5wzSIG(8~!s37b|DBM9RJ4QUnl4h1J2pq82Lka=D8$JQHdc"
    "#Sda3w*nf-+EA&NfcQSZi)n}ZBNahdD)oNl^4)xxOqM|)^C`-xBuem`V-W;lsnokvDA}$Ek$02_!BGoPuQ_64%Yz7Fp;8xB$X8*O"
    ">Jil(QQiILPw6ir4j4<N-s70w5r7;mXDbO`MmS>q(tKg5)Lm6(ThPY>%$}_mL+vCu(hh3f)z}x7N`2U|y1U5)*`?6#r4x<5!vv3v"
    "^M$2S_m(R|xoB73^i~8XI$|ViCPJ;Z9JdgUS|C!fE3$%SVtwmH^<;23f;WbgVPBBOn2s%k#8PSiiy)0LA75dLi?o;4-GQYnEb8!>"
    "W2V$!0%8(-df8=J)b9+H5P^i5F3GZ}_aTlwA=C2pgxp7Bgy%55^4M}Wyb7Ym9p=`-wN!X07Pm5}hstDl8DO12+P8arP#o=aufUo2"
    "Kj!r)#;8E~YqX>S2r6&@lS-e)j#(Jg{U$&wQhug=3SgFj!x#wesuvUyM02v->RSY5_xdcT*$DgLxL?VFkII+$6~WvO<H=>=521Ak"
    "wwQs@%`ra#_jmvgX>Df%)zUy92wLl^8U!<$fELtjlKhH0=2zfTa=w;4iQN?&R<jD%`{kB^mXm-gekBMWm4RPTD1#lr-Sk6fFM?Gu"
    "#gf2?5JCBC!qimaq(4h>YOZDi8Q=JmM1@3-KA=QmC!84%Tx}r8)p8rlbOa5v@mtdB6TiYo;%7~HBxNTj{SQG|mh=JZylT^T08acG"
    "W~JVB0{lUEx6#m|-bFY*n=OIzl8o&G{=3PnXKE1qFUCkBY$9iSwP1-0mkyR4y<jOMk~#h2cKr~FB3N=S&_;Ij&IMrzY!&NZfFZ7g"
    "kRc9m6dPioPfJ7eR0)RYI3pPOirIB5a)M<>9~O1(7k7Xu_K-}`W11p-Le6}0dZYP@1Gn9~+5D?1mjf~v8%IJr3*a?+Qak;P{)eDZ"
    "wzO;{g=D2)d6JscZY?eQ8L}T6-!?S)wwg2_gUIRr3^{Rtp(Zb=d5iedlbo64oDKd>G=n|`y6N}8r9NB~SR!;!DAE;_9x{kO1>u&{"
    "#Q$tq-ZgDJ7-RCZW^LIbuGUQ-L*{A$U0VJF$CD*NFECvDNd-6YNeZAT>YU-&RE?o533{R7e9x<a>5B3Sd`&u`&~>Cup9bI~Z3nMn"
    "=$8!7{_jYUn|ysem`=^743ek8B%xFwUFCw94*qBSWTrfqe1X#)Y2yr*1ikBV?-IvxGGUrR5VW!Mo&uO(0WK{=c`(@K8w6!Z&<jo1"
    "eoxe;!nY*g4?aTR;W%@9{LI^iePv0|yM{h?1ltGcwk6IwfDZ^BAVcA=JrRl_SQ-gBPX-buod<Y4;BiaY4lO>nXF4By5_AZKN{|ps"
    "g5F)?>}SzFtkzDDlvjYXx8Dn`)V=w0@X&&#KwlMq$B#^0@+;J#j@qG6JJb>DG8>H(>?qL1vQdU}5hY;r)}XPDEd{y|1&$uxP;?>}"
    "eUXb6bI~>{k06u{1-iHVT75=E=neyX8&IEOM}h9F^2&ax;Ca79zXMU@Zcl-(cq@z{u5g?3U@OX#a`*vwxgV}>b`<Dy0J_EBeC$3)"
    ">*kDf<D%r4ax;#E4F$RbV&JOHfZ7b#IV5ROcPF+mqKtO5lpT(LV-U;5fs(C(dNB1?hT9C>3>h0CK-!y|k0X=~^Z5jbhlm_J4wMb^"
    "`II@O?{m@q@#uD?F^){_^T}M)_}Vd_PfjKfJ*IRzjD&5N&&6_OVtm>_Oc9Sw?U>IeSE&6Rwf&)%m;+`j{Yk@tp7r-Jn~Wwi8@!<i"
    "Ds}Oq=)s}Nva;Sz4s|2bqi!$-mu$r<*Kg5GN2|}|c9TkxT)Gb28P|b>IroupKWDfdE}J%V=g$e@{?6nPsKTMNp*!Dv!@KRl5NAk^"
    "6F^3xNZ5w%e2olM0cThja}Vpz_vZxZss}>Y(480FW4bp0d<O0T@+|K@By2->{=yCWGOp1D5|*O?uTX_%bz0Wg(47}oUL)$RC>(Jv"
    "#^W)h3{P<%z-&1{D@S+m>U0Og7+ry!jmx18=lRX450aZ`bzF$hXOQ;MiC&)UlZnkQ2@xE48@}_tO9Z3UQk!Pjj_;hWF*77BGrn%x"
    "^;K{x;E|x<7;Zak_|AWK{kwr)Dt`bv|Dcf}Tf%gGkNvXYI~U3%(jEw(fjC)f>omQ)BzQ2$^STd@ne6$_i>V4}TCcGow-yCni#qsT"
    "LyFx3`K^($Jc%}b0X_ajw{}YxUh8&*?=?Q_W*f8(-+8N&hlN%pcD)*-Gf!wru1UVYp1Y}pT6#e)?lY0jyovbl;+iWRzdAkg?;T-*"
    "Dx?eqYND}lC21^#Mur6>WkYuEhPzzTbs*!A={m8e%iEKk3!&tzp=q-AWan|kdFU$2R$H=jGRmTBMt0IRWanPZsSA>=bd6PQEnIv1"
    "2s6LEbd}I-wju^(1S8K3?sT>A+mW0vr3&=24O?Lw&|`gkg+vGZcD+5xc?!6mYI%uC?F5L&{&pni?V^Qe+C`a=HIbYrG-keRw^s?I"
    "DFp2J&AFPbfncu=052?pVF2?ML5AGIS@SYN+3=fBJUUq)Ci`HrCjt@olU-rht?QQ^xjG$1(xv}`-#m%@Px#G~kpF_;Jc;~I_|20L"
    "TYmEeBr>_bErDksuco9G>x(VF`E+gu-Fc9h#Gc+v*zlX*n^YFPLQG=MMUPb5@|!3BVfoEPQ=r`D8n5#4CPdJYGZubx^ARu&PB-W5"
    "`dqlinETS(qDK}*=p+I{S@_L+gJ;v0{=G+x?+qQ^2ky-X-0?Z|o}~9K8MnzG{~~O2hK{^T8F-<@CqDuu{_73sQYO;+9Df7dtXdDA"
    "8zK{-6Gsdas@5ZSS~4uBjvCU@yG@e3?#LvPzTcBl;CWO1jhgQ|Hw4OI_&zdM63&89Q&Naipe?g-J!|ysOp&o+G{4<x2ITHA4rY_@"
    "I5HCOOU^LdfgmiS`N)LI{s_DU8_4%9IKrsyt&HaIIP`yfo9md;f7CY0IAT}pQjF$JOeZdya`d?^XZ2r~Pz5cRHZY{X_fiFZ4{7T?"
    "_<xqu{5K~U2ap1vI>5D)(4Se%6YTIX353Bb0twIUqyaUtOBO2gRcbpp{A+kM1f?Me6~jtmC%^EURD`lnnNI@Y9e`i62mi)H2*pyF"
    "cP&?YJL&;W12NqOv;oIDs>`4E<2MMEZ$W9jfuK&2vIgZE-Afc!J_Or`mf@0Rp)z+yz!!zbqTHiV!4<vV75&5CF98{Ix}pfhQkiG|"
    "7$Y-ra)`5xxUy^|IkI72|1u4sEL7%ITl~^}WKJ@9R(KY?_9V>8hvE$BRTo-awNjZ6{PFwV@Ce<L+oh3ONuNMoK%aVYt2n<{DsxY@"
    "-W`tQ!+!q_QE`<S&$tjV#Sr$(LS?>6&4aoSyj4o`w@Tdb0l@aV9kIS>Xy|WL@Vk@Rd(j_El;n4j%;csSC6)0v${ZK&#@V5>Y-Ert"
    "UHc4lBP}es&^v1_VF}FpR##K0<i#pq%=poV1jR*%lKB$3+!?gP%wa}{L(A`w#*s4Ncn#i#B!3MT!w4&Ld1*+e8{0Y~PO3&yBF@$N"
    "s4kqo(4Au}@qszo&&6__=IRO0)5mz?3klGSL?bjKEhHA^a!)Oh{VnM=uAN1i)n??*2q@4xv<rCISxahhrZQe}eGx=%gct^p`~xq^"
    "UR{WIbq_haDc%Dwsb1Z2hD@FQLawLt4^-e<y_h8sDJ$FR(;<5h3CLt}K1a?e<fQjr13E%^Xd8l?Obqf5Y*tBY+e0JXO(hoY6tQH="
    "8^A#=1>_gMmUUp2hEriV!y`&U7~BB8h&*g?$=(B7VFM?{@4%CPpe&4_RlfjrsNMrB2u4moA!~bD+FOXq%R<}WZQxWIQ_6J^kGeYs"
    "SzE|2Rj?C8gGBxn>_(W4{Z{^aX#)gEf|H4J+;SlFEu{StmqBj4!i*lW-W5&!&B8UWhAFzvk7W|7DrhuTdb~=FfrGf&5=7@;NH~^~"
    "sq}P`EE7qteq0Bz(HADabf9@RRm$H6yKxbVu&KN~o}kHeO}lvVca|9l%5swD*8+D@TBE=VsyLg@Q<v8B160wknxBFBRHuL{Ixb4Y"
    ">I;*U(nh8y70XGUU*}jQSDQ{vY%kvd=44`l&xpnK4Y7E4km}Mw%hzBAP7juo+)+)sllQ=<4Fo74+3q++vOV)=YN5Zt4)PaJ8RSOP"
    "QtGyoB3kd&NkMnkdg)y%S(sACa+1frfB$OU4~zfhs9sDTzx$XD>_5i&a==pcHxX}rx>pxXuiicAJ#d!XZzN|=QVG1_tnJ(d1ZU~U"
    "`KlM`OC^-s<d_DIwZ};$NImG`R9%raRqJpxV$5UxHI+5{^o-zr@qHTX&Z4Cl&eD+&Tkj~BcL15XYH$anSx7SGz<9c^`*TT})ubCN"
    "9eLprm=ml9UWvDp0ktK-Y`08C8Duc#TSVeiNPCcQT5hD#k^8dms3aqcmU}a0Ug1@*<~2n!+@QpQj{5ud-%Q2=#-xXct9pCV=J%BS"
    "1|9RcgV;fqj=alxQriOhJ;e7e#P>gvu8*fggEb^w7i4JAhcuGIRQ@O21G9AG6Sk64K9!CRK6mQCpCVE4Q#!rjkf2wm`=7uq=hGr~"
    "g2~#pp|wF(i~x6<RCUsrOF%-;*MjsH5DG)(xW@jI9Yj4%86TbZg2xpUz{ml^gd9tsdKDIOvAP-$Nmv&0c8bG<tBtc87!qA?h3pXY"
    "){FI-f?g`<1Ii*u_%ajf#Xw0+$T6V8%!2({5Xyp;S@3R~S!jfU7B*5u$eyZ~qpo7`m~{I7+)5<uvQas>z6RJw4q@fjd9be-_Jv^I"
    "IN0ai`8fg#R$qkj9JBkJ(9F0mFQI8BTHk15BYjC2;Z+8_=2H^i?n{xpE#Y`Gu{@Rq_2lqYYi$79{rF91$a@^dw#Fkww9b)=(Nuu;"
    "iQ~CQdpOb__9c$O?C%iJhHIRQzZEi24kW(?s7#>+4}a5wM@yi}R&ag_+f(0d(%!KcC|g5VNZQB5;n<()kuqmN=7eA-A02+z_Xuc1"
    "FkX-fn@tE=f^jjs{e<Usydh`6*P@m|GFWdi3bRjiMS~Eu2$Eu!o<LKtE}nq&D9ru`lDA_QFEjFBdoh%fgIEOIhoYsB6chD?3bP&T"
    "ZwICAU}ZaaxBV=m9m!>Ysd(Oi7DQ0l0Ab~kym&z+$9P&+k0i=4IB_7etX!@W=CtS91N|1F5u_cPc<XYHE)QG)E$f25o2zh<%Slr~"
    "($x`CfPFC4=njc*U<s1WwWib*S6z2V9wdo<Z{tAQkcs~;SlvOIFY1Q#Q-yY+Pv8WyArt>y5V{3x{a|=U{-q-feP##1cL4)L`B@CK"
    "Armin`d#;1LHH2hci?GhKIb}*<ZZ~r=P6YgvLP4-_l*J{#osi$4<rMsW$e*-YvRs&;c3$BzXwl2hCJrzVkE3tshlB8g%tp=(!+5C"
    "#Bh8@8^5KG-DTm7Y+6L|Cv`Lamgs{dCt5x7>;>u(ag+45;{e)f^tIH)!+k4&{EOf=Y~o#B76mBNZF>ScHgV_9t$rn&j4XT#ba@*b"
    "I&d0QBMkZxw*oe7;%k-a48;_-=wzJP^5A?jY)+WYgJ@)B%O+l>krvKp0{5fhyS+98V!oX^kmABe-4OGZ;gqyx6ED`_esJp7wko^5"
    "W2>OUt!)8#td-($U)w5lyZi`ndRzuMWBigc11nl|l%g-YwZKkzOxhcBU)!V4tG3SAv5BvADf90aq-y;ty)R-Dw^4Mts{d*>DY{%~"
    "oxFumoX@_#+r_<y&KM`p7<<kbUC$UWl06XIhEUw2+XT>tP+Wvg(4`+48A<d)@2oI;LUB4yu@SZ>6eq&fNZx|7Ar$9ypX@cSB5y+|"
    "E|^@zBVR?n#+sj=8y_|H4)p7A)j(~wf_ii@*7v(Zkgg80BNBg{F1?jk*U;)6Cj*C3aqV$0fEzG&`!8W<#vwTrPH%H46*<D%5Q+Q0"
    "9)7|9wIzg2MB)j(s6X2+=pNmJOOzdjcukd0^JL0U8KRnvc_BJU5eyGhRU@Dch4`2gi|XBnA<FF#!o(bxL(QQJ!p?8q3-3AnOBCWs"
    "H~%XN@g(*?p%70({woUcB=$d{5KlsEDa1RId89OC%|>wPkoRGABl$_XXJ6XvUI1g@x~CzFqz<{zJMtM)U5#P2R@l9Cl11s5o&vsv"
    "66qk=vx_}b9-IF3q(`1vK6iQNiO#$`7cI{lke9h=IkC4Q_O^MRxV<H@w@%ud6Z^G!?nOz`a)I2EnNH)am)weZ&c<6Gx%D>P`pK;?"
    "ew(22i3@X$w@ui@qErf-h+QN0*=KwFf4v;tlK"
)

_G = None


def _load_glyphs():
    global _G
    if _G is None:
        raw = zlib.decompress(base64.b85decode(GLYPH_BLOB.encode("ascii")))
        _G = pickle.loads(raw)
    return _G


def glyph(font, size, ch):
    return _load_glyphs()["glyphs"].get((font, size, ch))


def metrics(font, size):
    return _load_glyphs()["metrics"][(font, size)]


def text_width(font, size, s):
    w = 0
    for ch in s:
        g = glyph(font, size, ch)
        if g is None:
            continue
        w += g[4]
    return w


def wrap_text(font, size, s, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines = []
    for para in s.split("\n"):
        words = para.split(" ")
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if text_width(font, size, trial) <= width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
W, H = 1024, 1024
PAPER = (250, 248, 242)
INK = (22, 22, 22)
GOLD = (185, 151, 91)
RED = (178, 34, 34)
SEA = (207, 227, 234)
LAND = (222, 210, 184)
WHITE = (255, 255, 255)
GREY = (110, 108, 100)

REGIONS = {
    "AMERICAS": (31, 58, 95),
    "EUROPE": (139, 26, 26),
    "MIDDLE EAST": (150, 110, 20),
    "EAST ASIA": (38, 96, 90),
    "AFRICA": (176, 90, 20),
    "SE ASIA": (96, 66, 128),
    "SOUTH ASIA": (56, 110, 44),
    "OCEANIA": (70, 110, 140),
}


def tint(color, frac):
    """Mix a colour toward PAPER by frac (0..1) for light tints."""
    return tuple(int(c + (p - c) * frac) for c, p in zip(color, PAPER))


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def outline(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        steps = max(dx, dy, 1)
        r = width // 2
        for i in range(steps + 1):
            x = round(x0 + (x1 - x0) * i / steps)
            y = round(y0 + (y1 - y0) * i / steps)
            self.rect(x - r, y - r, width, width, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            half = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
            self.rect(cx - half, yy, half * 2 + 1, 1, color)

    def ring(self, cx, cy, r, color, t=1):
        for k in range(t):
            rr = r - k
            for yy in range(cy - rr, cy + rr + 1):
                half = int(math.sqrt(max(0, rr * rr - (yy - cy) ** 2)))
                self.set(cx - half, yy, color)
                self.set(cx + half, yy, color)

    def polygon(self, pts, color):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for yy in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(math.ceil(xs[j])), yy,
                          max(1, int(xs[j + 1]) - int(math.ceil(xs[j]))), 1, color)

    def star(self, cx, cy, r_out, r_in, n, color, rot=-math.pi / 2):
        pts = []
        for i in range(n * 2):
            r = r_out if i % 2 == 0 else r_in
            a = rot + i * math.pi / n
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.polygon([(round(x), round(y)) for x, y in pts], color)

    # -- text ------------------------------------------------------
    def draw_text(self, x, y, font, size, s, color, align="left"):
        """Draw at (x, y) where y is the top of the ascender line."""
        if align != "left":
            w = text_width(font, size, s)
            if align == "center":
                x -= w // 2
            elif align == "right":
                x -= w
        cx = x
        for ch in s:
            g = glyph(font, size, ch)
            if g is None:
                continue
            gw, gh, dx, dy, adv, data = g
            if gw and gh:
                for yy in range(gh):
                    for xx in range(gw):
                        byte = data[(yy * gw + xx) // 2]
                        cov = (byte >> 4) if (xx % 2 == 0) else (byte & 15)
                        if cov == 0:
                            continue
                        px, py = cx + dx + xx, y + dy + yy
                        if 0 <= px < self.w and 0 <= py < self.h:
                            i = (py * self.w + px) * 3
                            a = cov / 15.0
                            for k in range(3):
                                old = self.px[i + k]
                                self.px[i + k] = int(old + (color[k] - old) * a)
            cx += adv

    def draw_wrapped(self, x, y, w, font, size, s, color, leading,
                     max_lines=None):
        lines = wrap_text(font, size, s, w)
        if max_lines is not None:
            lines = lines[:max_lines]
        for i, ln in enumerate(lines):
            self.draw_text(x, y + i * leading, font, size, ln, color)
        return len(lines) * leading


# ---------------------------------------------------------------- PNG
def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- content
HIGHLIGHTS = [
    # (headline, deck, city, region, pictogram)
    ("Russian strikes kill 25 across Ukraine",
     "Dec 2 strikes and Dec 3 morning raids hit Kyiv. The German embassy and "
     "opera house were damaged; a Kharkiv bus station was hit, 6 killed.",
     "KYIV", "EUROPE", "blast"),
    ("Tributes flood in for Buffett, 96",
     "The Berkshire Hathaway founder's death was announced Dec 1. Shares "
     "edged up as tributes poured in Dec 2–3.",
     "OMAHA", "AMERICAS", "bank"),
    ("Senate passes Epstein files bill",
     "The Senate passed the Epstein Files Transparency Act II unanimously, "
     "sending it to the president's desk.",
     "WASHINGTON", "AMERICAS", "dome"),
    ("Rubio: Ukraine war could spread",
     "NATO allies split over shooting down Russian missiles as Rubio warns "
     "the war could spread.",
     "BRUSSELS", "EUROPE", "compass"),
    ("Kim and Xi pledge closer ties",
     "Kim makes his first state visit to Beijing as the two leaders pledge "
     "closer ties.",
     "BEIJING", "EAST ASIA", "flags"),
    ("Gaza storm floods 20,000 tents",
     "A storm floods 20,000 tents in Gaza; a boy, 5, drowns. Aid groups say "
     "4,902 families were hit.",
     "GAZA CITY", "MIDDLE EAST", "tent"),
    ("Trump demands $1.5tn defence budget",
     "Trump demands a $1.5tn defence budget with no cuts, including $53.6bn "
     "for drones.",
     "WASHINGTON", "AMERICAS", "shield"),
    ("Huang grilled over China chips",
     "Nvidia's chief executive faces a Senate hearing over chip sales to China.",
     "WASHINGTON", "AMERICAS", "chip"),
    ("At least 17 killed in Papua riots",
     "At least 17 killed in unrest on Papua's independence anniversary.",
     "JAYAPURA", "SE ASIA", "flame"),
    ("Congo Ebola vaccine trial starts",
     "An Ebola vaccine trial begins in Congo as the outbreak passes 6,000 "
     "dead and 12,000 cases.",
     "KINSHASA", "AFRICA", "syringe"),
    ("China jets patrol near Japan",
     "China sends jets to patrol near Japan; Tokyo scrambles fighters over "
     "the East China Sea.",
     "TOKYO", "EAST ASIA", "jets"),
    ("Record storm floods California",
     "A record storm floods Southern California in a deluge.",
     "LOS ANGELES", "AMERICAS", "cloud"),
    ("Court weighs AR-15 bans",
     "The Supreme Court is divided as justices weigh bans on AR-15 rifles.",
     "WASHINGTON", "AMERICAS", "scales"),
]

ALSO_ON = [
    # (num, text, city)
    (14, "HOUTHI MISSILE DEBRIS INJURES 4", "RIYADH"),
    (15, "POPE CONDEMNS SETTLER ATTACKS ON CHURCHES", "TAYBEH"),
    (16, "BENNETT REJECTS ARAB-BACKED EISENKOT GOVT", "JERUSALEM"),
    (17, "IDF KILLS 2 HAMAS COMMANDERS; BARRIER DONE", "RAFAH"),
    (18, "RUSSIAN PETROL OUTPUT DOWN 24% IN NOV", "MOSCOW"),
    (19, "UAE QUITS SUDAN PEACE GROUP", "ABU DHABI"),
    (20, "IRAN VOWS TO BREAK US BLOCKADE", "TEHRAN"),
    (21, "UN: FAMINE WARNING FOR HORN OF AFRICA", "NEW YORK"),
    (22, "DISABILITY DAY AT 20: TREATY ANNIVERSARY", "NEW YORK"),
    (23, "TRUMP SLAMS NEWSOM'S CLEMENCY FOR 548", "WASHINGTON"),
    (24, "TRUMP 'TO REPLACE' HEGSETH, REPORT SAYS", "WASHINGTON"),
    (25, "TRUMP PARDONS JOE LOUIS, 83 YEARS ON", "WASHINGTON"),
    (26, "EL SALVADOR TRIES 500 BARRIO 18 SUSPECTS", "SAN SALVADOR"),
    (27, "NORWAY OUSTS NOBEL PEACE PRIZE CHAIR", "OSLO"),
    (28, "NEPAL COUNTS THOUSANDS MORE DEAD", "KATHMANDU"),
    (29, "122 BODIES FOUND IN CAPE TOWN FUNERAL PROBE", "CAPE TOWN"),
    (30, "US DEFINES ULTRA-PROCESSED FOODS", "WASHINGTON"),
    (31, "ASIAN STOCKS RALLY; KOSPI +3.2%", "SEOUL"),
    (32, "DOLLAR, YIELDS CLIMB; BRENT $92.46", "NEW YORK"),
    (33, "COAL $154; JAPAN BURNS MORE COAL THAN GAS", "TOKYO"),
    (34, "AUSTRALIA APPROVES BIGGEST COAL EXPANSION", "CANBERRA"),
    (35, "ESPINOSA QUITS UN CHIEF RACE", "QUITO"),
    (36, "US TARGETS SE ASIA SCAM RINGS, $18BN LOST", "WASHINGTON"),
    (37, "AN-26 CRASHES IN LIBYA; DRONES HIT SHIPS", "BENGHAZI"),
    (38, "FRENCH PM TO FORCE BUDGET THROUGH SANS VOTE", "PARIS"),
    (39, "EU URGED TO SHIELD ICC FROM US SANCTIONS", "THE HAGUE"),
    (40, "UNESCO LISTS CHINESE CUISINE, PALESTINIAN BREAD", "PARIS"),
]

UTC_STRIP = [
    ("00:11", "Gaza floods reported"),
    ("01:37", "Reuters: Papua toll rises to 10"),
    ("03:40", "Trump slams Newsom clemency"),
    ("05:02", "At least 17 killed in Papua"),
    ("06:25", "UN famine warning"),
    ("08:49", "Gaza: 20,000 tents flooded, boy drowns"),
]

STATS = [
    ("25", "KILLED IN UKRAINE"),
    ("96", "BUFFETT'S AGE"),
    ("20,000", "GAZA TENTS FLOODED"),
    ("17", "PAPUA KILLED"),
    ("$1.5tn", "DEFENCE BUDGET"),
    ("6,000", "EBOLA DEATHS"),
]

REGION_ORDER = [
    ("AMERICAS", 16), ("EUROPE", 7), ("MIDDLE EAST", 7), ("EAST ASIA", 4),
    ("AFRICA", 3), ("SE ASIA", 1), ("SOUTH ASIA", 1), ("OCEANIA", 1),
]

# (num, lat, lon, region, pixel offset x, y) — offsets spread clusters
PINS = [
    (1, 50.45, 30.52, "EUROPE", 4, 10),
    (2, 41.26, -95.93, "AMERICAS", 0, 0),
    (3, 38.90, -77.04, "AMERICAS", 0, 0),
    (4, 50.85, 4.35, "EUROPE", 8, -10),
    (5, 39.90, 116.40, "EAST ASIA", 0, 0),
    (6, 31.50, 34.47, "MIDDLE EAST", 12, -8),
    (7, 38.90, -77.04, "AMERICAS", -15, -9),
    (8, 38.90, -77.04, "AMERICAS", 15, -9),
    (9, -2.53, 140.72, "SE ASIA", 0, 0),
    (10, -4.32, 15.31, "AFRICA", 0, 0),
    (11, 35.68, 139.69, "EAST ASIA", 0, 0),
    (12, 34.05, -118.24, "AMERICAS", 0, 0),
    (13, 38.90, -77.04, "AMERICAS", -15, 9),
    (14, 24.71, 46.68, "MIDDLE EAST", 0, 0),
    (15, 31.95, 35.30, "MIDDLE EAST", -9, -11),
    (16, 31.77, 35.21, "MIDDLE EAST", -13, 5),
    (17, 31.29, 34.25, "MIDDLE EAST", 10, 9),
    (18, 55.76, 37.62, "EUROPE", 14, -6),
    (19, 24.45, 54.38, "MIDDLE EAST", 0, 0),
    (20, 35.69, 51.39, "MIDDLE EAST", 0, 0),
    (21, 40.71, -74.01, "AMERICAS", 0, 0),
    (22, 40.71, -74.01, "AMERICAS", -13, -8),
    (23, 38.90, -77.04, "AMERICAS", 15, 9),
    (24, 38.90, -77.04, "AMERICAS", 0, -15),
    (25, 38.90, -77.04, "AMERICAS", 0, 15),
    (26, 13.69, -89.22, "AMERICAS", 0, 0),
    (27, 59.91, 10.75, "EUROPE", -7, -13),
    (28, 27.72, 85.32, "SOUTH ASIA", 0, 0),
    (29, -33.92, 18.42, "AFRICA", 0, 0),
    (30, 38.90, -77.04, "AMERICAS", -24, 0),
    (31, 37.57, 126.98, "EAST ASIA", 0, 0),
    (32, 40.71, -74.01, "AMERICAS", 13, 8),
    (33, 35.68, 139.69, "EAST ASIA", 11, 9),
    (34, -35.28, 149.13, "OCEANIA", 0, 0),
    (35, -0.18, -78.47, "AMERICAS", 0, 0),
    (36, 38.90, -77.04, "AMERICAS", 24, 0),
    (37, 32.12, 20.07, "AFRICA", 0, 0),
    (38, 48.86, 2.35, "EUROPE", 0, 0),
    (39, 52.07, 4.30, "EUROPE", 11, 9),
    (40, 48.86, 2.35, "EUROPE", -13, 7),
]

# Rough continent outlines in (lon, lat), equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-85, 80), (-75, 72),
     (-65, 60), (-55, 52), (-60, 45), (-75, 35), (-80, 25), (-90, 21),
     (-97, 16), (-105, 20), (-115, 30), (-125, 40), (-125, 49), (-140, 60),
     (-165, 60)],
    # Greenland
    [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-22, 70), (-25, 75),
     (-35, 78), (-50, 78), (-58, 75), (-60, 70)],
    # South America
    [(-80, 10), (-75, 5), (-60, 0), (-50, 0), (-35, -8), (-40, -20),
     (-50, -30), (-60, -38), (-70, -50), (-73, -40), (-70, -20),
     (-80, -5), (-80, 5)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (40, 15), (43, 11), (48, 10), (51, 10), (40, -5), (40, -15),
     (35, -25), (28, -33), (20, -35), (15, -28), (12, -18), (8, -2),
     (9, 4), (-8, 5)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (18, 60), (21, 65), (25, 70), (30, 70), (28, 66),
     (23, 60), (18, 55), (15, 55), (12, 54), (8, 54), (3, 43), (0, 40),
     (-2, 37), (-9, 37)],
    # Asia
    [(30, 70), (40, 68), (55, 69), (70, 72), (90, 75), (110, 76),
     (130, 72), (150, 70), (170, 67), (178, 65), (170, 60), (160, 55),
     (158, 50), (145, 45), (140, 40), (135, 35), (130, 33), (127, 35),
     (122, 38), (120, 32), (115, 23), (108, 18), (105, 10), (100, 8),
     (97, 15), (92, 21), (88, 22), (85, 19), (80, 13), (77, 8),
     (74, 15), (70, 22), (66, 25), (60, 25), (57, 27), (52, 29),
     (50, 30), (48, 30), (44, 29), (40, 30), (36, 36), (33, 36),
     (30, 36), (27, 40), (26, 38), (23, 36), (22, 37), (26, 40),
     (28, 45), (30, 46), (28, 50), (30, 55), (30, 60), (30, 65)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32),
     (132, -32), (135, -35), (137, -38), (140, -38), (142, -39),
     (146, -39), (150, -37), (153, -32), (153, -27), (150, -22),
     (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
     (141, 41), (142, 44), (144, 44), (141, 40), (139, 38), (137, 35),
     (135, 33), (132, 32)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
     (174, -41), (171, -43), (168, -46)],
]


# ---------------------------------------------------------------- pictograms
def pic(cv, x, y, w, h, kind, tint_bg):
    """Small drawn visual inside a card's picture band."""
    cv.rect(x, y, w, h, tint_bg)
    cx, cy = x + w // 2, y + h // 2
    dark = (38, 38, 38)
    if kind == "blast":
        cv.rect(x, y + h - 16, w, 16, (90, 90, 86))
        cv.rect(x + 8, y + h - 34, 16, 18, dark)
        cv.rect(x + 30, y + h - 28, 12, 12, dark)
        cv.rect(x + w - 26, y + h - 38, 14, 22, dark)
        cv.star(cx + 14, cy - 6, 20, 8, 8, (230, 140, 30))
        cv.star(cx + 14, cy - 6, 11, 4, 8, (245, 200, 60))
        cv.circle(cx - 26, cy - 12, 4, (200, 200, 190))
    elif kind == "bank":
        cv.polygon([(cx - 30, cy - 4), (cx + 30, cy - 4), (cx, cy - 22)],
                   (150, 120, 60))
        for i in range(4):
            px = cx - 24 + i * 16
            cv.rect(px, cy - 2, 6, 22, dark)
        cv.rect(cx - 32, cy + 20, 64, 4, dark)
        cv.rect(cx - 36, cy + 24, 72, 4, (120, 100, 60))
        cv.circle(cx, cy - 12, 4, (250, 248, 242))
    elif kind == "dome":
        cv.polygon([(cx - 26, cy - 2), (cx - 26, cy + 22), (cx + 26, cy + 22),
                    (cx + 26, cy - 2)], (200, 200, 195))
        cv.circle(cx, cy - 2, 20, (120, 110, 95))
        cv.rect(cx - 20, cy - 4, 40, 6, (120, 110, 95))
        for i in range(5):
            cv.rect(cx - 22 + i * 10, cy + 2, 4, 18, dark)
        cv.rect(cx - 30, cy + 22, 60, 4, dark)
        cv.line(cx, cy - 24, cx, cy - 30, dark, 2)
    elif kind == "compass":
        cv.ring(cx, cy, 20, dark, 2)
        cv.star(cx, cy, 20, 5, 4, (139, 26, 26))
        cv.circle(cx, cy, 4, (250, 248, 242))
        cv.circle(cx, cy, 2, dark)
    elif kind == "flags":
        cv.line(x + 14, y + 8, x + 14, y + h - 8, dark, 2)
        cv.line(x + w - 30, y + 8, x + w - 30, y + h - 8, dark, 2)
        cv.polygon([(x + 14, y + 6), (x + 40, y + 12), (x + 14, y + 20)],
                   (178, 34, 34))
        cv.polygon([(x + w - 30, y + 6), (x + w - 8, y + 12),
                    (x + w - 30, y + 20)], (200, 170, 40))
        cv.star(x + 24, y + 13, 3, 1, 5, WHITE)
        cv.star(x + w - 18, y + 13, 3, 1, 5, WHITE)
    elif kind == "tent":
        cv.polygon([(cx - 26, cy + 14), (cx, cy - 16), (cx + 26, cy + 14)],
                   (190, 160, 110))
        cv.polygon([(cx - 8, cy + 14), (cx, cy - 2), (cx + 8, cy + 14)],
                   (90, 70, 50))
        for i in range(4):
            rx = cx - 34 + i * 18
            cv.line(rx, y + 4, rx - 3, y + 14, (60, 110, 160), 2)
        cv.rect(x + 8, y + h - 8, w - 16, 5, (90, 140, 180))
    elif kind == "shield":
        pts = [(cx - 18, cy - 18), (cx + 18, cy - 18), (cx + 18, cy + 2),
               (cx, cy + 22), (cx - 18, cy + 2)]
        cv.polygon(pts, (31, 58, 95))
        cv.polygon([(cx - 13, cy - 13), (cx + 13, cy - 13), (cx + 13, cy + 1),
                    (cx, cy + 16), (cx - 13, cy + 1)], (250, 248, 242))
        cv.star(cx, cy - 2, 9, 4, 5, GOLD)
    elif kind == "chip":
        cv.rect(cx - 20, cy - 16, 40, 32, dark)
        cv.rect(cx - 13, cy - 9, 26, 18, (60, 160, 110))
        cv.rect(cx - 6, cy - 3, 12, 6, (200, 200, 190))
        for i in range(5):
            px = cx - 16 + i * 8
            cv.line(px, cy - 22, px, cy - 16, (120, 120, 115), 2)
            cv.line(px, cy + 16, px, cy + 22, (120, 120, 115), 2)
        for i in range(3):
            py = cy - 8 + i * 8
            cv.line(cx - 26, py, cx - 20, py, (120, 120, 115), 2)
            cv.line(cx + 20, py, cx + 26, py, (120, 120, 115), 2)
    elif kind == "flame":
        cv.polygon([(cx, cy - 22), (cx + 12, cy - 4), (cx + 8, cy + 6),
                    (cx + 14, cy + 12), (cx, cy + 20), (cx - 14, cy + 12),
                    (cx - 8, cy + 6), (cx - 12, cy - 4)], (220, 90, 30))
        cv.polygon([(cx, cy - 6), (cx + 7, cy + 6), (cx, cy + 16),
                    (cx - 7, cy + 6)], (245, 200, 60))
        cv.rect(x + 6, y + h - 6, w - 12, 4, (90, 90, 86))
    elif kind == "syringe":
        cv.line(cx - 16, cy + 16, cx + 16, cy - 16, (90, 90, 86), 5)
        cv.line(cx + 16, cy - 16, cx + 26, cy - 26, (150, 150, 145), 2)
        cv.rect(cx - 22, cy + 10, 10, 10, (178, 34, 34))
        cv.circle(cx - 2, cy + 2, 3, (250, 248, 242))
        cv.circle(cx + 8, cy - 8, 3, (250, 248, 242))
    elif kind == "jets":
        for dx, dy, s in ((-16, -8, 1), (12, 9, 1)):
            cv.polygon([(cx + dx - 17 * s, cy + dy + 5),
                        (cx + dx + 17 * s, cy + dy),
                        (cx + dx - 17 * s, cy + dy - 5)], (60, 90, 120))
            cv.polygon([(cx + dx - 3, cy + dy - 11),
                        (cx + dx + 3, cy + dy - 11),
                        (cx + dx, cy + dy + 8)], (60, 90, 120))
        for i in range(6):
            cv.circle(cx - 30 + i * 12, cy - 18 + (i % 2) * 3, 1, (150, 150, 145))
    elif kind == "cloud":
        cv.circle(cx - 12, cy - 6, 10, (120, 130, 140))
        cv.circle(cx + 2, cy - 12, 12, (120, 130, 140))
        cv.circle(cx + 14, cy - 4, 9, (120, 130, 140))
        cv.rect(cx - 22, cy - 4, 44, 8, (120, 130, 140))
        for i in range(4):
            rx = cx - 18 + i * 12
            cv.line(rx, cy + 8, rx - 2, cy + 16, (60, 110, 160), 2)
        cv.line(x + 6, y + h - 6, x + w - 6, y + h - 6, (60, 110, 160), 2)
        cv.line(x + 10, y + h - 11, x + w - 10, y + h - 11, (60, 110, 160), 1)
    elif kind == "scales":
        cv.line(cx, cy - 20, cx, cy + 18, dark, 2)
        cv.line(cx - 22, cy - 14, cx + 22, cy - 14, dark, 2)
        cv.circle(cx, cy - 20, 3, GOLD)
        for s in (-1, 1):
            bx = cx + s * 22
            cv.line(bx, cy - 14, bx - 8, cy + 2, dark, 1)
            cv.line(bx, cy - 14, bx + 8, cy + 2, dark, 1)
            cv.polygon([(bx - 10, cy + 2), (bx + 10, cy + 2), (bx, cy + 10)],
                       (150, 120, 60))
        cv.rect(cx - 14, cy + 18, 28, 4, dark)


# ---------------------------------------------------------------- layout
M = 12                      # outer margin
CW = W - 2 * M              # content width = 1000
GAP = 6


def draw_card(cv, x, y, w, h, num, headline, deck, city, region, kind,
              big):
    rc = REGIONS[region]
    cv.rect(x, y, w, h, PAPER)
    cv.outline(x, y, w, h, INK, 1)
    hh = 17 if big else 15
    cv.rect(x, y, w, hh, rc)
    label = "%d · %s · %s" % (num, city, region)
    cv.draw_text(x + 6, y + 2, "LSB", 11, label, WHITE)
    pic_h = 50 if big else 36
    pic(cv, x + 1, y + hh + 1, w - 2, pic_h, kind, tint(rc, 0.86))
    ty = y + hh + pic_h + 5
    fsize = 25 if big else 20
    lead = 28 if big else 22
    lines = wrap_text("PF", fsize, headline, w - 12)
    for i, ln in enumerate(lines[:3]):
        cv.draw_text(x + 6, ty + i * lead, "PF", fsize, ln, INK)
    dy = ty + min(len(lines), 3) * lead + 2
    cv.draw_wrapped(x + 6, dy, w - 12, "LSR", 11, deck, INK, 12, max_lines=3)


def build():
    cv = Canvas(W, H, PAPER)
    y = 0
    # -- black top bar
    cv.rect(0, y, W, 18, (0, 0, 0))
    cv.draw_text(M, y + 3, "LSB", 11, "THE WORLD IN ONE DAY", WHITE)
    cv.draw_text(W - M, y + 3, "LSB", 11, "40 STORIES FROM ONE DAY", WHITE,
                 align="right")
    y += 18
    # -- masthead
    cv.draw_text(W // 2, y + 2, "PF", 56, "THURSDAY 3 DECEMBER 2026", INK,
                 align="center")
    y += 72
    # -- subhead
    cv.draw_text(W // 2, y, "LSR", 12,
                 "Russian strikes kill 25 — Buffett tributes — "
                 "Senate passes Epstein files bill", INK, align="center")
    y += 14
    cv.rect(M, y, CW, 2, GOLD)
    y += 4
    # -- THE DAY IN UTC strip
    strip_h = 42
    cv.rect(M, y, 92, strip_h, (0, 0, 0))
    cv.draw_text(M + 8, y + 5, "LSB", 11, "THE DAY", WHITE)
    cv.draw_text(M + 8, y + 19, "LSB", 11, "IN UTC", WHITE)
    cell_w = (CW - 92 - 4) // 6
    for i, (t, label) in enumerate(UTC_STRIP):
        cx0 = M + 92 + 4 + i * cell_w
        if i:
            cv.line(cx0 - 2, y + 4, cx0 - 2, y + strip_h - 4, (200, 196, 186), 1)
        cv.draw_text(cx0 + 4, y + 1, "LSB", 12, t, RED)
        cv.draw_wrapped(cx0 + 4, y + 14, cell_w - 8, "LSR", 11, label, INK,
                        11, max_lines=2)
    y += strip_h + 5
    # -- stat boxes
    stat_h = 46
    sw = (CW - 5 * GAP) // 6
    for i, (val, lab) in enumerate(STATS):
        bx = M + i * (sw + GAP)
        cv.rect(bx, y, sw, stat_h, WHITE)
        cv.outline(bx, y, sw, stat_h, INK, 1)
        cv.draw_text(bx + sw // 2, y + 1, "PF", 24, val, INK, align="center")
        cv.draw_text(bx + sw // 2, y + 33, "LSB", 10, lab, INK,
                     align="center")
    y += stat_h + 5
    # -- region bar
    seg_h = 6
    rx = M
    for name, n in REGION_ORDER:
        rw = CW * n // 40
        cv.rect(rx, y, rw, seg_h, REGIONS[name])
        rx += rw
    y += seg_h + 3
    region_text = "  ·  ".join("%s %d" % (n, c) for n, c in REGION_ORDER)
    cv.draw_text(W // 2, y, "LSB", 11, region_text, INK, align="center")
    y += 13 + 5
    # -- highlight cards
    row1_h, row23_h = 186, 162
    col3 = (CW - 2 * GAP) // 3
    for i in range(3):
        hl = HIGHLIGHTS[i]
        draw_card(cv, M + i * (col3 + GAP), y, col3, row1_h, i + 1, hl[0],
                  hl[1], hl[2], hl[3], hl[4], big=True)
    y += row1_h + 5
    col5 = (CW - 4 * GAP) // 5
    for r in (0, 1):
        for i in range(5):
            idx = 3 + r * 5 + i
            hl = HIGHLIGHTS[idx]
            draw_card(cv, M + i * (col5 + GAP), y, col5, row23_h, idx + 1,
                      hl[0], hl[1], hl[2], hl[3], hl[4], big=False)
        y += row23_h + 5
    # -- map + also on
    cv.draw_text(M, y, "PF", 20, "WHERE IT HAPPENED", INK)
    cv.draw_text(M + 320, y, "PF", 20,
                 "ALSO ON THURSDAY 3 DECEMBER 2026 — 27 MORE", INK)
    y += 22
    map_x, map_y, map_w, map_h = M, y, 300, 154
    cv.rect(map_x, map_y, map_w, map_h, SEA)
    cv.outline(map_x, map_y, map_w, map_h, INK, 1)

    def proj(lon, lat):
        px = map_x + (lon + 170) / 360.0 * map_w
        py = map_y + (84 - lat) / 142.0 * map_h
        return px, py

    for cont in CONTINENTS:
        pts = [(round(px), round(py)) for px, py in
               (proj(lon, lat) for lon, lat in cont)]
        cv.polygon(pts, LAND)
    for num, lat, lon, region, ox, oy in PINS:
        px, py = proj(lon, lat)
        px, py = int(px) + ox, int(py) + oy
        cv.circle(px, py, 7, REGIONS[region])
        cv.ring(px, py, 7, WHITE, 1)
        cv.draw_text(px, py - 5, "LSB", 8, str(num), WHITE, align="center")
    # also-on list, two columns
    list_x = M + 320
    col_w = (W - M - list_x - GAP) // 2
    for ci in range(2):
        items = ALSO_ON[ci * 14:(ci + 1) * 14]
        lx = list_x + ci * (col_w + GAP)
        for j, (num, text, city) in enumerate(items):
            ly = map_y + j * 11
            cv.draw_text(lx, ly, "LSB", 11, str(num), RED)
            cv.draw_text(lx + 22, ly, "LSR", 10, text + " — " + city, INK)
    y = map_y + map_h + 3
    cv.draw_text(M, y, "LSR", 9,
                 "PINS: HIGHLIGHTS 1–13. COLOUR = REGION.", GREY)
    cv.draw_text(W // 2, y, "LSB", 10,
                 "40 STORIES · 8 REGIONS · EVERY PIN NUMBERED", INK,
                 align="center")
    y += 12 + 5
    # -- DATE CHECK box
    dc_h = 34
    cv.outline(M, y, CW, dc_h, RED, 1)
    cv.rect(M, y, 96, dc_h, RED)
    cv.draw_text(M + 8, y + 11, "LSB", 11, "DATE CHECK", WHITE)
    dc_text = ("News to 10:20 UTC, Thursday 3 December 2026. The UTC day is "
               "NOT complete — hours remain after this cut-off, so stories "
               "from later today are not in this paper. Events reported "
               "today that happened on 2 December (the Ukraine strikes, the "
               "Buffett tributes) are dated as reported.")
    cv.draw_wrapped(M + 104, y + 3, CW - 112, "LSR", 11, dc_text, INK, 13,
                    max_lines=2)
    y += dc_h + 5
    # -- HOW WE CHECKED footer
    cv.draw_text(M, y, "LSB", 11, "HOW WE CHECKED", INK)
    cv.draw_text(M + 118, y, "LSR", 11,
                 "Every story was checked against live reporting on 3 "
                 "December 2026. No story was copied from the 2 December "
                 "paper unless it developed further today.", INK)
    y += 13
    cv.draw_text(M, y, "LSR", 11,
                 "Times in THE DAY IN UTC are as reported. This paper was "
                 "built the same day, before the UTC day ended.", GREY)
    y += 13
    print("layout bottom y =", y, "of", H)
    return cv


def main():
    cv = build()
    outdir = os.environ.get("OUTPUT")
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else os.path.dirname(
            os.path.abspath(__file__))
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("wrote", path, size, "bytes  sha256", digest)


if __name__ == "__main__":
    main()
