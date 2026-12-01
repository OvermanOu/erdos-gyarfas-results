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
#let remark(title: none, body) = block(
  width: 100%,
  inset: (top: 4pt, bottom: 4pt),
  [
    *Remark#if title != none [ (#title)].* #body
  ]
)

#align(center)[
  #text(size: 13.0pt, weight: "bold")[Exact $6$-Attachment Bipartite Bounds, Local Atomicity of Cyclic $6$-Edge Cuts ($|V(G)| <= 70, 74$), Complete Degree-$6$ Cyclotomics, Infinite All-Order Bézout-Unit Metabelian Theorems, and Exhaustion of All Finite Simple Groups $|Q| < 500{,}000$]
  #v(0.45em)
  #text(size: 11pt)[OvermanOu (`ad110158@gmail.com`)] \
  #text(size: 9.5pt, fill: luma(80))[December 1, 2026]
]

#v(0.65em)
#block(inset: (x: 1.4em))[
  #text(size: 9.3pt)[
    *Abstract.* We push the structural minimal-counterexample frontier and the group-theoretic Haar-graph frontier to new thresholds. First, for cyclic $6$-edge cuts $F = partial(U)$ in bridgeless cyclically-$6$-edge-connected $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite cubic graphs, we prove connectedness of $A = G[U]$, $d_F(x) <= 1$, the cut-degree dichotomy $\{k_0, k_1\} in \{\{0, 6\}, \{3, 3\}\}$, and dual transfer $k_0(bar(A)) = k_1(A)$, classifying all `52` (`41` $C_4$-free) `{0, 6}` and `37` `{3, 3}` canonical port topologies with `78/78` point-graph $C_8(A)$ identities. Exhaustive OpenMP/MRV search (`atom_p14_engine.c`) proves exact sharp $\{C_4, C_8\}$-free non-local bounds *$|V(A)| = 34$* (`k60_topo19` $tilde.eq B(19;\{0,1,8\})-K_(1,3)$) and *$|V(A)| = 32$* (`k63_topo36` $tilde.eq B(19;\{0,1,8\})-C_6$, outside unique local atoms $C_6$ and $Theta(3,3,3)$), and eliminates $\{C_4, C_8, C_(16)\}$-free non-local atoms through $36$ vertices (`2.099B` nodes for `{0,6}`, `8.353B` nodes for `{3,3}`), forcing *$|V(A)| >= 38$*. Hence **zero unbalanced `{0,6}` cuts exist for $|V(G)| <= 74$** (forcing $|V(G)| >= 76$), and combining with Paper XIII ($lambda_c = g = 6$ for $|V(G)| <= 70$) establishes the *Local Atomicity Theorem*: every cyclic $6$-edge cut for $|V(G)| <= 70$ has at least one side isomorphic to $C_6$ or $Theta(3,3,3)$. Second, we close all `18/18` generating orbits of $Phi_7, Phi_9, Phi_(14), Phi_(18)$ (completing all `13` cyclotomic polynomials / `8` rings with $phi(m) <= 6$, handling both faithful period $m$ and $"char"(V) | m$ regimes with `3` verified counterexamples incl. order-`54` non-split $C_3 . (C_6 times C_3)$), and prove *unconditional all-order Bézout-unit theorems over $ZZ[t, t^(-1)]$* resolving arbitrary `(0,1)`-metabelian extensions outside $|d u| <= 6, |d v| <= 2$ via `W1`/`W2` ideals $chevron.l f, t+2 chevron.r = ZZ[t, t^(-1)]$ and $U_((1,-1)), U_((1,2)), U_((1,3))$ with $S_3$-relabeled `W2` fallbacks inside $|d u| <= 7, |d v| <= 6$. Third, a Meet-in-the-Middle engine (`simple_p14_engine.c`, $T = g_1^2$) exhausts all `8/8` simple groups $200{,}000 <= |Q| < 500{,}000$ — including `PSL(2,64)`, `PSL(2,81)`, `PSL(3,5)`, sporadic *$M_(22)$*, and `PSL(2,97)` — across *`2,606,486` orbits (`919,466,060,352` pairs)* with *`0` missed*, completing all *`47/47`* finite simple groups $|Q| < 500{,}000$ (*`4,388,905`* orbits, *`1.1365 trillion`* pairs).
  ]
]
#v(0.5em)

= Main Theorems

#theorem(title: [1.1 — $k = 6$ Cut Dichotomy, Sharp Bounds, and the Local Atomicity Theorem ($|V(G)| <= 70, 74$)])[
  Let $G = (V_0(G) union.sq V_1(G), E)$ be a bridgeless $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite cubic graph. For any cyclic $6$-edge cut $F = partial(U)$ under $lambda_c(G) >= 6$: \
  (a) Both $A = G[U]$ and $bar(A) = G[bar(U)]$ are connected (two cyclic components force $|partial(U)| >= 12$; an acyclic tree $U_i$ leaves boundary $<= 6 - (|U_i| + 2) <= 3$), satisfy $d_F <= 1$ everywhere, obey $\{k_0, k_1\} in \{\{0, 6\}, \{3, 3\}\}$, and transfer identically via $k_0(bar(A)) = k_1(A)$. Unbalanced `{0, 6}` yields `52` (`41` $C_4$-free) port topologies and balanced `{3, 3}` yields `37` port topologies modulo $S_(\{0,1,2\}) times S_(\{3..\})$, verifying `78/78` identities $C_8(A) = C_4(Q(A)) - sum_(e in E_T(A)) (lambda_Q(e) - 1)$. \
  (b) Excluding $\{C_4, C_8\}$, `{0, 6}` has `sols = 0` for $n in \{5..15\}$ (`n <= 4` analytic via $S(K_4)$) and hits *only `k60_topo19`* at $n = 16$ ($34$v, explicitly isomorphic to $B(19;\{0,1,8\})-K_(1,3)$); `{3, 3}` has only $C_6$ ($n=3, 6$v) and $Theta(3,3,3)$ ($n=4, 8$v) below $n = 16$, then `sols = 0` on $n in \{5..15\}$ before hitting *only `k63_topo36`* at $n = 16$ ($32$v, isomorphic to $B(19;\{0,1,8\})-C_6$). Excluding $C_(16)$ forces `sols = 0` through $n = 17$ (`36`v, `2,099,365,013` nodes) for `{0, 6}` and $n = 18$ (`36`v, `8,352,896,408` nodes) for `{3, 3}`, forcing $|V(A)| >= 38$ for any non-local $6$-cut side. \
  (c) *Local Atomicity:* By dual transfer, any unbalanced `{0, 6}` cut (or any cut with two non-local sides) forces *$|V(G)| >= 38 + 38 = 76$* (impossible for $|V(G)| <= 74$). Combining with Paper XIII ($lambda_c = g = 6$ for $|V(G)| <= 70$), **every cyclic $6$-edge cut when $|V(G)| <= 70$ has at least one side isomorphic to $C_6$ (`6`v) or $Theta(3,3,3)$ (`8`v)**.
]

#theorem(title: [1.2 — Complete Degree-$6$ Cyclotomics ($Phi_7, Phi_9, Phi_(14), Phi_(18)$) & All $phi(m) <= 6$ Rings])[
  All `18/18` canonical orbits of $m in \{7, 9, 14, 18\}$ satisfy `comm_norms == [1]` at $L = 16$ in $U_(Phi_m, 2)$. In any extension $1 -> V -> Gamma -> A -> 1$ with $c = [g_1, g_2] != 1$ and $Phi_m(sigma)(c) = 0$: (1) if $"ord"(sigma|_(chevron.l c chevron.r)) = m$ (automatic when $gcd("char"(V), m) = 1$ or $"char"(V) = 0$ with minimal $Phi_m$), avoiding sparse $cal(B) = "ker_pure" union "ker_mixed"$ gives a simple $32$-cycle (`01`); (2) unconditionally for arbitrary period/characteristic (even $"char"(V) | m$, illustrated by verified order-`54` non-split collision `CE_Phi9_NonSplit_Order54_ord1`), avoiding the finite `all_nonzero_A_diffs` box ($<= 7 times 6$) guarantees a simple $32$-cycle. Verified across `8` split controls (`p in {2,3,5,7,11}`) and `3` non-split $2$-cocycles (`(Z/49Z)[zeta_7]^2`, `(Z/9Z)[zeta_9]^2`).
]

#theorem(title: [1.3 — Infinite All-Order Bézout-Unit Metabelian Theorems over $ZZ[t, t^(-1)]$])[
  (a) In $U_((0,1)) = ZZ[t, t^(-1)]^2 times.r_((0,1)) ZZ^2$, dual `L = 16` witnesses `W1` ($cal(D)_1 = \{t+1, 2, t+3\}$) and `W2` ($cal(D)_2 = \{t+2\}$) have `ker_pure = []`, `end_A = [5, 0]`, union $(d u, d v)$ box strictly in $|d u| <= 6, |d v| <= 2$, and exact Bézout identities $(-1)(t+1)+(t+2)=1$, $(-t^(-1)) dot 2 + t^(-1)(t+2)=1$, $(t+3)-(t+2)=1$. Thus **every** non-abelian `(0,1)`-metabelian extension (arbitrary finite/infinite $"ord"(sigma)$, characteristic, reducibility, or splitting) avoiding $|d u| <= 6, |d v| <= 2$ yields a simple $32$-cycle via `W1` or `W2`. \
  (b) In $U_((1,-1)), U_((1,2)), U_((1,3))$, exact $(t+1)$-factor witnesses (`UR_TP1_WITNESSES`) avoid collisions outside the union boxes ($<= 7 times 6$) with $S_3$-relabeled `W2` (`"021"` for `(1,2)`, `"210"` for `(1,-1),(1,3)`), which rescues every case with $(sigma+1)(c) = 0$ (verified across `15/15` Jordan unipotent, hyperbolic $"SL"_2(ZZ)$, infinite $ZZ^2$, reducible $FF_3 plus.o FF_5$, and $"char"(3)/"char"(2)$ fallback controls).
]

#theorem(title: [1.4 — Complete MITM Exhaustion of All $47/47$ Finite Simple Groups $|Q| < 500{,}000$])[
  `simple_p14_engine.c` exhausts all `8/8` simple groups $200{,}000 <= |Q| < 500{,}000$ across `2,606,486` $Q$-orbits (`919,466,060,352` pairs, `total_missed = 0`, all closing at $L <= 128$), completing with Papers VI and X–XIII all **`47/47` CFSG non-abelian finite simple groups $|Q| < 500{,}000$** (`4,388,905` orbits, `1,136,525,231,412` pairs, `0` missed), plus full-order $O_2 = 1$ BFS lifts $FF_5^3 times.r "PSL"_3(5)$ (`32`-cycle), $FF_3^(22) times.r M_(22)$ (`17` digits, `128`-cycle), and $FF_3^(65) times.r "PSL"_2(64)$ (`37` digits, `128`-cycle).
]

= Exact Computational Censuses

#figure(
  table(
    columns: 7,
    stroke: 0.5pt + luma(160),
    inset: 3.1pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, center, center),
    [*Simple Group*], [*Order*], [`base_len`], [*Orbits*], [*Gen Pairs*], [$Theta(8)/Theta(16)$], [$Theta(32)/Theta(64)/Theta(128)$],
    [`PSL(2,79)`], [`246,480`], [`3`], [`243,182`], [`59,939,499,360`], [`190 / 467`], [`239,594 / 2,931 / 0`],
    [`PSL(2,64)`], [`262,080`], [`3`], [`257,394`], [`67,457,819,520`], [`36 / 319`], [`253,217 / 3,822 / 0`],
    [`PSL(2,81)`], [`265,680`], [`3`], [`261,072`], [`69,361,608,960`], [`136 / 390`], [`257,231 / 3,315 / 0`],
    [`PSL(2,83)`], [`285,852`], [`3`], [`282,320`], [`80,701,736,640`], [`106 / 556`], [`278,709 / 2,947 / 2`],
    [`PSL(2,89)`], [`352,440`], [`3`], [`348,292`], [`122,752,032,480`], [`229 / 383`], [`343,579 / 4,101 / 0`],
    [`PSL(3,5)`],  [`372,000`], [`4`], [`350,174`], [`130,264,728,000`], [`277 / 269`], [`348,300 / 1,328 / 0`],
    [`M_22`],      [`443,520`], [`5`], [`412,588`], [`182,991,029,760`], [`124 / 217`], [`411,180 / 1,067 / 0`],
    [`PSL(2,97)`], [`456,288`], [`3`], [`451,464`], [`205,997,605,632`], [`214 / 699`], [`444,760 / 5,781 / 10`],
    [*Band (8/8)*], [—], [—], [*`2,606,486`*], [*`919,466,060,352`*], [*`1,312 / 3,300`*], [*`2,576,570 / 25,292 / 12`*],
    [*Cum. (47/47)*], [*`<500k`*], [—], [*`4,388,905`*], [*`1,136,525,231,412`*], [—], [(`missed = 0`)],
  ),
  caption: [Exact MITM $Q$-orbit decomposition from `simple_p14_engine.c` (`Theta(4) = 0`, `missed = 0` for all groups).]
)

#figure(
  table(
    columns: 6,
    stroke: 0.5pt + luma(160),
    inset: 3.1pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, left),
    [*Atom Regime*], [*Topos*], [$n$], [$|V(A)|$], [*`sols`*], [*Search Nodes / Notes*],
    [`k=6 {0,6} {C4,C8}-free`], [`41/41`], [`5..15`], [`12..32`], [`0`], [`32,730,286` at $n=15$ (`n<=4` analytic via $S(K_4)$)],
    [`k=6 {0,6} {C4,C8}-free`], [`41/41`], [`16`], [`34`], [`1`], [`250,957,873` (`k60_topo19` $tilde.eq B(19)-K_(1,3)$; $|V(G)| >= 68$)],
    [`k=6 {3,3} {C4,C8}-free`], [`37/37`], [`3, 4`], [`6, 8`], [`1, 1`], [`k63_topo0` ($C_6$) and `k63_topo4` ($Theta(3,3,3)$) only],
    [`k=6 {3,3} {C4,C8}-free`], [`37/37`], [`5..15`], [`10..30`], [`0`], [`36,831,571` at $n=15$ (`11` consecutive empty orders)],
    [`k=6 {3,3} {C4,C8}-free`], [`37/37`], [`16`], [`32`], [`4`], [`74,560,040` (`k63_topo36` $tilde.eq B(19)-C_6$; `c6 = 12`)],
    [`k=6 {0,6} {C4,C8,C16}-free`], [`41/41`], [`16, 17`], [`34, 36`], [`0, 0`], [`250,978,933` (`16`), `2,099,365,013` (`17`) $=>$ $|V(A)| >= 38$],
    [`k=6 {3,3} {C4,C8,C16}-free`], [`37/37`], [`16..18`], [`32..36`], [`0`], [`205.5M`, `1.238B`, `8,352,896,408` (`n=18`) $=>$ $|V(A)| >= 38$],
  ),
  caption: [Post-audit C99/OpenMP $6$-attachment bipartite atom exhaustions (`atom_p14_engine.c`, $767.01$ s full run).]
)
