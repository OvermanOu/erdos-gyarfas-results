# Paper VIII: Exception-Free Even Frobenius, Universal Inversion Quotients, Free Metabelian $M_2$ Barrier, and Universal Central-Metabelian Frobenius Lifting

- Manuscript (LaTeX): [`paper8_central_metabelian_frobenius_and_inversion_haar.tex`](paper8_central_metabelian_frobenius_and_inversion_haar.tex)
- Manuscript (Typst / PDF): [`paper8_central_metabelian_frobenius_and_inversion_haar.typ`](paper8_central_metabelian_frobenius_and_inversion_haar.typ), [`paper8_central_metabelian_frobenius_and_inversion_haar.pdf`](paper8_central_metabelian_frobenius_and_inversion_haar.pdf)
- Standalone Python 3 Verifier: [`verify_paper8.py`](verify_paper8.py)
- Machine-readable Certificate Bundle: [`certificates/paper8_certificates.json`](certificates/paper8_certificates.json)

## Main Results Verified Here

1. **Exception-Free Universal Even Frobenius ($e \ge 4$):** Closes the final residual configuration from Paper VI ($F_{20}$ Orbit B `(1, 2)`) simultaneously across both Galois conjugate roots $t \in \{2, 3\}$ and all Orbit B scalings, verified physically on $\mathbb{F}_3^4 \rtimes F_{20} \implies C_{64}$, $\mathbb{F}_7^4 \rtimes F_{20} \implies C_{128}$, and $C_2^4 \rtimes F_{20} \implies C_{16}$.
2. **Universal Odd-Kernel Inversion Quotient Theorem & Cutwidth Boundaries:** Via $U_{\mathrm{inv}} = \mathbb{Z} \rtimes_{\mathrm{inv}} \mathbb{Z}^2$ (only `2`-torsion `[2]`) and $D_\infty \times \mathbb{Z}$, closes 100% of all non-abelian orbits of $C_n \rtimes_{\mathrm{inv}} C_4$ ($n \ge 4$), $C_n \rtimes_{\mathrm{inv}} C_6$ ($n \ge 3$), and the canonical involutive $D_\infty \times \mathbb{Z}$ orbit of $D_{2n} \times C_r$ ($r \ge 8$, $n \nmid 4$), balanced against exact $L \le 12$ zero-$\Theta$ obstructions for $D_\infty \times C_2$ (abelianization $C_2^3$) and $K_0 = \mathbb{Z} \rtimes_{\mathrm{inv}} \mathbb{Z}$.
3. **Sharp Free Metabelian $M_2$ $L \le 16$ Barrier & Haar Shore-1 Inverse-Shift Duality:** Exhaustive `M_2` DFS proves `0` vertex-disjoint $\Theta(L, L, L)$ subgraphs for $L \in \{8, 12, 16\}$ (`144` triple endpoints at $L=16$), establishing $L = 32$ sharpness; $M_2$-closed $\Theta(32)$ witnesses + Shore-1 duality collapse $\mathbb{Z}[\omega]\rtimes C_6$ Orbits A & B to `[7]` (covering both $p=13$ conjugates $t=4$ Shore 0 & $t=10$ Shore 1) and $\mathbb{Z}[i]\rtimes C_4$ Orbit A to `[3, 5, 13]` (verified on $dl=3, O_2=1, K_0=C_5$ controls $\Gamma_4, \Gamma_{10}$ of order $> 10^{14} \implies C_{256}$).
4. **Universal Central-Metabelian Frobenius Theorem ($\mathbb{Z}^2$-Balanced Lifting Across All Exponents):**
   - **Orbit A (all $e \ge 4$, odd & even, ZERO exceptions):** Closed uniformly across every prime $p \ge 3$, dimension $d \ge 1$ (**both irreducible and reducible** fixed-point-free $C_p^d$ modules), and finite abelian central factor $B$ (`ORBIT_A_5` + `FINITE_ORBIT_A_PATCHES` + `REDUCIBLE_ORBIT_A_PATCHES` + $e=4, 6$ witnesses), with $e = 3$ sharply reduced to pigeonhole $F_{21}$ (`|F_{21}| = 21 < 23 < 24`, $0$ $\Theta(8)$).
   - **Orbit B `(0, k), (1, 2k)` (all $e \ge 5$, odd & even, ZERO exceptions):** Closed unconditionally with empty residual prime set via `W_Z2_C5B12`, `W_Z2_C6B12`, and `ORBIT_B_3` (`[11, 13] -> []`).
   - **Exhaustive All-Orbit Closure of $F_{20}$, $F_{42}$ (`24` types), and $\mathbb{F}_9 \rtimes C_4$,** plus $dl=3, O_2=1$ central-metabelian physical controls up to order $5^{17} \cdot 1{,}224 > 9.3 \times 10^{14}$.

## Reproduction

```bash
python verify_paper8.py
python verify_paper8.py --write-certificates
```
