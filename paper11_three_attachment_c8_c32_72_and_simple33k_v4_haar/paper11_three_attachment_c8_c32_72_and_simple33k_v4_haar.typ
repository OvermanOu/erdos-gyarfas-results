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
  #text(size: 13.4pt, weight: "bold")[Analytic $3$-Attachment Bipartite $C_8$ Bounds ($|V(G)| >= 62$), Symmetry-Halved $C_(32)$ Bipartite Bounds ($|V(G)| >= 72$, Garcia $<= 19$), Universal $V_4$/$C_3$ Lifting, and Complete Exhaustion of Finite Simple Groups $|Q| < 34{,}440$]
  #v(0.45em)
  #text(size: 11pt)[OvermanOu (`ad110158@gmail.com`)] \
  #text(size: 9.5pt, fill: luma(80))[November 30, 2026]
]

#v(0.65em)
#block(inset: (x: 1.4em))[
  #text(size: 9.3pt)[
    *Abstract.* We establish four decisive advances toward the Erdős–Gyárfás $2^k$-cycle conjecture across cyclic $3$-edge-cut atoms, $2$-edge-cut $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite gadgets, $V_4$/$C_3$ metabelian Haar graphs, and finite simple quotients. First, an exact $3$-attachment bipartite defect point-graph identity ($C_8(A) = C_4(Q) - sum_(e in E_3)(lambda(e) - 1)$) together with an injective kite map $E_3^((lambda=3)) arrow.hook E_3^((lambda=2))$ and certified source–target triangle disjointness ($e_3 <= floor(6(n-2)\/5)$) eliminates $n <= 14$ analytically, proving *$|V(A)| >= 31$* and *$|V(G)| >= 62$* for every bridgeless non-cyclically-$4$-edge-connected $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite cubic graph. Second, $0 <-> 1$ endpoint-reversal symmetry halving atop Paper X's $2$-DFS C99/OpenMP engine (`stretch_p11_engine.c`, `failed = 0, overflows = 0, vc_sols = 0`) certifies *$max S(K) >= 35$* (`C32_Bip_m3_M33`, pushing non-$3$-edge-connected bipartite minimal counterexamples to *$|V(G)| >= 72 > 66$*) and *$max S(K) >= 39$* for $min S(K) >= 17$ (`C32_Bip_m17_M37`), yielding the *unconditional bridgeless bipartite Garcia inequality* $max S(H) > 2 min S(H)$ for all *$min S(H) <= 19$* ($|V(G)| >= 80$ at port distance $>= 19$). Third, we close exponent-$2$-action ($V_4$) metabelian quotients across unrestricted Case $0$ (including arbitrary $2$-groups via `W_V4`) and $O_2(V) = 1$ Cases $1$–$4$ (`20/20` universal mixed-order tuples & `3,376/3,376` odd ratios atop the `p2gg` $L <= 12$ barrier; `162/162` canonical $C_2 times C_r$ combinations) plus both Cayley orbits of non-split $C_3$-action. Fourth, `simple_p11_engine.c` proves normal-closure simplicity and exhausts *all* $8$ finite simple groups $10{,}000 <= |Q| < 33{,}000$ — including Suzuki *$"Sz"(8)$*, *$"PSp"_4(3)$*, *$"PSL"_3(4)$*, and *$"PSL"_2(32)$* — across *`166,084` $Q$-orbits (`4,093,330,896` generating pairs)* with *`0` missed orbits*, completing all *`24/24`* finite simple groups $|Q| < 34{,}440$.
  ]
]
#v(0.5em)

= Main Theorems

#theorem(title: [1.1 — $3$-Attachment Bipartite Defect $C_8(A)$ Identity & $|V(G)| >= 62$])[
  Let $A = (V_0 union.sq V_1, E)$ be an inclusion-minimal $\{C_4, C_8\}$-free bipartite $3$-attachment cubic atom on $2n + 1$ vertices ($|V_0| = n+1$, $3$ ports in $V_0$, point graph $Q = (V_1, E_3 union.sq E_"port")$). Then $C_8(A) = C_4(Q) - sum_(e in E_3)(lambda(e) - 1)$, so $2 C_8(A) = sum_(e in E_3) binom(lambda(e)-3, 2) + sum_(p in.not E_3) binom(lambda(p)-1, 2) - frac(n^2 - 13n + 30 - sum a_v^2, 2)$ across all $5$ port-graph topologies ($sum a_v^2 in \{6,8,10,12\}$). When $C_8(A) = 0$, every $e in E_3$ has $lambda(e) <= 3$, $phi : E_3^((lambda=3)) arrow.hook E_3^((lambda=2))$ is injective ($e_2 >= e_3$), and certified source–target triangle disjointness ($cal(T)_"src" inter cal(T)_"tgt" = emptyset$) enforces $5/6 dot e_3 <= n - 2$, eliminating $n <= 14$ ($14 < 17$) and proving *$|V(A)| >= 31$*, *$|V(G)| >= 62$*.
]

#theorem(title: [1.2 — Symmetry-Halved $C_(32)$ Bipartite Stretch $>= 35, 39$ & Garcia $min S <= 19$])[
  In the $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite class (`stretch_p11_engine.c`, `failed = 0, overflows = 0, vc_sols = 0`): \
  (a) **`C32_Bip_m3_M33`:** Every $K^+$-$3$-connected bipartite atom satisfies $max S(K) >= 35$ ($H^+$ non-$3$-connected $>= 37$, $k$-atom series $>= 36k - 1$), forcing every non-$3$-edge-connected $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite cubic graph to have *$|V(G)| >= 72 > 66$*. \
  (b) **`C32_Bip_m17_M37`:** Every $K^+$-$3$-connected bipartite atom with $min S(K) >= 17$ satisfies $max S(K) >= 39$. By bipartite $0$–$1$ odd parity ($k_0 = k_1 = 1$), inclusion-minimal $2$-edge-cut decomposition ($C_2^+$, $3$-connected), and Menger's theorem ($d_1 + d_2 in \{0, >= 2\}$), *every* bridgeless $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite $2$-attachment cubic gadget $H$ with *$min S(H) <= 19$* satisfies *$max S(H) > 2 min S(H)$* (and $|V(G)| >= 80$ at port distance $>= 19$).
]

#theorem(title: [1.3 — Universal $V_4$-Metabelian & Dual-Orbit Non-Split $C_3$-Action Theorem])[
  Every $2$-generated non-abelian metabelian quotient $Q = V times.r_alpha A$ with $alpha(A)^2 = 1$ satisfying either unrestricted Case $0$ (`0, 2a_1, 2a_2` distinct, covering arbitrary $2$-groups and infinite lattices via `W_V4`) or $O_2(V) = 1$ in Case $1$ ($A = C_2 times C_2$, `p2gg` $L <= 12$ barrier $= 0$, `20/20` canonical $max|d_(X Y Z)| <= 4$, `3,376/3,376` odd ratios) and Case $2/3/4$ ($A = C_2 times C_r$, `162/162` canonical $max|d_(X Y Z)| <= 6, max|d v| <= 6$) either reduces to Paper VI/X ($|"im"(alpha)| <= 2$) or admits an exact $Theta(8)/Theta(16)$. For non-split $C_3$-action ($Phi_3(omega) = 0$), `W_C3` and `W_C3_ORB2` unconditionally close both $S_3$-Cayley orbits `(1, 1, w)` and `(1, w, w^2)` across arbitrary kernel parity/rank.
]

#theorem(title: [1.4 — Exhaustive Closure of All $24/24$ Finite Simple Groups $|Q| < 34{,}440$])[
  `simple_p11_engine.c` proves simplicity and exhausts all $8$ non-abelian finite simple groups $10{,}000 <= |Q| < 33{,}000$ (`166,084` $Q$-orbits, `4,093,330,896` pairs, `total_missed = 0`), completing with Papers VI & X all `24/24` simple groups $|Q| < 34{,}440$ (`217,583` orbits, `4,427,696,388` pairs), plus $O_2=1$ lifts up to $FF_3^(65) times.r "Sz"(8)$ (`36` digits, `128`-cycle).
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
    [`PSL(2,29)`], [`12,180`], [`11,650`], [`141,897,000`], [`247`], [`10,960`], [`407 / 36`],
    [`PSL(2,31)`], [`14,880`], [`14,270`], [`212,337,600`], [`388`], [`13,266`], [`604 / 12`],
    [`A_8`], [`20,160`], [`14,896`], [`300,303,360`], [`109`], [`14,644`], [`143 / 0`],
    [`PSL(3,4)`], [`20,160`], [`17,424`], [`351,267,840`], [`425`], [`16,737`], [`262 / 0`],
    [`PSL(2,37)`], [`25,308`], [`24,582`], [`622,121,256`], [`136`], [`22,909`], [`1,496 / 41`],
    [`PSp(4,3)`], [`25,920`], [`23,010`], [`596,419,200`], [`179`], [`22,195`], [`636 / 0`],
    [`Sz(8)`], [`29,120`], [`28,602`], [`832,890,240`], [`524`], [`26,212`], [`1,865 / 1`],
    [`PSL(2,32)`], [`32,736`], [`31,650`], [`1,036,094,400`], [`94`], [`28,126`], [`3,367 / 63`],
    [*Total (8/8)*], [—], [*`166,084`*], [*`4,093,330,896`*], [*`2,102`*], [*`155,049`*], [*`8,780 / 153`*],
  ),
  caption: [Exact $Q$-orbit decomposition from `simple_p11_engine.c` (`Theta(4) = 0`, `missed = 0` for all $8$ groups).]
)

#figure(
  table(
    columns: 6,
    stroke: 0.5pt + luma(160),
    inset: 3.5pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, left),
    [*Regime*], [$V=C$], [`C1_C1 / C1_SAME`], [`cross_pm`], [`cross [d1/d2/d3/d4]`], [`same_pm [d1/d2/d3/d4]`],
    [`Sym_Parity_C32_Bip_m3_M27`], [`81 / 0`], [`2,247 / 153,124`], [`103,479`], [`[100,756/2,723/0/0]`], [`199,183 [177,683/21,489/11/0]`],
    [`C32_Bip_m3_M33`], [`125 / 0`], [`38,070 / 4,949,916`], [`627,900`], [`[569,585/58,287/28/0]`], [`1,537,991 [872,205/658,806/6,980/0]`],
    [`C32_Bip_m17_M37`], [`66 / 0`], [`53,105 / 16,810,808`], [`438,055`], [`[410,420/27,635/0/0]`], [`2,486,674 [1,091,216/1,329,601/65,854/3]`],
  ),
  caption: [Symmetry-halved $2$-DFS C99/OpenMP counts (`failed = 0, overflows = 0`, `stretch_p11_engine.c`).]
)
