# Paper XIV: Exact $6$-Attachment Bipartite Bounds, Local Atomicity ($\le 70, 74$), Complete Degree-$6$ Cyclotomics, Infinite All-Order Bézout-Unit Metabelian Theorems, and Exhaustion of All Finite Simple Groups $|Q| < 500{,}000$

- Manuscript (LaTeX): [`paper14_six_attachment_local_atomicity_bezout_metabelian_and_simple500k.tex`](paper14_six_attachment_local_atomicity_bezout_metabelian_and_simple500k.tex)
- Manuscript (Typst / PDF): [`paper14_six_attachment_local_atomicity_bezout_metabelian_and_simple500k.typ`](paper14_six_attachment_local_atomicity_bezout_metabelian_and_simple500k.typ), [`paper14_six_attachment_local_atomicity_bezout_metabelian_and_simple500k.pdf`](paper14_six_attachment_local_atomicity_bezout_metabelian_and_simple500k.pdf)
- Portable C99/OpenMP Atom Exhaustion Engine: [`atom_p14_engine.c`](atom_p14_engine.c)
- Portable C99/OpenMP MITM Simple-Group Engine: [`simple_p14_engine.c`](simple_p14_engine.c)
- Standalone Python 3 Verifier: [`verify_paper14.py`](verify_paper14.py)
- Machine-readable Certificate Bundle: [`certificates/paper14_certificates.json`](certificates/paper14_certificates.json)

## Main Results Verified Here

1. **Complete $k = 6$ Cut Classification, Sharp Bounds & Local Atomicity Theorem ($\le 70, 74$):**
   Unconditional proof that any cyclic $6$-edge cut $F = \partial(U)$ in a cyclically-$6$-edge-connected bridgeless bipartite cubic graph has connected sides, $d_F(x) \le 1$, $\{k_0, k_1\} \in \{\{0, 6\}, \{3, 3\}\}$, and $k_0(\bar{A}) = k_1(A)$. All `52` (`41` $C_4$-free) `{0, 6}` and `37` `{3, 3}` port topologies satisfy `78/78` point-graph $C_8(A)$ identities. `atom_p14_engine.c` establishes exact $\{C_4, C_8\}$-free non-local minima `|V(A)| = 34` (`k60_topo19` $\cong B(19;\{0,1,8\})-K_{1,3}$, `c6 = 13`) and `|V(A)| = 32` (`k63_topo36` $\cong B(19;\{0,1,8\})-C_6$, `c6 = 12`, outside $C_6$ & $\Theta(3,3,3)$), and proves $\{C_4, C_8, C_{16}\}$-free non-local `sols = 0` through $36$ vertices (`2,099,365,013` nodes at $n = 17$ for `{0, 6}`; `8,352,896,408` nodes at $n = 18$ for `{3, 3}`), forcing $|V(A)| \ge 38$. Hence zero unbalanced `{0, 6}` cuts occur for $|V(G)| \le 74$ ($|V(G)| \ge 76$), and combining with Paper XIII ($\lambda_c = g = 6$ for $|V(G)| \le 70$), **every cyclic $6$-edge cut for $|V(G)| \le 70$ has at least one side isomorphic to $C_6$ or $\Theta(3,3,3)$**.
2. **Complete Degree-$6$ Cyclotomics & Infinite All-Order Bézout-Unit Theorems over $\mathbb{Z}[t, t^{-1}]$:**
   All `18/18` canonical orbits of $\Phi_7, \Phi_9, \Phi_{14}, \Phi_{18}$ achieve `comm_norms == [1]` at $L = 16$ (closing all `13` cyclotomic polynomials / `8` rings with $\varphi(m) \le 6$, separating faithful period $\mathrm{ord}(\sigma|_{\langle c \rangle}) = m$ modulo sparse $\mathcal{B}$ from arbitrary period outside the finite difference box $\le 7 \times 6$, backed by `3` verified counterexamples incl. order-`54` non-split $C_3.(C_6\times C_3)$, `8` split char controls, and `3` non-split $2$-cocycles). Over $\mathbb{Z}[t, t^{-1}]$, `W1`/`W2` unconditionally resolve arbitrary-order `(0,1)`-metabelian extensions outside $|du| \le 6, |dv| \le 2$ via Bézout ideals $\langle f, t+2\rangle = \mathbb{Z}[t, t^{-1}]$, and `UR_TP1_WITNESSES` + $S_3$-permuted `W2` resolve `(1,-1), (1,2), (1,3)` outside $|du| \le 7, |dv| \le 6$ (`15/15` Jordan/Anosov/infinite/reducible/fallback controls pass).
3. **Complete Exhaustion of All `47/47` Finite Simple Groups $|Q| < 500{,}000$:**
   `simple_p14_engine.c` (MITM $T = g_1^2$) exhausts all `8/8` simple groups $200{,}000 \le |Q| < 500{,}000$ (`PSL(2,79)`, `PSL(2,64)`, `PSL(2,81)`, `PSL(2,83)`, `PSL(2,89)`, `PSL(3,5)`, sporadic **$M_{22}$**, `PSL(2,97)`) across **`2,606,486` $Q$-orbits (`919,466,060,352` pairs)** with **`total_missed = 0`**, completing all **`47/47` finite simple groups $|Q| < 500{,}000$** (**`4,388,905` orbits, `1,136,525,231,412` pairs, `0` missed** alongside $\mathbb{F}_5^3 \rtimes \mathrm{PSL}_3(5)$, `17`-digit $\mathbb{F}_3^{22} \rtimes M_{22}$, and `37`-digit $\mathbb{F}_3^{65} \rtimes \mathrm{PSL}_2(64)$).

## Reproduction

```bash
python verify_paper14.py
python verify_paper14.py --fast-c
python verify_paper14.py --full
```
