# Paper XI: $3$-Attachment Bipartite Defect $C_8$ Bound ($|V(G)| \ge 62$), Symmetry-Halved Bipartite $C_{32}$ Bounds ($|V(G)| \ge 72$, Garcia $\le 19$), Universal $V_4$/$C_3$ Lifting, and Complete Exhaustion of All Finite Simple Groups $|Q| < 34{,}440$

- Manuscript (LaTeX): [`paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.tex`](paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.tex)
- Manuscript (Typst / PDF): [`paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.typ`](paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.typ), [`paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.pdf`](paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.pdf)
- Portable C99/OpenMP Stretch Engine (`0 <-> 1` Symmetry-Halved 2-DFS): [`stretch_p11_engine.c`](stretch_p11_engine.c)
- Portable C99/OpenMP Simple-Group Exhaustion Engine: [`simple_p11_engine.c`](simple_p11_engine.c)
- Standalone Python 3 Verifier: [`verify_paper11.py`](verify_paper11.py)
- Machine-readable Certificate Bundle: [`certificates/paper11_certificates.json`](certificates/paper11_certificates.json)

## Main Results Verified Here

1. **Analytic $3$-Attachment Bipartite Defect $C_8(A)$ Identity ($|V(A)| \ge 31 \implies |V(G)| \ge 62$):**
   For every $\{C_4, C_8\}$-free bipartite $3$-attachment cubic atom $A$ on $2n + 1$ vertices ($|V_0| = n + 1, |V_1| = n$), we establish $C_8(A) = C_4(Q) - \sum_{e \in E_3}(\lambda(e)-1)$ with exact quadratic defect $S_{\mathrm{def}}^{(3)}(A) = \frac{1}{2}(n^2 - 13n + 30 - \sum a_v^2)$ verified across all `5` port-graph topologies (`8` controls), prove $\lambda(e) \le 3$, injective kite map $\phi : E_3^{(\lambda=3)} \hookrightarrow E_3^{(\lambda=2)}$, and source–target triangle disjointness ($\mathcal{T}_{\mathrm{src}} \cap \mathcal{T}_{\mathrm{tgt}} = \emptyset \implies e_3 \le \lfloor \frac{6}{5}(n - 2) \rfloor$), eliminating all $n \le 14$ and proving **$|V(A)| \ge 31$**, hence **$|V(G)| \ge 62$** for every $3$-edge-connected (and combined with Part 2, every bridgeless) non-cyclically-$4$-edge-connected $\{C_4, C_8, C_{16}, C_{32}\}$-free bipartite cubic graph.
2. **Symmetry-Halved 2-DFS Bipartite Stretch $\ge 35 / 39$, Order Bounds $|V(G)| \ge 72, 80$, and Unconditional Bridgeless Garcia $\min S \le 19$:**
   Augmenting Paper X's 2-DFS engine with exact $0 \leftrightarrow 1$ endpoint-reversal symmetry halving and $O(n)$ BFS reachability in `run_vc_exact` (`failed = 0, overflows = 0, vc_sols = 0`), **`C32_Bip_m3_M33`** certifies $\max S(K) \ge 35$ ($H^+$ non-$3$-connected $\ge 37$, $k$-atom series $\ge 36k-1$, pushing non-$3$-edge-connected bipartite minimal counterexamples to **$|V(G)| \ge 72 > 66$**), while **`C32_Bip_m17_M37`** certifies $\max S(K) \ge 39$ for $\min S(K) \ge 17$, establishing the **unconditional bridgeless bipartite Garcia inequality $\max S(H) > 2 \min S(H)$ for all $\min S(H) \le 19$** (and $|V(G)| \ge 80$ at port distance $\ge 19$).
3. **Universal Exponent-$2$-Action ($V_4$) & Non-Split $C_3$-Action Metabelian Theorems and Complete Exhaustion of All Finite Simple Groups $|Q| < 34{,}440$:**
   `W_V4` closes Case 0 universally across ALL $V$ (including arbitrary $2$-groups); under $O_2(V) = 1$, Case 1 (`A = C_2 x C_2`, wallpaper $p2gg$ $L \le 12$ barrier $= 0$) closes `20/20` canonical odd/infinite combinations ($\max|d_{XYZ}| \le 4$) and `3,376/3,376` explicit odd tuples/ratios, and Case 2 (`A = C_2 x C_r`, $r \ge 4$ even or $\infty$) closes `162/162` combinations ($\max|d_{XYZ}| \le 6, \max|dv| \le 6$). Non-split $C_3$-action closes both Cayley orbits `(1, 1, w)` and `(1, w, w^2)` via `W_C3` and `W_C3_ORB2`. Finally, `simple_p11_engine.c` proves simplicity and exhausts all `8` finite simple groups $10{,}000 \le |Q| < 33{,}000$ ($\mathrm{PSL}_2(29)$, $\mathrm{PSL}_2(31)$, $A_8$, $\mathrm{PSL}_3(4)$, $\mathrm{PSL}_2(37)$, $\mathrm{PSp}_4(3)$, $\mathrm{Sz}(8)$, $\mathrm{PSL}_2(32)$) across **`166,084` $Q$-orbits (`4,093,330,896` generating pairs)** with **`total_missed = 0`**, completing all **`24/24` finite simple groups below $|Q| = 34{,}440$**.

## Reproduction

```bash
python verify_paper11.py
python verify_paper11.py --fast-c
python verify_paper11.py --full
```
