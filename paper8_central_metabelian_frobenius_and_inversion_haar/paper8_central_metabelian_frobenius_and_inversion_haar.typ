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
#let proposition(title: none, body) = block(
  width: 100%,
  inset: (top: 4pt, bottom: 4pt),
  [
    *Proposition#if title != none [ (#title)].* #emph(body)
  ]
)

#align(center)[
  #text(size: 14pt, weight: "bold")[Exception-Free Universal Frobenius, Odd-Kernel Inversion Quotients, $M_2$ Barrier, and Central-Metabelian Cubic Haar Lifting]
  #v(0.45em)
  #text(size: 11pt)[OvermanOu (`ad110158@gmail.com`)] \
  #text(size: 9.5pt, fill: luma(80))[November 29, 2026]
]

#v(0.65em)
#block(inset: (x: 1.4em))[
  #text(size: 9.3pt)[
    *Abstract.* Extending Paper VI, we eliminate every remaining Frobenius exception and prove two new universal derived-length-$<= 3$ lifting theorems for connected cubic three-shift bipartite Haar graphs $cal(H)(Gamma; S)$. First, closing $F_(20)$ Orbit B across both Galois conjugates $t in \{2, 3\}$ renders the universal even-order Frobenius theorem ($e >= 4$) completely exception-free. Second, via universal odd-kernel inversion pre-images $U_"inv" = ZZ times.r_"inv" ZZ^2$ (`2`-torsion `[2]` only) and $D_infinity times ZZ$, we close every non-abelian orbit of $C_n times.r_"inv" C_4$ ($n >= 4$), $C_n times.r_"inv" C_6$ ($n >= 3$), and the canonical involutive $D_infinity times ZZ$ orbit of $D_(2n) times C_r$ ($r >= 8$, $n divides.not 4$), pinned sharply against $L <= 12$ cutwidth/$2$-generator obstructions on $D_infinity times C_2$ ($"ab" tilde.equiv C_2^3$) and $K_0 = ZZ times.r_"inv" ZZ$. Third, exhaustive free metabelian $M_2$ search proves zero vertex-disjoint $Theta(L, L, L)$ for $L in \{8, 12, 16\}$ (`144` triple endpoints at $L = 16$), establishing $L = 32$ power-of-two sharpness; $M_2$-closed $Theta(32)$ witnesses coupled with **Haar Shore-$1$ $arrow.l.r$ Inverse-Shift Duality** compress $ZZ[omega] times.r C_6$ Orbits A & B to `[7]` and $ZZ[i] times.r C_4$ Orbit A to `[3, 5, 13]` (verified on order-$3^(13) dot 11^5 dot 390 > 10^(14)$ non-Frobenius $"dl" = 3$, $K_0 = C_5$ groups $Gamma_4, Gamma_(10)$). Fourth, introducing $ZZ^2$-balanced Laurent resultant/GCD elimination, we establish the **Universal Central-Metabelian Frobenius Theorem** across arbitrary finite abelian central factors $B$ and both irreducible and reducible fixed-point-free $C_p^d times.r C_e$ Frobenius modules: **zero exceptions** for all $e >= 4$ in Orbit A ($e = 3$ reduced to pigeonhole $F_(21)$), **zero exceptions** for all $e >= 5$ in Orbit B `(0, k), (1, 2k)`, and exhaustive all-orbit $ZZ^2$-closure of $F_(20)$, $F_(42)$ (`24` types), and $FF_9 times.r C_4$.
  ]
]
#v(0.5em)

= Introduction

Paper VI established the Universal Odd-Abelianization Solvable $"dl" <= 3$ Theorem and resolved even-order irreducible Frobenius quotients $V times.r C_e$ ($e >= 4$ even) modulo the isolated $F_(20)$ Orbit B boundary, while leaving three structural questions open: (1) eliminating the last $F_(20)$ Orbit B exception; (2) characterizing general odd-kernel inversion quotients $C_n times.r_"inv" C_(2k)$ and dihedral products $D_(2n) times C_r$; (3) quantifying the shortest branch length in $M_2 = F_2 slash F_2''$ and extending abelian-by-Frobenius lifting to arbitrary non-trivial metabelian kernels $B != 1$ across both odd and even Frobenius exponents $e >= 4$.

== Main Theorems

#theorem(title: [1.1 — Exception-free even Frobenius ($e >= 4$) and universal odd-kernel inversion quotients])[
  Let $Gamma$ be any connected cubic three-shift Haar graph $cal(H)(Gamma; S)$: \
  (a) *Exception-Free Even Frobenius:* The witness $W_(F_(20), B) = (mono("01010121"), mono("12101010"), mono("20120212"))$ yields an exact $Theta(8)$ across both conjugates $t in \{2, 3\}$ and all Orbit B scalings $(k_1, u)$, closing Paper VI's final residual case cleanly (verified on $FF_3^4 times.r F_(20) -> C_(64)$, $FF_7^4 times.r F_(20) -> C_(128)$, and $C_2^4 times.r F_(20) -> C_(16)$). \
  (b) *Universal Odd-Kernel Inversion Quotients & Cutwidth Limits:* Inside $U_"inv" = ZZ times.r_"inv" ZZ^2$, $W_(U_"inv")$ realizes an exact $Theta(8)$ with kernel torsion $[2]$ only, closing 100% of all non-abelian orbits of $C_n times.r_"inv" C_4$ ($3$ orbits, $n >= 4$, $max|x|=3$) and $C_n times.r_"inv" C_6$ ($4$ orbits, $n >= 3$, $max|x|=2$); and $W_(D_infinity times ZZ)$ ($Theta(16)$, `u0_xs = [2, 4]`, `max_u = 7`) closes every $D_(2n) times C_r$ in the canonical involutive $D_infinity times ZZ$ orbit ($r >= 8$, $n divides.not 4$, $gcd(b_1, r)=1$, $2 b_2 equiv 0 med ("mod" r)$). Conversely, $(D_infinity times C_2)^"ab" tilde.equiv C_2^3$ forces all $2$-gen pre-images onto $D_infinity$ into index-$2$ copies of $D_infinity$, which—alongside $K_0 = ZZ times.r_"inv" ZZ$—admit `0` $Theta(L, L, L)$ for $L <= 12$.
]

#theorem(title: [1.2 — Sharp $M_2$ $L <= 16$ barrier, $M_2$-closed lifting, and Haar Shore-1 duality])[
  In the free metabelian group $M_2 = F_2 slash F_2''$, exhaustive search proves `0` vertex-disjoint $Theta(L, L, L)$ for $L in \{8, 12, 16\}$ (`0`, `0`, `144` triple endpoints), proving $L = 32$ is the minimal power-of-two branch length. Via **Haar Shore-$0$ $arrow.l.r$ Shore-$1$ Inverse-Shift Duality** ($cal(H)(G; S) |_(("id", 1)) tilde.equiv cal(H)(G; S^(-1)) |_(("id", 0))$), $M_2$-closed $Theta(32)$ witnesses compress $ZZ[omega] times.r C_6$ Orbits A & B to `[7]` (covering both $p=13$ conjugates $t=4$ Shore 0 and $t=10$ Shore 1) and $ZZ[i] times.r C_4$ Orbit A to `[3, 5, 13]` (verified on $"dl"=3, O_2=1, K_0=C_5$ controls $Gamma_4, Gamma_(10)$ of order $3^(13) dot 11^5 dot 390 -> C_(256)$).
]

#theorem(title: [1.3 — Universal Central-Metabelian Frobenius Theorem ($B times (C_p^d times.r C_e)$)])[
  For any finite abelian central factor $B$, arbitrary fixed-point-free (irreducible or reducible) Frobenius module $C_p^d times.r C_e$ ($p$ odd, $d >= 1$), and $B$-generating pairs: \
  (a) *Orbit A (`(1, 0), (0, 1)`), ALL $e >= 4$ (Zero Exceptions):* Certified by `W_Z2_C4A` (`[5]`) + `W_Z2_F20_A`, `W_Z2_C6A` (`[]`), and `ORBIT_A_5` (`max|k|=3`, pairwise `[3, 5, 11, 13, 17, 23]` -> $6$ irreducible factors mod `3, 11`, closed together with all $4$ mixed-eigenvalue reducible direct sums `REDUCIBLE_ORBIT_A_PATCHES`); for $e = 3$, `W_Z2_C3A` leaves only pigeonhole $F_(21)$ (`F21_Z2_theta8 == 0`, $|F_(21)| = 21 < 23 < 24$ for Shore $0$ / Shore $1$ of $Theta(16)$). \
  (b) *Orbit B `(0, k), (1, 2k)`, ALL $e >= 5$ (Zero Exceptions):* Certified unconditionally for all irreducible and reducible $C_p^d$ modules by `W_Z2_C5B12` (`[]`), `W_Z2_C6B12` (`[]`), and `ORBIT_B_3` (`max|k|=5 < 7`, pairwise `[11, 13]` -> triple GCD `[]`). \
  (c) *Exhaustive All-Orbit Closure & Collision-Free $"dl"=3$ Controls:* Every generating-pair orbit of $F_(20)$ ($t in \{2,3\}$), $F_(42)$ ($t in \{3,5\}$, all `24` types), and $FF_9 times.r C_4$ ($t = plus.minus i$) is closed in $ZZ^2 times F$, lifting via collision-free `AB_WORDS_LIFT` to physical $"dl"=3, O_2=1, B != 1$ controls up to order $5^(17) dot 1{,}224 > 9.3 times 10^(14)$ (`64` / `256`-cycles).
]

= Deterministic Pure-Stdlib Verification Summary

All theorems above are verified deterministically in `< 2 s` by [`verify_paper8.py`](verify_paper8.py) and locked byte-for-byte to [`certificates/paper8_certificates.json`](certificates/paper8_certificates.json).
