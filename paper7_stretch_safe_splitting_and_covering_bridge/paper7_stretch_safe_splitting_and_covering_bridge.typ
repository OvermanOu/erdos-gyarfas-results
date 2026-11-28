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
#let lemma(title: none, body) = block(
  width: 100%,
  inset: (top: 4pt, bottom: 4pt),
  [
    *Lemma#if title != none [ (#title)].* #emph(body)
  ]
)
#let proposition(title: none, body) = block(
  width: 100%,
  inset: (top: 4pt, bottom: 4pt),
  [
    *Proposition#if title != none [ (#title)].* #emph(body)
  ]
)
#let proof(title: "Proof", body) = block(
  width: 100%,
  inset: (top: 2pt, bottom: 6pt),
  [
    #emph[#title.] #body #h(1fr) $square$
  ]
)

#align(center)[
  #text(size: 14pt, weight: "bold")[Impossibility of Safe $2+2$ Vertex Splitting, Minimal-Counterexample Covering Bridge, and Bitmask Multi-Step Stretch Bounds for $\{C_4, C_8\}$-Free Cubic Gadgets]
  #v(0.45em)
  #text(size: 11pt)[OvermanOu (`ad110158@gmail.com`)] \
  #text(size: 9.5pt, fill: luma(80))[November 29, 2026]
]

#v(0.65em)
#block(inset: (x: 1.4em))[
  #text(size: 9.3pt)[
    *Abstract.* We resolve three structural fronts on general minimum-degree-$3$ and $\{C_4, C_8\}$-free cubic two-attachment graphs toward the Erdős–Gyárfás conjecture. First, we settle the local $2+2$ reduction question negatively across every finite power-of-two horizon $2^r$ ($r >= 2$): characterizing safe $r+(d-r)$ splits via components of the critical-port graph $T(v)$, proving bipartite modulo-$3$ excess conservation ($E_3(G) != 1$ and $T(v) = nothing$), and constructing $3$-connected $\{C_4, dots.c, C_(2^r)\}"-free"$ obstructions both at $E_3 = 1$ (certified at `2,909` vertices, `3/3` splits producing Type-B $C_8$) and at bipartite minimal $E_3 = 2$ (certified at `20,462` vertices, `6/6` splits producing pure Type-C $C_(16)$). Second, bypassing $|V|$-minimality, we dock two-attachment stretch directly onto global minimal-counterexample structure via a $2$-degenerate $C_(2^r)"-free"$ triangle-quotient theorem ($|V_3| > 2/3 |V|$ under pure $E_3$-minimality), a closed-form all-girth cubic density ladder $|V_3| slash |V| >= 4(g - 1) slash (5g - 3)$ (`8/11`, `20/27`, `3/4`, `36/47`), bipartite $1$-clique-sum deficit $E_3 >= 3$, and disjoint-exponent $2$-edge-cut $3$-connected atoms. Third, introducing an $O(1)$ closed-form spider/chord equivalence filter and an incremental $7$-step bitmask $3$-step `DEAD_V` engine, we push global minimal $\{C_4, C_8\}"-free"$ stretch to $max S(K) >= 16$ (non-$3$-connected $>= 18$) and $max S(K) >= 21$ bipartite (non-$3$-connected $>= 23$), and settle bridgeless bipartite $min S = 13 => max S >= 23$ and $H^+$ $3$-connected general $min S = 13 => max S >= 19$ ($min S = 12$ bridgeless $=> >= 18$).
  ]
]
#v(0.5em)

= Introduction

While Papers II–V established small-order $\{C_4, C_8\}"-free"$ gadget bounds and $max S(H) >= 8$ (bipartite $>= 9$) for arbitrary finite order $n$, closing the structural gap to general $delta(G) >= 3$ minimal counterexamples (Carr `arXiv:2605.22844`, Ducoffe–Dumitru `arXiv:2609.28594`) requires settling: (1) whether a local $2+2$ degree-4 split can preserve $\{C_4, dots.c, C_(2^r)\}"-freeness"$ via $E_3(G) = sum_(v) (deg(v) - 3)$; (2) how two-attachment stretch docks onto $2$-edge-cut atoms and girth-driven $V_3$-density without $|V|$-minimality; and (3) how high global $max S(K)$ and high-threshold $min S <= 13$ stretch can be pushed past Garcia's inequality.

== Main Results

#theorem(title: [1.1 — Safe $r+(d-r)$ splitting criterion and arbitrary-horizon $3$-connected $E_3$ obstructions])[
  Let $G$ be a simple graph with $delta(G) >= 3$ and $v in V(G)$ of degree $d >= 4$. Define the critical-port graph $T(v)$ on $N_G (v)$ joining $x, y$ whenever $G - v$ has a simple $x$–$y$ path of length $2^k - 3$ ($k >= 3$). \
  (a) *Port-Component Criterion & Mod-$3$ Conservation:* An $r + (d - r)$ split of $v$ ($r >= 2$, $d - r >= 2$) creates zero Type-B $2^k$-cycles if and only if one part is a union of connected components of $T(v)$ of size $r$; for $d = 4$, a safe $2 + 2$ split exists iff $Delta(T(v)) <= 1$ (`3 / 11` $4$-vertex classes). Moreover, if $G$ is bipartite then $sum_(V_0) (deg - 3) equiv sum_(V_1) (deg - 3) med ("mod" 3)$ and $T(v) = nothing$ identically for every vertex $v$. \
  (b) *Arbitrary-Horizon $E_3 = 1$ ($3$-Connected) & Bipartite $E_3 = 2$ Obstructions:* For **every** finite integer $r >= 2$, there exist $3$-connected $\{C_4, C_8, dots.c, C_(2^r)\}"-free"$ graphs of both types: (i) girth-$7$ with $E_3 = 1$ (`2,909`-vertex certificate `G1`, $3/3$ splits creating Type-B $C_8$); and (ii) bipartite girth-$6$ with minimal $E_3 = 2$ on opposite shores (`20,462`-vertex certificate `G2`, $H_(62)$ $3$-connected, $6/6$ splits creating pure Type-C $C_(16)$).
]

#theorem(title: [1.2 — Pure-$E_3$ triangle quotient, all-girth cubic density ladder, and connectivity docking])[
  Let $G$ be any counterexample to Erdős–Gyárfás minimal with respect to $E_3 (G)$ (or $(|V|, |E|)$). \
  (a) *Pure-$E_3$ Triangle Quotient:* $V_(>= 4)$ is independent, $V_3^((0)) = nothing$, $V_3^((1))$-triangles form vertex-disjoint units whose contraction yields a $2$-degenerate $C_(2^r)"-free"$ $4$-regular digraph quotient $D_cal(T)$ (every $k$-cycle with $s$ direction switches lifts to $2k in [2k - s, 3k - 2s]$), forcing $|V_3| >= 2|V_(>= 4)| + 1 > 2/3 |V|$ under pure $E_3$-minimality alone, with zero degree-$>= 4$ cut-vertices. \
  (b) *All-Girth Cubic Density Ladder:* Every component of $G[V_3]$ has order at least $g - 1$, giving
  $ |V_3| / |V| >= (4(g - 1)) / (5g - 3), $
  namely `8/11` ($g >= 5$), `20/27` ($g >= 6$, all bipartite), `3/4` ($g >= 7$), and `36/47` ($g >= 10$), tight on $P_(g-1)$ trees. \
  (c) *Minimal-Counterexample Covering Bridge:* Every bipartite $1$-clique-sum satisfies $E_3 (G) >= 3$ (so every bridgeless bipartite $E_3 <= 2$ graph is $2$-connected), and in every $2$-connected minimal counterexample any inclusion-minimal cubic $2$-edge-cut side $H_1$ satisfies $x_1 x_2 in.not E(H_1)$, $H_1^+ := H_1 + x_1 x_2$ $3$-connected, and $K(H_1) inter K(H_2) = nothing$ where $K(H_i) = \{k >= 3 : 2^k - 1 in S(H_i)\}$.
]

#theorem(title: [1.3 — Global and high-threshold $\{C_4, C_8\}"-free"$ cubic gadget stretch bounds])[
  Let $cal(K)$ be the hereditary class of minimal $2$-connected subcubic $\{C_4, C_8\}"-free"$ components and let $H$ be any bridgeless simple $\{C_4, C_8\}"-free"$ two-attachment cubic gadget of arbitrary finite order $n$. \
  (a) *Global General & Non-$3$-Connected:* $max S(K) >= 16$ for all $K in cal(K)$, and $max S(H) >= 18$ whenever $H^+$ is non-$3$-connected. Consequently, Garcia's inequality $max S(H) >= 2 min S(H)$ holds unconditionally for all $min S(H) <= 8$, and every $2$-edge-cut $3$-connected atom $H_1$ of Theorem 1.2 satisfies $max S(H_1) >= 16$. \
  (b) *Global Bipartite & Unconditional $min S = 13$:* For bipartite gadgets, $max S(K) >= 21$ globally (non-$3$-connected $>= 23$) and **every bridgeless bipartite gadget with $min S(H) = 13$ satisfies $max S(H) >= 23$**. Thus $max S(H) >= 2 min S(H)$ holds unconditionally for all bipartite $min S(H) <= 10$ (and $max S >= 21$ for $min S = 11$, $max S >= 23$ for $min S = 13$). \
  (c) *General $min S in \{12, 13\}$:* Unconditional bridgeless $min S(H) = 12 => max S(H) >= 18$; and when $H^+$ is $3$-connected, $min S(H) = 13 => max S(H) >= 19$ (unconditional bridgeless $min S = 13 => >= 18$).
]

= Algorithmic Architecture (`Lemma 2.0''''`) & Verified Stretch Census

To close `Global_Gen_m2_M15`, `Global_Bip_m3_M19`, `Gen_m13_M18`, and `Bip_m13_M21`, Lemma 2.0'''' combines: (1) exact $O(1)$ closed-form spider filters `cross_spider_fast_ok` and `same_spider_fast_ok` testing the `6`/`3` cycles and `5`/`3` $0$–$1$ path lengths directly; (2) incremental $7$-step bitmask DFS `fast_simple_path_lens_le7` detecting all $\{C_4, C_8\}$-creating chords in $O(1)$ per length $L$; (3) single-pass overhead/disjoint-cycle bounds `(min_oh, max_oh, max_cyc_oh)` governing all valid exit lengths $L$ from each degree-$2$ vertex $v in D_2 (G_0)$; and (4) $3$-step `DEAD_V` lookahead (`fast_dead_v_kstep`), verified bit-exact against Stage 11's full-graph reference across `344` cross spiders, `83` same spiders, and `15` exit spiders in `verify_paper7.py`.

#figure(
  table(
    columns: 6,
    stroke: 0.5pt + luma(160),
    inset: 4pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, left),
    [*Regime*], [$V=C$], [`C1_C1 / C1_SAME`], [`leg1>=20 [d1/d2/d3]`], [`cross_pm`], [`same_pm [d1/d2/d3]`],
    [`Global_Gen_m2_M11` ($>= 12$, default)], [`26 / 0`], [`0 / 0`], [`128 [122/6/0]`], [`6`], [`29 [29/0/0]`],
    [`Global_Bip_m3_M13` ($>= 15$, default)], [`20 / 0`], [`0 / 0`], [`0 [-]`], [`22`], [`10 [10/0/0]`],
    [`Global_Gen_m2_M15` ($>= 16$, `--full-stretch`)], [`52 / 0`], [`27 / 1,688`], [`2,490 [728/1,618/144]`], [`11,157`], [`21,606 [16,263/5,337/6]`],
    [`Global_Bip_m3_M19` ($>= 21$, `--full-stretch`)], [`44 / 0`], [`92 / 6,506`], [`0 [-]`], [`12,210`], [`21,724 [20,750/974/0]`],
    [`Gen_m13_M18` ($H^+$ $3$-conn $>= 19$, `--full-stretch`)], [`12 / 0`], [`0 / 78`], [`89 [82/7/0]`], [`0`], [`11,141 [10,203/938/0]`],
    [`Bip_m13_M21` ($3$-conn bip $>= 23$, `--full-stretch`)], [`15 / 0`], [`0 / 3,702`], [`0 [-]`], [`610`], [`18,322 [18,242/80/0]`],
  ),
  caption: [Exact deterministic stretch eliminations verified in `verify_paper7.py` and `--full-stretch`.]
)

= Safe Splitting Controls and Girth-Density Discharging

Theorem 1.1(b) instantiates the infinite Morgenstern/Nedela–Škoviera family via the explicit base Cayley coset graph over $ZZ_p times (ZZ_7 times.r_2 C_9)$ (`p=23` giving `G1` of `2,909` vertices with `Core B` `11v`, $C_4,C_8,C_(16)$ absent; `p=162` giving `G2` of `20,462` vertices partitioned into `63` disjoint $324$-cycles with quotient $H_(62)$ of min degree `5` and edge multiplicity `>= 54`, attaching two opposite-shore copies of `C_bip` `25v`). Meanwhile Theorem 1.2(b) sharpens every minimal counterexample's cubic density well beyond Carr's $4/7$ (`0.571`) and Ducoffe–Dumitru's $2/3$ (`0.667`) to $8/11$ (`0.727`), $20/27$ (`0.741`), $3/4$ (`0.750`), and $36/47$ (`0.766`).
