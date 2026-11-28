# Paper VII: Impossibility of Safe 2+2 Vertex Splitting, Minimal-Counterexample Covering Bridge, and Bitmask Multi-Step Stretch Bounds for $\{C_4, C_8\}$-Free Cubic Gadgets

- Manuscript (LaTeX): [`paper7_stretch_safe_splitting_and_covering_bridge.tex`](paper7_stretch_safe_splitting_and_covering_bridge.tex)
- Manuscript (Typst / PDF): [`paper7_stretch_safe_splitting_and_covering_bridge.typ`](paper7_stretch_safe_splitting_and_covering_bridge.typ), [`paper7_stretch_safe_splitting_and_covering_bridge.pdf`](paper7_stretch_safe_splitting_and_covering_bridge.pdf)
- Standalone Python 3 Verifier: [`verify_paper7.py`](verify_paper7.py)
- Machine-readable Certificate Bundle: [`certificates/paper7_certificates.json`](certificates/paper7_certificates.json)

## Main Results Verified Here

1. **Impossibility of Safe $2+2$ / $r+(d-r)$ Vertex Splitting and Arbitrary-Horizon $E_3$ Obstructions (Theorem 1.1 & Lemma 1.2):** Characterizes safe $r+(d-r)$ vertex splits creating zero Type-B $2^k$-cycles via connected components of the critical-port graph $T(v)$ ($\Delta(T(v)) \le 1$ at $d = 4$, `3/11` isomorphism classes), proves **Bipartite Modulo-$3$ Excess Conservation** ($E_3 \ne 1$, $T(v) = \emptyset$ on every bipartite vertex), and constructs for **every** $r \ge 2$ explicit $3$-connected $\{C_4, C_8, \dots, C_{2^r}\}$-free cubic-core obstructions with $E_3 = 1$ (certified at `2,909` vertices, `3/3` splits $\to$ Type-B $C_8$) and bipartite $E_3 = 2$ (certified at `20,462` vertices, `H_62` $3$-connected, `6/6` splits $\to$ Type-C $C_{16}$).
2. **Minimal-Counterexample Covering Bridge (Theorem 1.2):** Establishes $2$-degenerate $C_{2^r}$-free triangle-quotient lifting ($[2k-s, 3k-2s] \ni 2k$, forcing $|V_3| > \frac{2}{3}|V|$ under pure $E_3$-minimality alone), universal all-girth cubic vertex density $\frac{|V_3|}{|V|} \ge \frac{4(g-1)}{5g-3}$ (`8/11` at $g \ge 5$, `20/27` at $g \ge 6$, `3/4` at $g \ge 7$, `36/47` at $g \ge 10$), bipartite $1$-clique-sum deficit $E_3(G) \ge 3$, and $2$-edge-cut $3$-connected atom docking.
3. **$O(1)$ Spider Filter + Bitmask Multi-Step `DEAD_V` Stretch Bounds (Theorem 1.3 & Lemma 2.0''''):** Upgrades global minimal $2$-connected $\{C_4, C_8\}$-free stretch to $\max S(K) \ge 16$ (general; non-$3$-connected $\ge 18$) and $\max S(K) \ge 21$ (bipartite; non-$3$-connected $\ge 23$), settles $H^+$ $3$-connected general $\min S = 13 \implies \ge 19$ (unconditional bridgeless $\min S = 12 \implies \ge 18$) and unconditional bridgeless bipartite $\min S = 13 \implies \ge 23$ — unconditionally establishing Garcia's stretch inequality $\max S(H) \ge 2\min S(H)$ across ALL general $\min S \le 8$ and ALL bipartite $\min S \le 10$ (and all odd $\min S \le 13$ modulo $\{9..11\}$ gap — specifically $\ge 21$ for $\min S = 11$ and $\ge 23$ for $\min S = 13$).

## Reproduction

```bash
python verify_paper7.py
python verify_paper7.py --full-stretch
```
