# Paper VI: Universal Solvable Derived-Length $\le 3$ and Finite Simple Quotient Cubic Haar Graphs

- Manuscript (LaTeX): [`paper6_solvable_dl3_and_simple_haar.tex`](paper6_solvable_dl3_and_simple_haar.tex)
- Manuscript (Typst / PDF): [`paper6_solvable_dl3_and_simple_haar.typ`](paper6_solvable_dl3_and_simple_haar.typ), [`paper6_solvable_dl3_and_simple_haar.pdf`](paper6_solvable_dl3_and_simple_haar.pdf)
- Standalone Python 3 Verifier: [`verify_paper6.py`](verify_paper6.py)
- Machine-readable Certificate Bundle: [`certificates/paper6_certificates.json`](certificates/paper6_certificates.json)

## Main Results Verified Here

1. **Universal Metabelian & Normal-$2$-by-Metabelian Theorem (Theorem 1.1):** Self-contained resolution of **every** finite or infinite metabelian group $H = \langle a, b \rangle$ ($H'' = 1$, $2^k \le 64$) and normal-$2$-by-metabelian extension via $W_{C_5}$, cyclic $32$-words $w_{12}, w_{13}$ ($\mathrm{span} = 5, 6$), free-metabelian $w_{M_2}$ (`9`-element projective support `Z_supp`), and Pappus $\Theta(4,4,4)$ on $C_3^2$.
2. **Universal Infinite Dihedral ($1 \le n \le \infty$), Dicyclic ($1 \le m \le \infty$), & All Simple Quotients $|Q| < 1000$ (Theorem 1.2):** Resolves all abelian-by-$D_n$ ($W_{D_4}$ in $U_{D_\infty}$, $\mathrm{span} = 3$), all abelian-by-$\mathrm{Dic}_{4m}$ ($\Theta_{\mathrm{Dic}}$ across `m=4..25` & $\mathrm{Dic}_\infty$), and `100%` of generating pairs across `A_5, PSL_2(7), A_6, PSL_2(8)` (incl. sharp $L=32$ orbit of size `4,536`), and `PSL_2(11)` (`323,868` pairs across `141` orbits) with iterated non-abelian $\Theta$-composition (`F_3^5 \rtimes A_5`).
3. **Universal Odd-Abelianization $\mathrm{dl}(\Gamma/N) \le 3$ Solvable Theorem ($2 \nmid |(\Gamma/N)/(\Gamma/N)'|$, Theorem 1.3):** Unconditionally resolves **every** finite group $\Gamma$ with normal $2$-subgroup $N \trianglelefteq \Gamma$ such that $Q := \Gamma/N$ satisfies $\mathrm{dl}(Q) \le 3$ and $2 \nmid |Q/Q'|$ ($2^k \le 512$ when $O_2(\Gamma) = 1$), via `115` frozen $M_2$-closed $\Theta(32)$ witnesses, arbitrary-class $p$-group reductions (`T32_D` + $p=3$ `12/13` lines & `9/9` $M_{\alpha,\beta}$), all-degree characteristic-$p$ & mod-$2$ DDF across `C1, C2, C4, C5`, and exact $\mathcal{E}_2 = \{A_4, F_{56}, F_{80}, F_{240}(0,1)\}$ closure (`C_3^3 \rtimes A_4` with $O_2 = 1$).
4. **Even-Abelianization $\mathrm{dl}(\Gamma/N) \le 3$ & Universal Even Frobenius ($e \ge 4$) vs Cutwidth Obstructions (Theorems 1.4 & 1.5):** Resolves all arbitrary-order class-$\le 2$ nilpotent quotients (`M_{2^n}`, `G_{32b} \cong C_4 \rtimes C_8`), all cyclic-commutator $2$-groups ($D_{2^n}, Q_{2^n}, SD_{2^n}, M_{2^n}$), all non-cyclic $S_3$-central quotients, and **all** even-order irreducible Frobenius quotients $V \rtimes C_e$ ($p \ge 3$ odd, **all even $e \ge 4$**, `19/19` finite $e \ge 8$ Galois-complete groups, $2^k \le 512$ when $O_2(\Gamma) = 1$, sole exception $F_{20}$ Orbit B when $A_0 \ne 1$), paired with exact Cutwidth-2 ($D_\infty$) and Cutwidth-3 ($C_3 \rtimes \mathbb{Z}$) $\Theta(L)$ obstructions.

## Reproduction

```bash
python verify_paper6.py
python verify_paper6.py --full
```
