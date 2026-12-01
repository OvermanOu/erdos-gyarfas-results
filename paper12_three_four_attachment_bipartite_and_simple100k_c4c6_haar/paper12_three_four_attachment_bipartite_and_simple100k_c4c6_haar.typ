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
  #text(size: 13.4pt, weight: "bold")[Exact Sharp $3$-Attachment and $4$-Attachment Bipartite Cubic Atom Bounds ($|V(G)| >= 74, 72, 86, 80$), Generic Cyclotomic $U_(Phi_4, 2)$/$U_(Phi_6, 2)$ Lifting, and Exhaustion of All Finite Simple Groups $|Q| < 100{,}000$]
  #v(0.45em)
  #text(size: 11pt)[OvermanOu (`ad110158@gmail.com`)] \
  #text(size: 9.5pt, fill: luma(80))[December 1, 2026]
]

#v(0.65em)
#block(inset: (x: 1.4em))[
  #text(size: 9.3pt)[
    *Abstract.* We push both the structural minimal-counterexample frontier and the group-theoretic Haar-graph frontier for the Erdős–Gyárfás $2^k$-cycle conjecture. First, using unlabeled-vertex contiguous-prefix symmetry breaking atop an OpenMP/MRV bipartite hypergraph solver (`atom_p12_engine.c`, double-checked against unsymmetrized brute force), we establish the *exact sharp minimum orders* of $\{C_4, C_8\}$-free $3$-attachment ($5$ port topologies) and cyclically-$4$-edge-connected minimal $4$-attachment ($k_0 = k_1 = 2$, $9$ port topologies; point-graph $C_8(A) = C_4(Q(A)) - sum_(e in E_T(A)) (lambda_Q(e) - 1)$) bipartite cubic atoms: *$|V(A)| = 37$* (`3K2` only, realized by $B(19;\{0,1,8\})-v$) and *$|V(A)| = 36$* (`topo8_2K2_33` only, realized by $B(19;\{0,1,8\})-K_2$), forcing *$|V(G)| >= 74$* ($lambda_c = 3$) and *$|V(G)| >= 72$* ($lambda_c = 4$). For $\{C_4, C_8, C_(16)\}$-free atoms, exact exhaustion through $n = 20$ ($41$ vertices, $3$-attachment, $361.3$M nodes) and $n = 19$ ($38$ vertices, $4$-attachment, $287.8$M nodes) yields `sols = 0`, proving *$|V(G)| >= 86$* and *$|V(G)| >= 80$* and showing with Paper XI that every bridgeless $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite cubic graph on $<= 70$ vertices is cyclically $5$-edge-connected. Second, we prove generic norm-$1$ cyclotomic lifting across all generating orbits of $U_(Phi_4, 2) = ZZ[i]^2 times.r_i ZZ^2$ and $U_(Phi_6, 2) = ZZ[zeta_6]^2 times.r_(zeta_6) ZZ^2$ outside explicit finite obstruction sets $cal(B) = "ker_pure" union "ker_mixed"$ (verified with explicit finite-characteristic counterexamples and non-split $2$-cocycle / char-$2$/$3$/$5$ / $2$-group $V_4$ controls). Third, `simple_p12_engine.c` proves normal-closure simplicity and exhausts all $7$ finite simple groups $33{,}000 <= |Q| < 100{,}000$ — including *$"PSU"_3(4)$* and sporadic *$M_(12)$* — across *`391,204` $Q$-orbits (`25,259,205,672` pairs)* with *`0` missed orbits*, completing all *`31/31`* finite simple groups $|Q| < 100{,}000$.
  ]
]
#v(0.5em)

= Main Theorems

#theorem(title: [1.1 — Sharp $\{C_4, C_8\}$-Free $3$- and $4$-Attachment Bipartite Bounds ($|V(G)| >= 74, 72$)])[
  For any minimum cyclic edge-cut $F$ of size $k in \{3, 4\}$ in a $\{C_4, C_8\}$-free bipartite cubic graph: \
  (a) *$k = 3$:* Cut balance $3(|V_0| - |V_1|) = k_0 - k_1$ forces $\{k_0, k_1\} = \{0, 3\}$ (`5` port topologies). Exact exhaustion proves `sols = 0` for all $n <= 17$ ($|V(A)| <= 35$); at $n = 18$ ($|V(A)| = 37$), only `3K2` admits solutions (`B(19;{0,1,8}) - v`), forcing *$|V(G)| >= 74 > 66$*. \
  (b) *$k = 4$ (cyclically $4$-edge-connected minimal):* No vertex of $A$ lies on $>= 2$ cut edges (else deleting it leaves a forest $|partial(U')| = |U'| + 2c <= 3 => |U| = 2$ acyclic or a cyclic $<= 3$-edge cut), forcing $k_0 = k_1 = 2$ and `9` canonical port topologies (`C_8(A) = C_4(Q(A)) - sum_(e in E_T(A)) (lambda_Q(e) - 1)`). Exact exhaustion proves `sols = 0` for all $n <= 17$ ($|V(A)| <= 34$); at $n = 18$ ($|V(A)| = 36$), only `topo8_2K2_33` admits solutions (`B(19;{0,1,8}) - K_2`), forcing *$|V(G)| >= 72 > 66$*.
]

#theorem(title: [1.2 — $\{C_4, C_8, C_(16)\}$-Free Atom Frontier ($|V(G)| >= 86, 80$) & Cyclic $5$-Connectivity])[
  Enforcing exact `has_any_c16` rejection across all topologies yields `sols = 0` for $3$-attachment atoms through $n = 20$ ($|V(A)| <= 41$, $361,306,117$ nodes, `66.189 s`) and for $4$-attachment atoms through $n = 19$ ($|V(A)| <= 38$, $287,804,744$ nodes, `38.623 s`). Hence *$|V(A)| >= 43$ ($|V(G)| >= 86$)* for $lambda_c = 3$ and *$|V(A)| >= 40$ ($|V(G)| >= 80$)* for $lambda_c = 4$. Combined with Paper XI's $2$-attachment bound $|V(G)| >= 72$, *every bridgeless $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite cubic graph on $<= 70$ vertices is cyclically $5$-edge-connected.*
]

#theorem(title: [1.3 — Generic Norm-$1$ Cyclotomic Lifting for $U_(Phi_4, 2)$ and $U_(Phi_6, 2)$])[
  Across all $2$ generating orbits of $C_4$ (`(0,1), (1,2)`) and all $3$ generating orbits of $C_6$ (`(0,1), (1,2), (1,3)`), `W_C4_01`, `W_C4_12` ($L = 8$) and `W_C6_01`, `W_C6_12`, `W_C6_13` ($L = 16$) evaluate in $U_(Phi_m, 2)$ with all $(d u, d v) = (0, 0)$ differences equal to norm-$1$ units times $[x_1, x_2]$. Thus *any* non-abelian metabelian extension $1 -> V -> G -> A -> 1$ factoring its action through $Phi_m(zeta_m) = 0$ whose quotient kernel $ker(ZZ^2 -> A)$ avoids $cal(B) = "ker_pure" union "ker_mixed"$ (e.g., $"ord"_A(a_1) >= 4$ on `C4 (0,1)`) admits a simple power-of-$2$ Haar cycle unconditionally across every characteristic and split/non-split extension (verified on char-$2$/$3$/$5$ and non-split $(ZZ\/4ZZ)[i]^2$ $2$-cocycle controls, plus non-semisimple $FF_2[V_4]^2 times.r V_4$).
]

#remark(title: [Finite-Characteristic Obstructions])[
  Both `ker_pure` and `ker_mixed` belong to $cal(B)$: `W_C4_01` collides on $FF_2[x]\/(x^2+1) times.r (C_2 times ZZ)$ (`CE1`) via $(2, 0) in "ker_mixed"$ and on $FF_5 times.r (C_3 times ZZ)$ (`CE2`, $i equiv 2 mod 5$) via $(3, 0) in "ker_mixed"$. We also verify `16` split torsion-free $ZZ[zeta_m]^2$ boundary quotient realizations.
]

#theorem(title: [1.4 — Exhaustive Closure of All $31/31$ Finite Simple Groups $|Q| < 100{,}000$])[
  `simple_p12_engine.c` (`MAXN = 100000`) proves simplicity and exhausts all $7$ finite simple groups $33{,}000 <= |Q| < 100{,}000$ (`391,204` $Q$-orbits, `25,259,205,672` pairs, `total_missed = 0`), completing with Papers VI, X & XI all `31/31` finite simple groups $|Q| < 100{,}000$ (`608,787` orbits, `29,686,902,060` pairs, `0` missed), plus $O_2 = 1$ lifts $FF_3^(12) times.r M_(12)$ (`128`-cycle), $FF_3^(65) times.r "PSU"_3(4)$ (`128`-cycle), and $FF_5^(42) times.r "PSL"_2(41)$ (`256`-cycle).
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
    [`PSL(2,41)`], [`34,440`], [`33,460`], [`1,152,362,400`], [`502`], [`29,191`], [`3,702 / 65`],
    [`PSL(2,43)`], [`39,732`], [`38,760`], [`1,540,012,320`], [`231`], [`32,075`], [`6,384 / 70`],
    [`PSL(2,47)`], [`51,888`], [`50,714`], [`2,631,448,032`], [`425`], [`34,639`], [`15,569 / 81`],
    [`PSL(2,49)`], [`58,800`], [`56,924`], [`3,347,131,200`], [`304`], [`36,228`], [`20,280 / 112`],
    [`PSU(3,4)`], [`62,400`], [`61,068`], [`3,810,643,200`], [`351`], [`35,335`], [`25,381 / 1`],
    [`PSL(2,53)`], [`74,412`], [`72,950`], [`5,428,355,400`], [`132`], [`35,966`], [`36,772 / 80`],
    [`M_12`], [`95,040`], [`77,328`], [`7,349,253,120`], [`269`], [`30,281`], [`46,778 / 0`],
    [*Total (7/7)*], [—], [*`391,204`*], [*`25,259,205,672`*], [*`2,214`*], [*`233,715`*], [*`154,866 / 409`*],
  ),
  caption: [Exact $Q$-orbit decomposition from `simple_p12_engine.c` (`Theta(4) = 0`, `missed = 0` for all $7$ groups).]
)

#figure(
  table(
    columns: 6,
    stroke: 0.5pt + luma(160),
    inset: 3.5pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, left),
    [*Atom Class*], [*Topos*], [$n$], [$|V(A)|$], [*`sols`*], [*Search Nodes / Notes*],
    [`3-att {C4,C8}-free`], [`5/5`], [`17`], [`35`], [`0`], [`1,316,630` (all $n <= 17$ empty)],
    [`3-att {C4,C8}-free`], [`5/5`], [`18`], [`37`], [`>= 1`], [`877,731` (`3K2` only; `B(19)-v`)],
    [`4-att {C4,C8}-free`], [`9/9`], [`17`], [`34`], [`0`], [`7,698,240` (all $n <= 17$ empty)],
    [`4-att {C4,C8}-free`], [`9/9`], [`18`], [`36`], [`>= 1`], [`10,574,713` (`topo8` only; `B(19)-K_2`)],
    [`3-att {C4,C8,C16}-free`], [`5/5`], [`20`], [`41`], [`0`], [`361,306,117` ($|V(A)| >= 43 => |V(G)| >= 86$)],
    [`4-att {C4,C8,C16}-free`], [`9/9`], [`19`], [`38`], [`0`], [`287,804,744` ($|V(A)| >= 40 => |V(G)| >= 80$)],
  ),
  caption: [Exact C99/OpenMP bipartite $3$- and $4$-attachment atom exhaustion (`atom_p12_engine.c`).]
)
