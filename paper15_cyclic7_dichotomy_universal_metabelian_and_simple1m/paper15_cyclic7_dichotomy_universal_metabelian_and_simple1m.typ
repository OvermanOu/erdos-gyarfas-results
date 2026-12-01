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

#align(center)[
  #text(size: 13.0pt, weight: "bold")[Exact $7$-Attachment Bipartite Bounds, Cyclic $7$-Edge Cut Dichotomy ($|V(G)| <= 70, 72, 74$), Universal Two-Generator Metabelian Bézout–Nakayama Theorem, and Exhaustion of All $56/56$ Finite Simple Groups $|Q| < 1{,}000{,}000$]
  #v(0.45em)
  #text(size: 11pt)[OvermanOu (`ad110158@gmail.com`)] \
  #text(size: 9.5pt, fill: luma(80))[December 2, 2026]
]

#v(0.65em)
#block(inset: (x: 1.4em))[
  #text(size: 9.3pt)[
    *Abstract.* We push both the minimal-counterexample structural frontier and the group-theoretic Haar-graph frontier to landmark thresholds. First, for minimal cyclic $7$-edge cuts $F = partial(U)$ in bridgeless $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite cubic graphs under $lambda_c(G) >= 6$, we prove that any matching shore $A = G[U]$ has unique cut-degree parity $\{2, 5\}$, classify all `196` simple port topologies (`18` with $C_4$ forced to lift to $C_8$, `178` $C_4$-free, `0` at $n = 4$), and verify all `178/178` point-graph $C_8(A)$ identities. Exhaustive OpenMP/MRV search (`atom_p15_engine.c`) proves exact sharp $\{C_4, C_8\}$-free matching bound *$|V(A)| >= 31$* (`sols = 0` for $n = 4..14$; unique hit `k7_topo105` at $n = 15$, `31v`, `207,864,872` nodes, explicitly isomorphic to $B(19;\{0,1,8\})-(C_6+v_"ext")$), and eliminates $\{C_4, C_8, C_(16)\}$-free matching shores through `35` vertices (`n=17`, `14,014,983,278` nodes, forcing *$|V(A)| >= 37$*). Hence **zero matching cyclic $7$-edge cuts exist for $|V(G)| <= 72$** (forcing $|V(G)| >= 74$), and for $|V(G)| <= 70$ every minimal cyclic $7$-edge cut is non-matching with a side isomorphic to $C_6 + e$ (`7v`) or $Theta(3,3,3) + e$ (`9v`). Second, inside the free metabelian Cayley–Haar module $M_2$ over $ZZ[x, y]$, four $M_2$-closed doubled-$Theta$ witnesses `W0..W3` and `W16` generate an `84`-element union difference box ($Delta_"sym"$: `42` $plus.minus$ pairs in $[-5, 5]^2$ without `(0, 0)`) backed by *`18/18` explicit $ZZ[x, y]$ polynomial identities* (`721` terms, `max|c| = 5488`, `star_mask = 9`), resolving **every** $2$-generator metabelian group (including abelian groups and class $<= 3$ nilpotent groups) whose abelianization avoids $Delta_"sym"$ into a simple `16`-, `32`-, or `64`-cycle. Third, an enhanced 9-target $L in \{32, 64, 128\}$ MITM C99/OpenMP engine (`simple_p15_engine.c`) closes Hurwitz $(2,3,7)$ orbits and exhausts all `9/9` finite simple groups $500{,}000 <= |Q| < 1{,}000{,}000$ — incl. sporadic *$J_2$* and *$"PSp"_4(4)$* — across *`6,381,796` orbits (`4,852,206,519,984` pairs, `0` missed)*, completing the full *`56/56` $|Q| < 1{,}000{,}000$ milestone (`10,770,701` orbits, `5,988,731,751,396` pairs)* alongside massive non-solvable `256`-cycle lifts up to `101` digits ($FF_2^(315) times.r J_2$, and `O_2 = 1` for $FF_3^(102) times.r "PSL"_2(101)$).
  ]
]
#v(0.5em)

= Main Theorems

#theorem(title: [1.1 — $k = 7$ Port Classification, Sharp $|V(A)| >= 31, 37$ Bounds, and Cyclic $7$-Edge Cut Dichotomy])[
  Let $G$ be a bridgeless $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite cubic graph with $lambda_c(G) >= 6$, and let $F = partial(U)$ be any minimal cyclic $7$-edge cut with shores $A = G[U]$ and $bar(A) = G[bar(U)]$. \
  (a) Both $A$ and $bar(A)$ are connected. Any non-matching shore ($max d_F >= 2$) has a vertex with two cut edges and is isomorphic to $C_6 + e$ (`7` vertices) or $Theta(3,3,3) + e$ (`9` vertices). Any matching shore ($d_F <= 1$) satisfies $|V_1(A)| - |V_0(A)| = 1$ (without loss of generality) and unique cut-degree parity $\{k_0, k_1\} = \{2, 5\}$, giving `196` canonical simple port topologies (`18` with port-$C_4$ lifting to $C_8$, `178` $C_4$-free with `0` at $n = 4$), all satisfying `178/178` point-graph identities $C_8(A) = C_4(Q(A)) - sum_(e in E_T(A)) (lambda_Q(e) - 1)$. \
  (b) Excluding $\{C_4, C_8\}$, `atom_p15_engine.c` proves `sols = 0` for $n = 4..14$ (`9..29v`; `27,903,093` nodes at $n = 14$) and uniquely hits **`k7_topo105`** at $n = 15$ (`31v`, `207,864,872` nodes, `9.419 s`), explicitly isomorphic via $phi = [0, 1, 2, 9, 14, 8, 6, 11, 10, 12, 7, 13, 3, 4, 5]$ to **$B(19; \{0, 1, 8\}) - (C_6 + v_"ext")$** (`c6 = 11`, containing a $C_(16)$). \
  (c) Excluding $C_(16)$ forces `sols = 0` at $n = 15$ (`31v`, `208,119,040` nodes, `9.223 s`), $n = 16$ (`33v`, `1,672,993,364` nodes, `84.034 s`), and $n = 17$ (`35v`, `14,014,983,278` nodes, `720.511 s`), forcing $|V(A)| >= 37$. Hence **zero matching cyclic $7$-edge cuts occur for $|V(G)| <= 72$** ($|V(G)| >= 37 + 37 = 74$), and when $|V(G)| <= 70$ every minimal cyclic $7$-edge cut has a side isomorphic to $C_6 + e$ or $Theta(3, 3, 3) + e$.
]

#theorem(title: [1.2 — Universal Two-Generator Metabelian Bézout Theorem over $ZZ[x, y]$])[
  Let $G = chevron.l a, b chevron.r$ be **any** $2$-generator metabelian group ($G'' = 1$, including abelian groups and every $2$-generator group of nilpotency class $<= 3$; arbitrary finite or infinite rank, characteristic, torsion, reducibility, or splitting) whose abelianization $A = G/G'$ avoids the `84`-element symmetric difference box $Delta_"sym"$ (`42` $plus.minus$ pairs in $[-5, 5]^2$ without `(0, 0)`). Then $"BiCay"(G; \{1, a, b\})$ contains a simple cycle of length **`16`, `32`, or `64`**: if all four $M_2$-closed doubled-$Theta$ witnesses (`W0, W1, W2` of length `64`, `W3` of length `32`) suffer vertex collisions via non-unit polynomials $p_(j, b_j) in I = "Ann"_(ZZ[x^(plus.minus 1), y^(plus.minus 1)])(a b a^(-1) b^(-1))$, the `18/18` verified $ZZ[x, y]$ identities (`721` terms, `max|c| = 5488`) either express $x^(s_a) y^(s_b) in chevron.l p_(j, b_j) chevron.r$ (`15` non-star masks $=>$ $1 in I => G = A$ abelian, closing `W16` into `C_16`) or, at `star_mask = 9`, express $2, x-1, y-1 in chevron.l p_(j, b_j) chevron.r$, so $frak(m)_2 = chevron.l 2, x-1, y-1 chevron.r subset.eq I$ and the explicit identity $y dot f_(W_(16))(x, y) = 2(-(x^2+1)) + (-1)(x-1) + (-(1+x+x^2))(y-1) in frak(m)_2 subset.eq I$ directly closes `W16` into a simple `16`-cycle. Verified across all `13` quotient graphs incl. non-central unipotents, inseparable finite rings, $Phi_(11)$, infinite hyperbolic $ZZ^2$, and `Dih(C_11 times C_11)`.
]

#theorem(title: [1.3 — Complete MITM Exhaustion of All $56/56$ Finite Simple Groups $|Q| < 1{,}000{,}000$])[
  `simple_p15_engine.c` (`MAXN = 1000000`, `HALF_REC_CAP = 32768`, 9-target $L in \{32, 64, 128\}$ fallback closing Hurwitz $(2,3,7)$ pairs) exhausts all **`9/9`** simple groups $500{,}000 <= |Q| < 1{,}000{,}000$ across **`6,381,796` $Q$-orbits (`4,852,206,519,984` pairs, `total_missed = 0`)**. Combined with Papers VI–XIV, all **`56/56` CFSG non-abelian finite simple groups $|Q| < 1{,}000{,}000$** are resolved across **`10,770,701` orbits (`5,988,731,751,396` pairs, `0` missed)**, along with massive non-solvable `256`-cycle lifts (`O_2 = 1` for $FF_3^(102) times.r "PSL"_2(101)$): $FF_2^(85) times.r "PSp"_4(4)$ (`32` digits), $FF_2^(315) times.r J_2$ (`101` digits), and $FF_3^(102) times.r "PSL"_2(101)$ (`55` digits).
]

= Exact Computational Censuses

#figure(
  table(
    columns: 7,
    stroke: 0.5pt + luma(160),
    inset: 3.1pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, center, center),
    [*Simple Group*], [*Order*], [`deg` / `b`], [*Orbits*], [*Gen Pairs*], [$Theta(8)/Theta(16)$], [$Theta(32)/Theta(64)/Theta(128)$],
    [`PSL(2,101)`], [`515,100`], [`102 / 3`], [`509,818`], [`262,607,251,800`], [`0 / 7`], [`503,708 / 6,079 / 24`],
    [`PSL(2,103)`], [`546,312`], [`104 / 3`], [`540,882`], [`295,490,327,184`], [`8 / 8`], [`534,177 / 6,663 / 26`],
    [`J_2`],        [`604,800`], [`315 / 3`], [`593,158`], [`358,741,958,400`], [`10 / 23`], [`589,737 / 3,344 / 44`],
    [`PSL(2,107)`], [`612,468`], [`108 / 3`], [`606,632`], [`371,542,687,776`], [`4 / 7`], [`599,712 / 6,851 / 58`],
    [`PSL(2,109)`], [`647,460`], [`110 / 3`], [`641,330`], [`415,235,521,800`], [`4 / 6`], [`633,460 / 7,808 / 52`],
    [`PSL(2,113)`], [`721,392`], [`114 / 3`], [`714,872`], [`515,702,941,824`], [`16 / 24`], [`706,080 / 8,647 / 105`],
    [`PSL(2,121)`], [`885,720`], [`122 / 3`], [`875,920`], [`775,819,862,400`], [`0 / 1`], [`865,422 / 10,446 / 51`],
    [`PSL(2,125)`], [`976,500`], [`126 / 3`], [`968,520`], [`945,759,780,000`], [`3 / 16`], [`956,939 / 11,474 / 88`],
    [`PSp(4,4)`],   [`979,200`], [`85 / 6`],  [`930,664`], [`911,306,188,800`], [`0 / 4`], [`925,811 / 4,849 / 0`],
    [*Band (9/9)*], [—], [—], [*`6,381,796`*], [*`4,852,206,519,984`*], [*`45 / 96`*], [*`6,315,046 / 66,161 / 448`*],
    [*Cum. (56/56)*], [*`<1M`*], [—], [*`10,770,701`*], [*`5,988,731,751,396`*], [—], [(`missed = 0`)],
  ),
  caption: [Exact MITM $Q$-orbit decomposition from `simple_p15_engine.c` (`Theta(4) = 0`, `missed = 0`, `3,344.66` s).]
)

#figure(
  table(
    columns: 6,
    stroke: 0.5pt + luma(160),
    inset: 3.1pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, left),
    [*Atom Regime (`k = 7 {2, 5}`)*], [*Topos*], [$n$], [$|V(A)|$], [*`sols`*], [*Search Nodes / Notes*],
    [`{C4,C8}-free matching`], [`178/178`], [`4..13`], [`9..27`], [`0`], [`4,006,879` nodes at $n = 13$],
    [`{C4,C8}-free matching`], [`178/178`], [`14`], [`29`], [`0`], [`27,903,093` nodes (`1.227 s`)],
    [`{C4,C8}-free matching`], [`178/178`], [`15`], [`31`], [`2`], [`207,864,872` nodes (`9.419 s`); only `k7_topo105` $tilde.eq B(19)-(C_6+e)$],
    [`{C4,C8,C16}-free`], [`178/178`], [`15`], [`31`], [`0`], [`208,119,040` nodes (`9.223 s`)],
    [`{C4,C8,C16}-free`], [`178/178`], [`16`], [`33`], [`0`], [`1,672,993,364` nodes (`84.034 s`)],
    [`{C4,C8,C16}-free`], [`178/178`], [`17`], [`35`], [`0`], [`14,014,983,278` nodes (`720.511 s`) $=>$ $|V(A)| >= 37$, $|V(G)| >= 74$],
  ),
  caption: [Post-audit C99/OpenMP $7$-attachment bipartite atom exhaustions (`atom_p15_engine.c`, `826.824` s full run).]
)
