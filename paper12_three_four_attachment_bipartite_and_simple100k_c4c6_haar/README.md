# Paper XII: Exact Sharp $3$-Attachment and $4$-Attachment Bipartite Cubic Atom Bounds ($|V(G)| \ge 74, 72, 86, 80$), Generic Cyclotomic $U_{\Phi_4,2}/U_{\Phi_6,2}$ Lifting, and Complete Exhaustion of All Finite Simple Groups $|Q| < 100{,}000$

- Manuscript (LaTeX): [`paper12_three_four_attachment_bipartite_and_simple100k_c4c6_haar.tex`](paper12_three_four_attachment_bipartite_and_simple100k_c4c6_haar.tex)
- Manuscript (Typst / PDF): [`paper12_three_four_attachment_bipartite_and_simple100k_c4c6_haar.typ`](paper12_three_four_attachment_bipartite_and_simple100k_c4c6_haar.typ), [`paper12_three_four_attachment_bipartite_and_simple100k_c4c6_haar.pdf`](paper12_three_four_attachment_bipartite_and_simple100k_c4c6_haar.pdf)
- Portable C99/OpenMP Atom Exhaustion Engine: [`atom_p12_engine.c`](atom_p12_engine.c)
- Portable C99/OpenMP Simple-Group Exhaustion Engine: [`simple_p12_engine.c`](simple_p12_engine.c)
- Standalone Python 3 Verifier: [`verify_paper12.py`](verify_paper12.py)
- Machine-readable Certificate Bundle: [`certificates/paper12_certificates.json`](certificates/paper12_certificates.json)

## Main Results Verified Here

1. **Exact Sharp $\{C_4, C_8\}$-Free $3$-Attachment and $4$-Attachment Bipartite Atom Bounds ($|V(G)| \ge 74, 72$):**
   For $k = 3$ (`5` port topologies) and cyclically-$4$-edge-connected minimal $k = 4$ ($k_0 = k_1 = 2$, `9` canonical port topologies with point-graph identity $C_8(A) = C_4(Q(A)) - \sum_{e \in E_T(A)}(\lambda_Q(e)-1)$ verified on all `9/9` topologies), contiguous-prefix OpenMP/MRV exhaustion (`atom_p12_engine.c`, parity-checked against unsymmetrized brute force) establishes **`sols = 0` for all $n \le 17$** and sharp existence uniquely at $n = 18$ via `3K2` ($|V(A)| = 37$, `B(19;{0,1,8}) - v`) and `topo8_2K2_33` ($|V(A)| = 36$, `B(19;{0,1,8}) - K_2`), forcing **$|V(G)| \ge 74$** ($\lambda_c = 3$) and **$|V(G)| \ge 72$** ($\lambda_c = 4$).
2. **$\{C_4, C_8, C_{16}\}$-Free Frontier ($|V(G)| \ge 86, 80$) and Cyclic $5$-Connectivity $\le 70$:**
   With exact `has_any_c16` rejection, exhaustion yields `sols = 0` through $n = 20$ ($41$ vertices, $3$-att, `361,306,117` nodes) and $n = 19$ ($38$ vertices, $4$-att, `287,804,744` nodes), proving **$|V(G)| \ge 86$** and **$|V(G)| \ge 80$**. Combined with Paper XI's $2$-attachment bound $|V(G)| \ge 72$, every bridgeless $\{C_4, C_8, C_{16}, C_{32}\}$-free bipartite cubic graph on $\le 70$ vertices is **cyclically $5$-edge-connected**.
3. **Generic Universal Norm-$1$ Cyclotomic Lifting ($U_{\Phi_4, 2}, U_{\Phi_6, 2}$) and All `31/31` Simple Groups $|Q| < 100{,}000$:**
   Across all `2` orbits of $U_{\Phi_4, 2}$ and `3` orbits of $U_{\Phi_6, 2}$, norm-$1$ commutator $\Theta(8)/\Theta(16)$ witnesses hold universally across all characteristics and split/non-split extensions avoiding $\mathcal{B} = \mathrm{ker\_pure} \cup \mathrm{ker\_mixed}$ (with confirmed finite-characteristic counterexamples `CE1`, `CE2` in $\mathrm{ker\_mixed}$, `16` split torsion-free boundary realizations, char-$2$/$3$/$5$ and non-split $(\mathbb{Z}/4\mathbb{Z})[i]^2$ $2$-cocycle controls, and non-semisimple $2$-group $\mathbb{F}_2[V_4]^2 \rtimes V_4$). Finally, `simple_p12_engine.c` proves normal-closure simplicity and exhausts all `7` finite simple groups $33{,}000 \le |Q| < 100{,}000$ ($\mathrm{PSL}_2(41)$, $\mathrm{PSL}_2(43)$, $\mathrm{PSL}_2(47)$, $\mathrm{PSL}_2(49)$, $\mathrm{PSU}_3(4)$, $\mathrm{PSL}_2(53)$, and sporadic **$M_{12}$**) across **`391,204` $Q$-orbits (`25,259,205,672` generating pairs)** with **`total_missed = 0`**, completing all **`31/31` finite simple groups $|Q| < 100{,}000$** plus $O_2=1$ lifts up to $\mathbb{F}_3^{65} \rtimes \mathrm{PSU}_3(4)$ (`36` digits) and $\mathbb{F}_3^{12} \rtimes M_{12}$.

## Reproduction

```bash
python verify_paper12.py
python verify_paper12.py --fast-c
python verify_paper12.py --full
```
