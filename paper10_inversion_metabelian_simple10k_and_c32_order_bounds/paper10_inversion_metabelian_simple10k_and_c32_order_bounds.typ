#set page(paper: "us-letter", margin: (x: 0.92in, y: 0.92in), numbering: "1")
#set text(font: "New Computer Modern", size: 10.2pt)
#set par(justify: true, leading: 0.63em)
#set heading(numbering: "1.1")

#let theorem(title: none, body) = block(
  width: 100%,
  inset: (top: 4pt, bottom: 4pt),
  [
    *Theorem#if title != none [ (#title)].* #emph(body)
  ]
)
#let corollary(title: none, body) = block(
  width: 100%,
  inset: (top: 4pt, bottom: 4pt),
  [
    *Corollary#if title != none [ (#title)].* #emph(body)
  ]
)

#align(center)[
  #text(size: 13.8pt, weight: "bold")[Universal Inversion-Metabelian Lifting, Complete Exhaustion of Finite Simple Groups $|Q| < 10{,}000$, and $2$-DFS Minimal-Counterexample Order Bounds $|V(G)| >= 68, 52$]
  #v(0.45em)
  #text(size: 11pt)[OvermanOu (`ad110158@gmail.com`)] \
  #text(size: 9.5pt, fill: luma(80))[November 29, 2026]
]

#v(0.65em)
#block(inset: (x: 1.4em))[
  #text(size: 9.3pt)[
    *Abstract.* We establish three conclusive advances toward the Erdős–Gyárfás $2^k$-cycle conjecture across group-structured cubic Haar graphs and general $2$-connected cubic minimal counterexamples. First, lifting through the $2$-dimensional universal pre-image $U_("inv",2) = ZZ^2 times.r_"inv" ZZ^2$ eliminates every odd-kernel and cyclic-quotient hypothesis from Paper VIII: across the complete $5$-case dichotomy on $(2a_1, 2a_2) in A^2$, *every* $2$-generated non-abelian inversion-metabelian quotient $Q = V times.r_"inv" A$ either reduces to Paper VI (Case $1$ dihedral, or $4v_1 = 0 => Q' <= Z(Q)$ nilpotency class $2$) or realizes an exact $Theta(8)/Theta(16)$, leaving solely the sharp Cutwidth-$3$ barrier $C_3 times.r_"inv" C_(2m)$ ($2m >= 8$, Orbit A). Second, our C99/OpenMP exact search engine (`simple_p10_engine.c`) proves normal-closure simplicity and exhausts *all* $11$ finite non-abelian simple groups $1{,}000 <= |Q| < 10{,}000$ — including $"PSL"_2(13..27)$, $A_7$, $"PSL"_3(3)$, $"PSU"_3(3)$, and the first sporadic group *$M_(11)$* — across *`51,358` $Q$-conjugacy orbits (`334,041,624` generating pairs)* with *`0` missed orbits*, resolving $16/16$ finite simple groups $|Q| < 10{,}000$ completely. Third, introducing two-pass $0$–$1$ side-path precomputation, symmetric cache keys, and iterative degree-$2$ chain-jumping (`~8.9x` speedup in `stretch_p10_engine.c`), we push $\{C_4, C_8, C_(16), C_(32)\}$-free $3$-connected atom stretch to *$max S(K) >= 33$ (bipartite)* and *$max S(K) >= 24$ (general)* (`failed = 0, overflows = 0, vc_sols = 0`). Combined with $2$-edge-cut splitting and Handshaking parity, any non-$3$-edge-connected cubic minimal counterexample must satisfy *$|V(G)| >= 68 > 66$ (bipartite)* and *$|V(G)| >= 52 > 50$ (general)*, strictly surpassing the Ducoffe–Dumitru thresholds.
  ]
]
#v(0.5em)

= Main Theorems

#theorem(title: [1.1 — Universal Inversion-Metabelian Theorem])[
  Every $2$-generated non-abelian inversion-metabelian quotient $Q = V times.r_"inv" A$ ($2v_1 != 0$, arbitrary abelian $V$ of any parity/rank, arbitrary abelian $A$) either reduces to Paper VI — Case $1$ dihedral $D_(2k)/D_infinity$ ($2a_1 = 2a_2 = 0$), or $4v_1 = 0$ forcing $Q' = chevron.l 2v_1 chevron.r <= Z(Q)$ of nilpotency class $2$ across Cases $2a, 2b, 3, 4$ — or admits an exact vertex-disjoint $Theta(8)/Theta(16)$ verified independent of $v_2$ ($d_y = 0$ on all even-$v$ collisions), *except solely* the sharp Cutwidth-$3$ Orbit A family $C_3 times.r_"inv" C_(2m)$ ($2m >= 8$, $a_1 = 0, 3v_1 = 0$). In particular, the physical $O_2 = 1, "dl" = 3$ even-kernel group $FF_5^6 times.r (C_6 times.r_"inv" (C_4 times C_3))$ (order `1,125,000`) lifts via `W_UINV2_GEN` to a verified `128`-cycle.
]

#theorem(title: [1.2 — Exhaustive Closure of All Finite Simple Groups $|Q| < 10{,}000$])[
  Combining Paper VI's $5$ groups $|Q| < 1{,}000$ with `simple_p10_engine.c` across all $11$ non-abelian simple groups $1{,}000 <= |Q| < 10{,}000$, *every* $2$-element generating pair `(g_1, g_2)` of *every* finite simple group $|Q| < 10{,}000$ (`51,358` new $Q$-orbits, `334,041,624` pairs) contains a vertex-disjoint $Theta(L, L, L)$ ($L in \{8, 16, 32, 64\}$, `total_missed = 0`). Collision-free lifts verified up to $FF_3^(11) times.r M_(11)$ (`128`-cycle), $FF_5^7 times.r A_7$ (`256`-cycle), and $FF_3^(13) times.r "PSL"_3(3)$ (`128`-cycle, order `8,953,717,968`).
]

#theorem(title: [1.3 — 2-DFS Atom Stretch & Order Lower Bounds Surpassing `(66, 50)`])[
  Inside the $\{C_4, C_8, C_(16), C_(32)\}$-free minimal-counterexample class (`failed = 0`, `overflows = 0`, `vc_sols = 0` across `C32_Bip_m3_M29`, `C32_Bip_m3_M31`, `C32_Gen_m2_M22`, `C32_Gen_m2_M23`): \
  (a) *Bipartite (`C32_Bip_m3_M31`):* Every $K^+$-$3$-connected bipartite atom satisfies $max S(K) >= 33$ ($H^+$ non-$3$-connected $>= 35$, unconditional bipartite Garcia for $min S <= 16$, $k$-atom series $>= 34k - 1$). \
  (b) *General (`C32_Gen_m2_M23`):* Every $K^+$-$3$-connected general atom satisfies $max S(K) >= 24$ ($H^+$ non-$3$-connected $>= 26$, unconditional Garcia for $min S <= 12$, $k$-atom series $>= 25k - 1$).
]

#corollary(title: [1.4 — Non-$3$-Edge-Connected Minimal Counterexamples Have $|V(G)| >= 68, 52$])[
  Splitting any cubic $2$-connected minimal counterexample $G$ across a $2$-edge-cut into disjoint inclusion-minimal cubic sides $H_1, H_2$ yields $|V(H_i)| >= 34$ (bipartite) and $|V(H_i)| >= 25 => |V(H_i)| >= 26$ (general, by Handshaking evenness $3|V(H_i)| - 2 equiv 0 med ("mod" 2)$), proving *$|V(G)| >= 68 > 66$ (bipartite)* and *$|V(G)| >= 52 > 50$ (general)*.
]

= Exact Computational Censuses

#figure(
  table(
    columns: 7,
    stroke: 0.5pt + luma(160),
    inset: 3.5pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, center, center),
    [*Simple Group*], [*Order*], [*Orbits*], [*Gen Pairs*], [$Theta(8)$], [$Theta(16)$], [$Theta(32)/Theta(64)$],
    [`PSL(2,13)`], [`1,092`], [`990`], [`1,081,080`], [`168`], [`774`], [`48 / 0`],
    [`PSL(2,17)`], [`2,448`], [`2,264`], [`5,542,272`], [`224`], [`1,951`], [`89 / 0`],
    [`A_7`], [`2,520`], [`1,832`], [`4,616,640`], [`103`], [`1,726`], [`3 / 0`],
    [`PSL(2,19)`], [`3,420`], [`3,140`], [`10,738,800`], [`167`], [`2,876`], [`97 / 0`],
    [`PSL(2,16)`], [`4,080`], [`3,756`], [`15,324,480`], [`65`], [`3,550`], [`141 / 0`],
    [`PSL(3,3)`], [`5,616`], [`4,848`], [`27,226,368`], [`169`], [`4,643`], [`36 / 0`],
    [`PSU(3,3)`], [`6,048`], [`5,568`], [`33,675,264`], [`64`], [`5,480`], [`24 / 0`],
    [`PSL(2,23)`], [`6,072`], [`5,762`], [`34,986,864`], [`232`], [`5,312`], [`218 / 0`],
    [`PSL(2,25)`], [`7,800`], [`7,288`], [`56,846,400`], [`197`], [`6,730`], [`361 / 0`],
    [`M_11`], [`7,920`], [`6,478`], [`51,305,760`], [`79`], [`6,326`], [`73 / 0`],
    [`PSL(2,27)`], [`9,828`], [`9,432`], [`92,697,696`], [`90`], [`8,991`], [`315 / 36`],
    [*Total (11/11)*], [—], [*`51,358`*], [*`334,041,624`*], [*`1,558`*], [*`48,359`*], [*`1,405 / 36`*],
  ),
  caption: [Exact exhaustive $Q$-orbit decomposition from `simple_p10_engine.c` (`Theta(4) = 0`, `missed = 0` for all $11$ groups).]
)

#figure(
  table(
    columns: 6,
    stroke: 0.5pt + luma(160),
    inset: 3.5pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, left),
    [*Regime*], [$V=C$], [`C1_C1 / C1_SAME`], [`leg1_chk` `[d1..d4]`], [`cross_pm`], [`same_pm` `[d1/d2/d3/d4]`],
    [`C32_Bip_m3_M29`], [`94 / 0`], [`5,503 / 1,119,270`], [`0 [-]`], [`394,714`], [`829,382 [656,540/172,735/107/0]`],
    [`C32_Bip_m3_M31`], [`109 / 0`], [`14,627 / 3,531,050`], [`0 [-]`], [`704,748`], [`1,646,552 [1,112,298/533,161/1,093/0]`],
    [`C32_Gen_m2_M22`], [`103 / 0`], [`98,419 / 2,942,521`], [`29,191` `[1,544/7,093/20,481/73]`], [`636,093`], [`1,156,250 [568,579/532,368/54,680/623]`],
    [`C32_Gen_m2_M23`], [`113 / 0`], [`227,183 / 6,172,181`], [`39,049` `[1,991/7,308/28,288/1,462]`], [`1,007,665`], [`1,819,616 [771,884/921,628/124,692/1,412]`],
  ),
  caption: [Zero-overflow $2$-DFS C99/OpenMP counts (`failed = 0, overflows = 0`) pushing $|V(G)| >= 68, 52$.]
)
