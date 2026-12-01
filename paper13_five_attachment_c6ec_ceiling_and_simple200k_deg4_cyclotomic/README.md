# Paper XIII: Exact Sharp $5$-Attachment Bipartite Bounds ($|V(G)| \ge 70, 78$), the Cyclic $6$-Edge-Connectivity Ceiling ($\lambda_c = g = 6$ for $|V(G)| \le 70$), Complete Degree-$4$ Cyclotomic Lifting, and Exhaustion of All Finite Simple Groups $|Q| < 200{,}000$

- Manuscript (LaTeX): [`paper13_five_attachment_c6ec_ceiling_and_simple200k_deg4_cyclotomic.tex`](paper13_five_attachment_c6ec_ceiling_and_simple200k_deg4_cyclotomic.tex)
- Manuscript (Typst / PDF): [`paper13_five_attachment_c6ec_ceiling_and_simple200k_deg4_cyclotomic.typ`](paper13_five_attachment_c6ec_ceiling_and_simple200k_deg4_cyclotomic.typ), [`paper13_five_attachment_c6ec_ceiling_and_simple200k_deg4_cyclotomic.pdf`](paper13_five_attachment_c6ec_ceiling_and_simple200k_deg4_cyclotomic.pdf)
- Portable C99/OpenMP Atom Exhaustion Engine: [`atom_p13_engine.c`](atom_p13_engine.c)
- Portable C99/OpenMP Simple-Group Exhaustion Engine: [`simple_p13_engine.c`](simple_p13_engine.c)
- Standalone Python 3 Verifier: [`verify_paper13.py`](verify_paper13.py)
- Machine-readable Certificate Bundle: [`certificates/paper13_certificates.json`](certificates/paper13_certificates.json)

## Main Results Verified Here

1. **Exact Sharp $5$-Attachment Bipartite Bounds ($|V(G)| \ge 70, 78$) & Cyclic $6$-Connectivity Ceiling ($\le 70$):**
   For cyclically-$5$-edge-connected minimal $5$-attachment bipartite cubic atoms ($k_0 = 1, k_1 = 4$, `32` canonical port topologies of which `30` are $C_4$-free obeying $C_8(A) = C_4(Q(A)) - \sum_{e \in E_T(A)} (\lambda_Q(e) - 1)$), `atom_p13_engine.c` establishes `sols = 0` for $n \in \{5..16\}$ ($n = 3,4$ analytically impossible) and unique sharp $\{C_4, C_8\}$-free realization at $n = 17$ (`|V(A)| = 35`) via `topo28_d0_0` (`B(19;{0,1,8}) - P_3`, forcing $|V(G)| \ge 70$), while $\{C_4, C_8, C_{16}\}$-free exhaustion gives `sols = 0` through $n = 18$ (`|V(A)| = 37`, `1,430,028,110` nodes), proving $|V(A)| \ge 39$ and **$|V(G)| \ge 78 > 70$**. Combined with Papers X–XII and exact LCF isomorphism/cycle verification of all three `70`-vertex $(3, 10)$-cages (*Balaban*, *Harries*, *Harries–Wong*, $|\mathrm{Aut}| \in \{80, 120, 24\}$, pairwise $\mathrm{Iso} = 0$, each containing $C_{16}$), **every bridgeless $\{C_4, C_8, C_{16}, C_{32}\}$-free bipartite cubic graph with $|V(G)| \le 70$ satisfies $g(G) = \lambda_c(G) = 6$**.
2. **Complete $\varphi(m) = 4$ Universal Cyclotomic Lifting ($\Phi_5, \Phi_8, \Phi_{10}, \Phi_{12}$):**
   All `16/16` canonical $S_3 \times \mathrm{Aut}(C_m)$ generating orbits (`2 + 4 + 4 + 6`) achieve `comm_norms = [1]` at $L = 16$ in $U_{\Phi_m, 2} = \mathbb{Z}[\zeta_m]^2 \rtimes_{\zeta_m} \mathbb{Z}^2$, closing all extensions factoring via $\rho : A \to C_m$ outside $\mathcal{B} = \mathrm{ker\_pure} \cup \mathrm{ker\_mixed}$ into explicit `32`-cycles (closing all cyclotomic rings with $\varphi(m) \le 4$ alongside Papers X–XII), backed by `8` split char-`{2,3,5,7,11}` controls, `3` genuine non-split $2$-cocycle extensions in $(\mathbb{Z}/25\mathbb{Z})[\zeta_5]^2$ and $(\mathbb{Z}/4\mathbb{Z})[\zeta_8]^2$, and confirmed `ker_mixed` collisions `CE_Phi5_F2_C2xZ` / `CE_Phi8_F2_C2xZ`.
3. **Complete Exhaustion of All `39/39` Finite Simple Groups $|Q| < 200{,}000$:**
   `simple_p13_engine.c` proves normal-closure simplicity and exhausts all `8` non-abelian finite simple groups $100{,}000 \le |Q| < 200{,}000$ ($\mathrm{PSL}_2(59)$, $\mathrm{PSL}_2(61)$, $\mathrm{PSU}_3(5)$, $\mathrm{PSL}_2(67)$, sporadic **$J_1$** constructed from Janko's $7 \times 7$ $\mathbb{F}_{11}$ matrices and `266` cosets of $\mathrm{PSL}_2(11)$, $\mathrm{PSL}_2(71)$, $A_9$, $\mathrm{PSL}_2(73)$) across **`1,173,632` $Q$-orbits (`187,372,269,000` generating pairs)** with **`total_missed = 0`**, completing all **`39/39` finite simple groups $|Q| < 200{,}000$** (`1,782,419` orbits, `217,059,171,060` pairs, `0` missed) plus full-order BFS semidirect lifts $\mathbb{F}_{11}^7 \rtimes J_1$ (`256`-cycle), $\mathbb{F}_3^9 \rtimes A_9$ (`128`-cycle), and $\mathbb{F}_3^{126} \rtimes \mathrm{PSU}_3(5)$ (`128`-cycle).

## Reproduction

```bash
python verify_paper13.py
python verify_paper13.py --fast-c
python verify_paper13.py --full
```
