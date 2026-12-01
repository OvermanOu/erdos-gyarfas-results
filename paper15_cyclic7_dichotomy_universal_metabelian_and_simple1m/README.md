# Paper XV: Exact $7$-Attachment Bipartite Bounds, Cyclic $7$-Edge Cut Dichotomy ($\le 70, 72, 74$), Universal Two-Generator Metabelian Bézout–Nakayama Theorem, and Exhaustion of All $56/56$ Finite Simple Groups $|Q| < 1{,}000{,}000$

- Manuscript (LaTeX): [`paper15_cyclic7_dichotomy_universal_metabelian_and_simple1m.tex`](paper15_cyclic7_dichotomy_universal_metabelian_and_simple1m.tex)
- Manuscript (Typst / PDF): [`paper15_cyclic7_dichotomy_universal_metabelian_and_simple1m.typ`](paper15_cyclic7_dichotomy_universal_metabelian_and_simple1m.typ), [`paper15_cyclic7_dichotomy_universal_metabelian_and_simple1m.pdf`](paper15_cyclic7_dichotomy_universal_metabelian_and_simple1m.pdf)
- Portable C99/OpenMP Atom Exhaustion Engine: [`atom_p15_engine.c`](atom_p15_engine.c)
- Portable C99/OpenMP MITM Simple-Group Engine: [`simple_p15_engine.c`](simple_p15_engine.c)
- Standalone Python 3 Verifier: [`verify_paper15.py`](verify_paper15.py)
- Machine-readable Certificate Bundle: [`certificates/paper15_certificates.json`](certificates/paper15_certificates.json)

## Main Results Verified Here

1. **Complete $k = 7$ Classification, Sharp $|V(A)| \ge 31, 37$ Bounds & Cyclic $7$-Edge Cut Dichotomy:**
   Unconditional proof that any minimal cyclic $7$-edge cut $F = \partial(U)$ in a bridgeless $\{C_4, C_8, C_{16}, C_{32}\}$-free bipartite cubic graph ($\lambda_c(G) \ge 6$) has connected shores, forces non-matching shores ($\max d_F \ge 2$) to be $C_6 + e$ (`7`v) or $\Theta(3,3,3) + e$ (`9`v), and restricts matching shores ($d_F \le 1$) to unique cut-degree parity $\{2, 5\}$ across `196` simple port topologies (`18` with port-$C_4$ lifting to $C_8$, `178` $C_4$-free, `0` at $n = 4$) with `178/178` point-graph $C_8(A)$ identities. `atom_p15_engine.c` establishes exact $\{C_4, C_8\}$-free bound $|V(A)| \ge 31$ (`sols = 0` for $n=4..14$; unique hit `k7_topo105` at $n = 15$, `207,864,872` nodes, explicitly isomorphic to $B(19;\{0,1,8\})-(C_6+v_{\mathrm{ext}})$ with `c6 = 11`), and proves $\{C_4, C_8, C_{16}\}$-free `sols = 0` through $35$ vertices (`208,119,040`, `1,672,993,364`, and `14,014,983,278` nodes at $n=15,16,17$), forcing $|V(A)| \ge 37$. Hence zero matching cyclic $7$-edge cuts exist for $|V(G)| \le 72$ ($|V(G)| \ge 74$), and for $|V(G)| \le 70$ every minimal cyclic $7$-edge cut has a $C_6 + e$ or $\Theta(3,3,3) + e$ side.
2. **Universal Two-Generator Metabelian Theorem over $\mathbb{Z}[x, y]$:**
   Four $M_2$-closed doubled-$\Theta$ witnesses (`W0..W2` length `64`, `W3` length `32`) paired with `4`-hexagon `16`-cycle `W16` yield an `84`-element union difference box $\Delta_{\mathrm{sym}}$ (`42` $\pm$ pairs in $[-5, 5]^2 \setminus \{(0, 0)\}$) certified by **`18/18` explicit $\mathbb{Z}[x, y]$ polynomial identities** (`15` unit-ideal cofactor identities forcing $G = A$ abelian so `W16` closes as `C16` + `3` cofactor identities at `star_mask = 9` showing $\mathfrak{m}_2 = \langle 2, x-1, y-1 \rangle \subseteq I$ alongside explicit $y \cdot f_{W_{16}} \in \mathfrak{m}_2$ closing `W16` into `C16`, totaling `721` terms, `max|c| = 5,488`). Resolves **every** $2$-generator metabelian group (including abelian and class $\le 3$ nilpotent groups) whose abelianization avoids $\Delta_{\mathrm{sym}}$ into a simple `16`-, `32`-, or `64`-cycle (`13/13` graph controls pass).
3. **Complete Exhaustion of All `56/56` Finite Simple Groups $|Q| < 1{,}000{,}000$:**
   `simple_p15_engine.c` (`HALF_REC_CAP = 32768`, 9-target $L \in \{32, 64, 128\}$ fallback closing Hurwitz $(2,3,7)$ pairs) exhausts all `9/9` simple groups $500{,}000 \le |Q| < 1{,}000{,}000$ (`PSL(2,101)`, `PSL(2,103)`, sporadic **$J_2$**, `PSL(2,107)`, `PSL(2,109)`, `PSL(2,113)`, `PSL(2,121)`, `PSL(2,125)`, `PSp(4,4)`) across **`6,381,796` $Q$-orbits (`4,852,206,519,984` pairs)** with **`total_missed = 0`**, completing all **`56/56` finite simple groups $|Q| < 1{,}000{,}000$** (**`10,770,701` orbits, `5,988,731,751,396` pairs, `0` missed** alongside massive non-solvable `256`-cycle lifts: `32`-digit $\mathbb{F}_2^{85} \rtimes \mathrm{PSp}_4(4)$, `101`-digit $\mathbb{F}_2^{315} \rtimes J_2$, and $O_2 = 1$ `55`-digit $\mathbb{F}_3^{102} \rtimes \mathrm{PSL}_2(101)$).

## Reproduction

```bash
python verify_paper15.py
python verify_paper15.py --fast-c
python verify_paper15.py --full
```
