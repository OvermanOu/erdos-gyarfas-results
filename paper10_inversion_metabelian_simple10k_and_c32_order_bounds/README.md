# Paper X: Universal Inversion-Metabelian Theorem, Complete Exhaustion of Finite Simple Groups $|Q| < 10{,}000$, and 2-DFS C99 Order Bounds ($68$, $52$)

- Manuscript (LaTeX): [`paper10_inversion_metabelian_simple10k_and_c32_order_bounds.tex`](paper10_inversion_metabelian_simple10k_and_c32_order_bounds.tex)
- Manuscript (Typst / PDF): [`paper10_inversion_metabelian_simple10k_and_c32_order_bounds.typ`](paper10_inversion_metabelian_simple10k_and_c32_order_bounds.typ), [`paper10_inversion_metabelian_simple10k_and_c32_order_bounds.pdf`](paper10_inversion_metabelian_simple10k_and_c32_order_bounds.pdf)
- Portable C99/OpenMP Stretch Engine (2-DFS): [`stretch_p10_engine.c`](stretch_p10_engine.c)
- Portable C99/OpenMP Simple-Group Exhaustion Engine: [`simple_p10_engine.c`](simple_p10_engine.c)
- Standalone Python 3 Verifier: [`verify_paper10.py`](verify_paper10.py)
- Machine-readable Certificate Bundle: [`certificates/paper10_certificates.json`](certificates/paper10_certificates.json)

## Main Results Verified Here

1. **Universal Inversion-Metabelian Theorem (Arbitrary Kernel Parity, Rank, and Abelian Quotient):**
   Using the $2$-dimensional universal pre-image $U_{\mathrm{inv},2} = \mathbb{Z}^2 \rtimes_{\mathrm{inv}} \mathbb{Z}^2$ across the exhaustive $5$-case dichotomy on $(2a_1, 2a_2) \in A^2$, **every** $2$-generated non-abelian inversion-metabelian quotient $Q = V \rtimes_{\mathrm{inv}} A$ ($2v_1 \ne 0$, arbitrary kernel parity/rank/torsion, arbitrary finite or infinite abelian quotient $A$) either reduces to Paper VI (Case 1 dihedral $D_{2k}/D_\infty$, or $4v_1 = 0 \implies Q' = \langle 2v_1 \rangle \le Z(Q)$ nilpotency class $2$ across Cases 2a, 2b, 3, 4) or admits an exact vertex-disjoint $\Theta(8)/\Theta(16)$ — leaving **solely** the sharp Cutwidth-$3$ barrier $C_3 \rtimes_{\mathrm{inv}} C_{2m}$ ($2m \ge 8$, Orbit A). Verified on physical $O_2 = 1$, $\mathrm{dl} = 3$ even-kernel control $\mathbb{F}_5^6 \rtimes (C_6 \rtimes_{\mathrm{inv}} (C_4 \times C_3))$ (order `1,125,000` $\to C_{128}$).
2. **100% Exhaustion of All 16 Non-Abelian Finite Simple Groups $|Q| < 10{,}000$ (Including Sporadic $M_{11}$):**
   `simple_p10_engine.c` proves normal-closure simplicity from first principles and exhausts all `11` new finite simple groups $1{,}000 \le |Q| < 10{,}000$ ($\mathrm{PSL}_2(13..27)$, $A_7$, $\mathrm{PSL}_3(3)$, $\mathrm{PSU}_3(3)$, and sporadic **$M_{11}$**), covering **`51,358` $Q$-conjugacy orbits (`334,041,624` generating pairs)** with **`0` missed orbits**, plus explicit physical $O_2 = 1$ semidirect controls up to order $3^{13} \cdot 5{,}616 = 8{,}953{,}717{,}968$.
3. **2-DFS C99 Engine & Cubic Minimal-Counterexample Order Bounds Surpassing Ducoffe–Dumitru (`66`, `50`):**
   Adding two-pass $0$–$1$ side-path precomputation, symmetric cache keys, and iterative degree-$2$ chain-jumping (`~8.9x` speedup in `stretch_p10_engine.c`), we advance $\{C_4, C_8, C_{16}, C_{32}\}$-free $3$-connected atom stretch to **$\max S(K) \ge 33$ (bipartite `C32_Bip_m3_M31`)** and **$\max S(K) \ge 24$ (general `C32_Gen_m2_M23`)** with `failed = 0, overflows = 0, vc_sols = 0`. Hence every non-$3$-edge-connected cubic minimal Erdős–Gyárfás counterexample satisfies **$|V(G)| \ge 68 > 66$ (bipartite)** and **$|V(G)| \ge 52 > 50$ (general)**, strictly exceeding Ducoffe–Dumitru (`arXiv:2609.28594`, 2026).

## Reproduction

```bash
python verify_paper10.py
python verify_paper10.py --fast-c
python verify_paper10.py --full
```
