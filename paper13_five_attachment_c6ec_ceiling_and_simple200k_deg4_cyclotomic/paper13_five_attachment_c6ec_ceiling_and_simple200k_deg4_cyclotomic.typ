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
  #text(size: 13.4pt, weight: "bold")[Exact Sharp $5$-Attachment Bipartite Bounds ($|V(G)| >= 70, 78$), the Cyclic $6$-Edge-Connectivity Ceiling ($lambda_c = g = 6$ for $|V(G)| <= 70$), Complete Degree-$4$ Cyclotomic Lifting ($Phi_5, Phi_8, Phi_(10), Phi_(12)$), and Exhaustion of All Finite Simple Groups $|Q| < 200{,}000$]
  #v(0.45em)
  #text(size: 11pt)[OvermanOu (`ad110158@gmail.com`)] \
  #text(size: 9.5pt, fill: luma(80))[December 1, 2026]
]

#v(0.65em)
#block(inset: (x: 1.4em))[
  #text(size: 9.3pt)[
    *Abstract.* We push both the structural minimal-counterexample frontier and the group-theoretic Haar-graph frontier for the Erdős–Gyárfás $2^k$-cycle conjecture. First, for cyclically-$5$-edge-connected minimal $5$-attachment bipartite cubic atoms ($k_0 = 1, k_1 = 4$, `32` canonical port topologies of which `30` are $C_4$-free, obeying the point-graph identity $C_8(A) = C_4(Q(A)) - sum_(e in E_T(A)) (lambda_Q(e) - 1)$), OpenMP/MRV hypergraph exhaustion (`atom_p13_engine.c`) proves the *exact sharp $\{C_4, C_8\}$-free minimum order* *$|V(A)| = 35$* (`sols = 0` for $n in \{5..16\}$, unique `topo28_d0_0` at $n = 17$ realized by $B(19;\{0,1,8\})-P_3$, forcing *$|V(G)| >= 70$*) and eliminates $\{C_4, C_8, C_(16)\}$-free atoms through $n = 18$ ($37$ vertices, `1,430,028,110` nodes), forcing *$|V(G)| >= 78 > 70$*. Combined with Papers X–XII and first-principles LCF verification of all three pairwise non-isomorphic `70`-vertex $(3, 10)$-cages (*Balaban*, *Harries*, *Harries–Wong*, $|"Aut"(G)| in \{80, 120, 24\}$, each containing $C_(16)$), *every bridgeless $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite cubic graph with $|V(G)| <= 70$ satisfies $g(G) = lambda_c(G) = 6$.* Second, we prove generic universal norm-$1$ cyclotomic lifting across all `16/16` generating orbits of $U_(Phi_5, 2)$, $U_(Phi_8, 2)$, $U_(Phi_(10), 2)$, and $U_(Phi_(12), 2)$ outside explicit finite obstruction sets $cal(B) = "ker_pure" union "ker_mixed"$, completing all cyclotomic rings of degree $phi(m) <= 4$ (with split char-$2$/$3$/$5$/$7$/$11$ controls, genuine non-split $2$-cocycle extensions in $(ZZ\/25ZZ)[zeta_5]^2$ and $(ZZ\/4ZZ)[zeta_8]^2$, and confirmed `ker_mixed` collisions). Third, `simple_p13_engine.c` (`MAXN = 200000`, verified small-base hashing, Lagrange $|<g_1, g_2>| > |Q|\/5$, exact Haar swap symmetry, and $C_4$-chord-avoiding walks) exhausts all $8$ non-abelian finite simple groups $100{,}000 <= |Q| < 200{,}000$ — including *$"PSU"_3(5)$* and sporadic *$J_1$* (`266` cosets from Janko's $7 times 7$ $FF_(11)$ matrices) — across *`1,173,632` $Q$-orbits (`187,372,269,000` pairs)* with *`0` missed orbits*, completing all *`39/39`* simple groups $|Q| < 200{,}000$ (*`1,782,419`* orbits, *`217,059,171,060`* pairs, zero exceptions).
  ]
]
#v(0.5em)

= Main Theorems

#theorem(title: [1.1 — Exact $5$-Attachment Parity, Sharp Bound ($|V(G)| >= 70$), and $\{C_4,C_8,C_(16)\}$-Free Bound ($>= 78$)])[
  Let $G$ be a cyclically-$5$-edge-connected bridgeless bipartite cubic graph with a minimum cyclic $5$-edge cut $F = partial(U)$ ($A = G[U]$). \
  (a) No vertex $x in U$ is incident to $d_F(x) >= 2$ cut edges (else deleting $x$ gives $|partial(U')| = 8 - 2 d_F(x) in \{2, 4\}$; forest count $|U'| + 2c <= 4$ forces $U$ acyclic, and a cycle in $U'$ violates cyclic $5$-connectivity). Cut balance forces $\{k_0, k_1\} = \{1, 4\}$, yielding `32` canonical $4$-edge port graphs (`2` port-$C_4$, `30` $C_4$-free `TOPOS_5`) obeying $C_8(A) = C_4(Q(A)) - sum_(e in E_T(A)) (lambda_Q(e) - 1)$. \
  (b) For $n in \{3, 4\}$, $3n - 5 > binom(n, 2)$ excludes $C_4$-free $k = 5$ atoms; exhaustive search gives `sols = 0` for $n in \{5..16\}$ ($|V(A)| <= 33$), and at $n = 17$ ($|V(A)| = 35$) *only `topo28_d0_0`* (`((1,2),(1,3),(4,5),(6,7))`) admits solutions (`B(19;{0,1,8}) - P_3`), forcing *$|V(G)| >= 70$*. Under additional $C_(16)$-exclusion, `sols = 0` holds through $n = 18$ ($|V(A)| = 37$, `1,430,028,110` nodes), proving *$|V(A)| >= 39$* and *$|V(G)| >= 78 > 70$*.
]

#theorem(title: [1.2 — Cyclic $6$-Edge-Connectivity Ceiling Saturation ($g(G) = lambda_c(G) = 6$ for $|V(G)| <= 70$)])[
  Every bridgeless $\{C_4, C_8, C_(16), C_(32)\}$-free bipartite cubic graph $G$ with $|V(G)| <= 70$ satisfies *$g(G) = lambda_c(G) = 6$*. Indeed, Papers XI–XII eliminate $k in \{2, 3, 4\}$ ($>= 72, 86, 80$) and Theorem 1.1 eliminates $k = 5$ ($>= 78$), forcing $lambda_c(G) >= 6$. Meanwhile bipartite girth is in $\{6, 10, dots\}$ (`|V(G)| >= 14`), and exact LCF verification confirms all three pairwise non-isomorphic `70`-vertex $(3, 10)$-cages (*Balaban* $|"Aut"| = 80$, *Harries* $|"Aut"| = 120$, *Harries–Wong* $|"Aut"| = 24$; pairwise `"Iso" = 0`, girth `10`) contain explicit simple $C_(16)$ cycles. Hence $g(G) = 6$, and for any $6$-cycle $C_6 subset G$, $G - V(C_6)$ has $|V(G)| - 6 >= 8$ vertices with average internal degree $>= 3 - 6\/8 = 2.25 > 2$, forcing a cycle in $G - V(C_6)$ and thus $lambda_c(G) <= 6$.
]

#theorem(title: [1.3 — Complete Degree-$4$ Cyclotomic Closure ($Phi_5, Phi_8, Phi_(10), Phi_(12)$)])[
  Across all `16` canonical $S_3 times "Aut"(C_m)$ generating orbits of $m in \{5, 8, 10, 12\}$ ($2 + 4 + 4 + 6$ orbits), explicit universal $Theta(16)$ witnesses evaluate in $U_(Phi_m, 2) = ZZ[zeta_m]^2 times.r_(zeta_m) ZZ^2$ with all $(d u, d v) = (0, 0)$ differences equal to norm-$1$ units times $[x_1, x_2]$. Thus every non-abelian metabelian extension factoring through a surjection $rho : A -> C_m$ satisfying $Phi_m(zeta_m) = 0$ whose canonical orbit kernel $ker(ZZ^2 -> A)$ avoids $cal(B) = "ker_pure" union "ker_mixed"$ contains a simple *`32`-cycle* (via branch concatenation `01`) across every characteristic and split/non-split extension. With Papers X–XII, this closes all cyclotomic rings of degree $phi(m) <= 4$.
]

#theorem(title: [1.4 — Exhaustive Closure of All $39/39$ Finite Simple Groups $|Q| < 200{,}000$])[
  `simple_p13_engine.c` (`MAXN = 200000`, `MAXD = 272`) exhausts all `8` finite simple groups $100{,}000 <= |Q| < 200{,}000$ (`1,173,632` $Q$-orbits, `187,372,269,000` generating pairs, `total_missed = 0`, every orbit closing at $L <= 64$), completing with Papers VI and X–XII all **`39/39` non-abelian finite simple groups $|Q| < 200{,}000$** (`1,782,419` orbits, `217,059,171,060` pairs, zero exceptions), plus full-order $O_2 = 1$ semidirect lifts $FF_(11)^7 times.r J_1$ (`13` digits, `256`-cycle), $FF_3^9 times.r A_9$ (`10` digits, `128`-cycle), and $FF_3^(126) times.r "PSU"_3(5)$ (`66` digits, `128`-cycle).
]

= Exact Computational Censuses

#figure(
  table(
    columns: 7,
    stroke: 0.5pt + luma(160),
    inset: 3.3pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, center, center),
    [*Simple Group*], [*Order*], [`base_len`], [*Orbits*], [*Gen Pairs*], [$Theta(8) / Theta(16)$], [$Theta(32) / Theta(64)$],
    [`PSL(2,59)`], [`102,660`], [`3`], [`100,780`], [`10,346,074,800`], [`67 / 314`], [`100,278 / 121`],
    [`PSL(2,61)`], [`113,460`], [`3`], [`111,458`], [`12,646,024,680`], [`59 / 268`], [`110,962 / 169`],
    [`PSU(3,5)`],  [`126,000`], [`3`], [`116,898`], [`14,729,148,000`], [`71 / 146`], [`116,681 / 0`],
    [`PSL(2,67)`], [`150,348`], [`3`], [`148,032`], [`22,256,315,136`], [`39 / 221`], [`147,575 / 197`],
    [`J_1`],       [`175,560`], [`3`], [`174,492`], [`30,633,815,520`], [`128 / 418`], [`173,842 / 104`],
    [`PSL(2,71)`], [`178,920`], [`3`], [`176,230`], [`31,531,071,600`], [`265 / 681`], [`174,960 / 324`],
    [`A_9`],       [`181,440`], [`7`], [`154,030`], [`27,947,203,200`], [`196 / 237`], [`153,583 / 14`],
    [`PSL(2,73)`], [`194,472`], [`3`], [`191,712`], [`37,282,616,064`], [`153 / 376`], [`190,807 / 376`],
    [*Total (8/8)*], [—], [—], [*`1,173,632`*], [*`187,372,269,000`*], [*`978 / 2,661`*], [*`1,168,688 / 1,305`*],
  ),
  caption: [Exact $Q$-orbit decomposition from `simple_p13_engine.c` (`Theta(4) = Theta(128) = 0`, `missed = 0` for all $8$ groups).]
)

#figure(
  table(
    columns: 6,
    stroke: 0.5pt + luma(160),
    inset: 3.3pt,
    fill: (x, y) => if y == 0 { luma(240) },
    align: (left, center, center, center, center, left),
    [*Atom Regime*], [*Topos*], [$n$], [$|V(A)|$], [*`sols`*], [*Search Nodes / Notes*],
    [`5-att {C4,C8}-free`], [`30/30`], [`5..16`], [`11..33`], [`0`], [`38,174,927` at $n = 16$ ($n=3,4$ impossible analytically)],
    [`5-att {C4,C8}-free`], [`30/30`], [`17`], [`35`], [`>= 1`], [`210,312,367` (`topo28_d0_0` only; `B(19)-P_3`; $|V(G)| >= 70$)],
    [`5-att {C4,C8,C16}-free`], [`30/30`], [`17`], [`35`], [`0`], [`217,316,953` (`11.376 s`)],
    [`5-att {C4,C8,C16}-free`], [`30/30`], [`18`], [`37`], [`0`], [`1,430,028,110` ($|V(A)| >= 39 => |V(G)| >= 78$)],
  ),
  caption: [Exact C99/OpenMP bipartite $5$-attachment atom exhaustion (`atom_p13_engine.c`).]
)
