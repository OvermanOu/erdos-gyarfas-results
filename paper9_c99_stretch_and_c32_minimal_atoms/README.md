# Paper IX: Zero-Overflow C99/OpenMP Stretch Engine, Unconditional $\min S \le 13$ Bipartite Thresholds, and $\{C_4, C_8, C_{16}, C_{32}\}$-Free Minimal-Counterexample Atom Order Bounds

- Manuscript (LaTeX): [`paper9_c99_stretch_and_c32_minimal_atoms.tex`](paper9_c99_stretch_and_c32_minimal_atoms.tex)
- Manuscript (Typst / PDF): [`paper9_c99_stretch_and_c32_minimal_atoms.typ`](paper9_c99_stretch_and_c32_minimal_atoms.typ), [`paper9_c99_stretch_and_c32_minimal_atoms.pdf`](paper9_c99_stretch_and_c32_minimal_atoms.pdf)
- Portable C99/OpenMP Engine: [`stretch_p9_engine.c`](stretch_p9_engine.c)
- Standalone Python 3 Verifier: [`verify_paper9.py`](verify_paper9.py)
- Machine-readable Certificate Bundle: [`certificates/paper9_certificates.json`](certificates/paper9_certificates.json)

## Main Results Verified Here

1. **Portable Zero-Overflow C99/OpenMP `Lemma 2.0'''''` Engine & Exact `V = C` MRV Backtracker:** Delivers a `> 200x` speedup over Python with `128`-bit vertex bitmasks (`MAXN = 128`), parameterized `forb_mask`, depth-4 `DEAD_V` lookahead, bipartite `ALL_LEG1` parity elimination (`cross_leg1_chk == 0`), and strict `failed == 0`, `overflows == 0`, `vc_sols == 0` guarantees.
2. **Pure $\{C_4, C_8\}$-Free Global & High-Threshold Stretch Bounds:**
   - **General (`Gen_m2_M17` + `Gen_m13_M19`):** $\max S(K) \ge 18$ globally for all $K^+$-$3$-connected internally cubic cores ($H^+$ non-$3$-connected $\ge 20$), establishing Garcia's inequality $\max S(H) \ge 2\min S(H)$ unconditionally for bridgeless $\min S(H) \le 9$, plus unconditional bridgeless $\min S(H) = 13 \implies \max S(H) \ge 20$.
   - **Bipartite (`Bip_m3_M23` + `Bip_m13_M25`):** $\max S(K) \ge 25$ globally ($H^+$ non-$3$-connected $\ge 27$, unconditional bridgeless Garcia for $\min S \le 12$), plus **`Bip_m13_M25` proving $\max S(H) \ge 27 > 26 = 2\min S(H)$ unconditionally at $\min S = 13$**.
3. **Minimal-Counterexample $\{C_4, C_8, C_{16}\}$-Free & $\{C_4, C_8, C_{16}, C_{32}\}$-Free Atom Stretch & Order Lower Bounds:**
   - Exploiting uncontracted hereditary preservation inside every $2$-edge-cut $3$-connected atom $H_i \subset G$:
   - **$\{C_4, C_8, C_{16}\}$-free:** `C16_Gen_m2_M20` ($\max S(K) \ge 21$, $H^+$ non-$3$-connected $\ge 23$, bridgeless Garcia $\min S \le 10$); `C16_Bip_m3_M25` ($\max S(K) \ge 27$, $H^+$ non-$3$-connected $\ge 29$, unconditional bridgeless Garcia $\min S \le 13$, $k$-atom series $\ge 28k - 1$).
   - **$\{C_4, C_8, C_{16}, C_{32}\}$-free:** `C32_Gen_m2_M21` ($\max S(K) \ge 22$, $H^+$ non-$3$-connected $\ge 24$, bridgeless Garcia $\min S \le 11$, $k$-atom series $\ge 23k - 1$) and `C32_Bip_m3_M27` ($\max S(K) \ge 29$, $H^+$ non-$3$-connected $\ge 31$, unconditional bridgeless Garcia $\min S \le 14$, $k$-atom series $\ge 30k - 1$).
   - **Non-$3$-Edge-Connected Cubic Counterexample Order Lower Bounds:** By Handshaking parity ($3|V(H_i)| - 2$ even) and disjoint $2$-edge-cut sides $H_1, H_2$, any non-$3$-edge-connected cubic minimal counterexample satisfies **$|V(G)| \ge 48$ (general)** and **$|V(G)| \ge 60$ (bipartite)**.

## Reproduction

```bash
python verify_paper9.py
python verify_paper9.py --fast-c
python verify_paper9.py --full
```
