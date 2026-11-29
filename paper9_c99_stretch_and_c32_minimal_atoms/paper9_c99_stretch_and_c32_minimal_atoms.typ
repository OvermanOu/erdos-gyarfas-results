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
  #text(size: 14pt, weight: "bold")[Zero-Overflow C99/OpenMP Stretch Engine, Unconditional $min S <= 13$ Bipartite Bounds, and $\{C_4, C_8, C_(16), C_(32)\}$-Free Minimal-Counterexample Atom Order Lower Bounds]
  #v(0.45em)
  #text(size: 11pt)[OvermanOu (`ad110158@gmail.com`)] \
  #text(size: 9.5pt, fill: luma(80))[November 29, 2026]
]

#v(0.65em)
#block(inset: (x: 1.4em))[
  #text(size: 9.3pt)[
    *Abstract.* Accelerating Paper VII's `DEAD_V` elimination framework into a portable zero-overflow C99/OpenMP engine (`128`-bit bitmasks, depth-$4$ lookahead, parameterized forbidden cycle mask `forb_mask`, and exact $V = C$ MRV backtracking), we establish sharp global and minimal-counterexample stretch frontiers across eight verified regimes (`failed = 0`, `overflows = 0`, `vc_sols = 0`). In the pure $\{C_4, C_8\}$-free setting, we push $K^+$-$3$-connected internally cubic stretch to $max S(K) >= 18$ general (`>= 20` non-$3$-connected, unconditional Garcia for $min S <= 9$, and unconditional bridgeless $min S = 13 => >= 20$) and $max S(K) >= 25$ bipartite (`>= 27` non-$3$-connected, closing **every** odd bipartite threshold $min S <= 13$ unconditionally via `Bip_m13_M25` $=> >= 27 > 26$). Exploiting uncontracted hereditary cycle-freeness inside $2$-edge-cut $3$-connected atoms of a $2$-connected minimal Erdős–Gyárfás counterexample $G$, we advance $\{C_4, C_8, C_(16)\}$-free stretch to $max S(K) >= 21$ general / $>= 27$ bipartite and $\{C_4, C_8, C_(16), C_(32)\}$-free stretch to **$max S(K) >= 22$ general (`>= 24` non-$3$-connected)** and **$max S(K) >= 29$ bipartite (`>= 31` non-$3$-connected)**. Combined with Handshaking parity ($|V(H_i)|$ even), every non-$3$-edge-connected cubic minimal counterexample satisfies **$|V(G)| >= 48$ (general)** and **$|V(G)| >= 60$ (bipartite)**.
  ]
]
#v(0.5em)

= Main Theorems

Let $cal(K)_("gen"), cal(K)_("bip")$ denote the classes of $K^+$-$3$-connected internally cubic two-attachment gadgets ($deg_K (0) = deg_K (1) = 2$, $deg_K (v) = 3$ for $v in.not \{0, 1\}$, $01 in.not E(K)$) in the corresponding forbidden-cycle family.

#theorem(title: [1.1 — Global and $min S = 13$ $\{C_4, C_8\}$-free cubic gadget stretch bounds])[
  For every bridgeless simple $\{C_4, C_8\}$-free two-attachment cubic gadget $H$ of arbitrary finite order $n$: \
  (a) *General (`Gen_m2_M17`, `Gen_m13_M19`):* $max S(K) >= 18$ for all $K in cal(K)_("gen")$ ($max S(H) >= 20$ whenever $H^+$ is non-$3$-connected); Garcia's inequality $max S(H) >= 2 min S(H)$ holds unconditionally for all $min S(H) <= 9$; and every bridgeless two-attachment cubic gadget with $min S(H) = 13$ satisfies $max S(H) >= 20$ unconditionally. \
  (b) *Bipartite (`Bip_m3_M23`, `Bip_m13_M25`):* $max S(K) >= 25$ globally ($>= 27$ when $H^+$ is non-$3$-connected; Garcia unconditional for $min S <= 12$), and every bridgeless bipartite two-attachment cubic gadget with $min S(H) = 13$ satisfies **$max S(H) >= 27 > 26 = 2 min S(H)$ unconditionally**.
]

#theorem(title: [1.2 — Minimal-counterexample $\{C_4, C_8, C_(16)\}$-free and $\{C_4, C_8, C_(16), C_(32)\}$-free atom stretch])[
  Because inclusion-minimal cubic $2$-edge-cut sides $H_i subset G$ are obtained without degree-$2$ path suppression, every branching component preserves full counterexample cycle-freeness: \
  (a) *$\{C_4, C_8, C_(16)\}$-Free (`C16_Gen_m2_M20`, `C16_Bip_m3_M25`):* $max S(K) >= 21$ general ($H^+$ non-$3$-connected $>= 23$, bridgeless Garcia $min S <= 10$) and $max S(K) >= 27$ bipartite ($H^+$ non-$3$-connected $>= 29$, unconditional bridgeless Garcia $min S <= 13$, $k$-atom series $>= 28k - 1$). \
  (b) *$\{C_4, C_8, C_(16), C_(32)\}$-Free (`C32_Gen_m2_M21`, `C32_Bip_m3_M27`):* $max S(K) >= 22$ general ($H^+$ non-$3$-connected $>= 24$, bridgeless Garcia $min S <= 11$, $k$-atom series $>= 23k - 1$) and **$max S(K) >= 29$ bipartite** ($H^+$ non-$3$-connected $>= 31$, unconditional bridgeless Garcia $min S <= 14$, $k$-atom series $>= 30k - 1$).
]

#corollary(title: [1.3 — Order bounds for non-$3$-edge-connected cubic minimal counterexamples])[
  Let $G$ be a cubic $2$-connected minimal counterexample to Erdős–Gyárfás possessing a $2$-edge-cut splitting $V(G)$ into disjoint inclusion-minimal cubic sides $H_1, H_2$. By Handshaking parity, $sum_(v in V(H_i)) deg_(H_i) (v) = 3 |V(H_i)| - 2$ forces $|V(H_i)|$ even. Thus $|V(H_i)| >= 23 => |V(H_i)| >= 24$ (general) and $|V(H_i)| >= 30$ (bipartite), yielding **$|V(G)| >= 48$ (general)** and **$|V(G)| >= 60$ (bipartite)**.
]

= Exact Zero-Overflow C99/OpenMP Census

#figure(
  table(
    columns: 6,
    stroke: 0.5pt + luma(160),
    inset: 4pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, left),
    [*Regime*], [$V=C$], [`C1_C1 / C1_SAME`], [`leg1_chk` `[d1/d2/d3/d4]`], [`cross_pm`], [`same_pm` `[d1/d2/d3/d4]`],
    [`Gen_m2_M17` ($\{4,8\}$)], [`68 / 0`], [`2,534 / 54,783`], [`6,810 [923/3,079/2,724/84]`], [`60,108`], [`112,478 [68,019/41,706/2,753/0]`],
    [`Gen_m13_M19` ($\{4,8\}$)], [`16 / 0`], [`0 / 2,722`], [`380 [280/100/0/0]`], [`50`], [`33,450 [27,415/6,015/20/0]`],
    [`Bip_m3_M23` ($\{4,8\}$)], [`65 / 0`], [`4,972 / 268,870`], [`0 [-]`], [`105,966`], [`196,350 [161,576/33,006/1,768/0]`],
    [`Bip_m13_M25` ($\{4,8\}$)], [`28 / 0`], [`1,039 / 211,010`], [`0 [-]`], [`25,828`], [`182,422 [157,500/24,922/0/0]`],
    [`C16_Gen_m2_M20` ($\{4..16\}$)], [`89 / 0`], [`14,867 / 682,058`], [`15,628 [1,392/7,998/6,238/0]`], [`219,107`], [`514,988 [268,980/211,727/33,323/958]`],
    [`C16_Bip_m3_M25` ($\{4..16\}$)], [`74 / 0`], [`1,494 / 298,456`], [`0 [-]`], [`112,572`], [`284,846 [253,176/31,660/10/0]`],
    [`C32_Bip_m3_M27` ($\{4..32\}$)], [`81 / 0`], [`2,247 / 321,490`], [`0 [-]`], [`206,958`], [`398,366 [355,366/42,978/22/0]`],
    [`C32_Gen_m2_M21` ($\{4..32\}$)], [`93 / 0`], [`38,901 / 1,355,463`], [`21,433 [1,107/7,788/12,538/0]`], [`382,233`], [`710,691 [397,084/287,765/25,458/384]`],
  ),
  caption: [Deterministic depth-4 zero-overflow C99/OpenMP counts (`failed = 0`, `overflows = 0`) locked in `certificates/paper9_certificates.json`.]
)
