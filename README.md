# Erdős–Gyárfás Conjecture — Published Theorems, Manuscripts & Verifiers

[![Verification](https://img.shields.io/badge/verification-11%2F11%20PASS%20(stdlib%20only)-brightgreen)](verify_all.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Release](https://img.shields.io/badge/release-v8.0.0-orange)](https://github.com/OvermanOu/erdos-gyarfas-results/releases/tag/v8.0.0)

Self-contained manuscripts (`Typst` / `PDF` and `LaTeX`), machine-readable JSON certificate bundles, and zero-dependency Python 3 standard-library verifiers advancing the **Erdős–Gyárfás conjecture** (1995): *every finite simple graph of minimum degree at least $3$ contains a simple cycle of length $2^k$ ($k \ge 2$).*

> **繁體中文摘要 / Summary in Traditional Chinese**  
> 本公開倉庫收錄針對 Erdős–Gyárfás 猜想的十一篇完整論文手稿（`.pdf` / `.typ` / `.tex`）、可重現機器證書（`certificates/*.json`）與零外部套件依賴的 Python 3 標準函式庫驗證腳本（外加 Paper IX–XI 之可攜式 C99/OpenMP 加速引擎）：
> 1. **Paper I（無條件至多類 6 冪零群立方 Haar 圖）**：無條件解決所有正規 $2$-子群商為至多類 $4$ 冪零群之立方三平移 Haar 圖（任意質數與指數，奇數階至多類 $4$ 必含 $C_4,C_8,C_{16},C_{32}$）；進一步將自由群 Magnus 展開推至 **6 次（nilpotency class $\le 6$）**，無條件解決所有奇數質數 $p \ge 5$ 與任意指數之至多類 $6$ 有限冪零群（含 Sylow-$3$ 子群至多類 $4$ 之混合群），構造出全質數 $p \ge 2, k \ge 1$ 通用的 $(\mathbb{Z}/p^k\mathbb{Z})\langle X,Y\rangle/(X,Y)^7$ 通用 $C_{64}$ 證書（`992/992` 前綴差整數係數 $\gcd = 1$），並證明類 $\ge 5$ 不存在長度 $32$ 的自由群通用字（`0/288` 閉合）。
> 2. **Paper II（二分立方無 $\{C_4, C_8\}$ 圖之精確 $38$ 頂點下界與 Theta 覆蓋障礙）**：藉點圖 $C_8$ 共度差恆等式與「星-$K_4$ 裝填 + $K_{1,3}$ 區域結構不可能定理」，嚴格證明每個非空簡單無 $\{C_4, C_8\}$ 二分立方圖至少有 $38$ 個頂點（於 $B(19; \{0,1,8\})$ 達到等號，亦涵蓋所有有限度數 $d \le 18$ 的等長二進 Theta 覆蓋）。
> 3. **Paper III（半直積 $C_3$-擴張立方 Haar 圖與二端點構件精確分類）**：無條件證明任意阿貝爾群之半直積 $A \rtimes_\sigma C_3$（$\sigma^3 = \mathrm{id}_A$）立方 Haar 圖必含 $C_4, C_8, C_{16}$ 或 $C_{32}$（於 Eisenstein / Frobenius 情形強化至銳界 $C_{16}$）；於二端點立方構件方面完成健全性雙重校驗之窮舉分類，證明 $4 \le n \le 18$ 零構件存在，確定精確最小階數 $n_{\min}(\{C_4,C_8\}\text{-free}) = 20$（僅餘 `3` 個極值同構類，全含 $C_{16}$ 且命中 $\{3,7\}$，故 $n_{\min}(\{C_4,C_8,C_{16}\}\text{-free}) \ge 22$、分離橋下界 $n \ge 44$、閉合允許最小階數 $n_{\min}^{\mathrm{cl}} = 24$）；並驗證 $4,802$ 頂點 girth-$14$ 無 $\{C_4,C_8,C_{16}\}$ 拉伸見證，以及橫跨全數 $3 \le |G| \le 47$（全 `196` 個 OEIS A000001 群之 `151` 個二生成群、`20,114` 類、`3,518` 無 $\{C_4,C_8\}$ 實例，零遺漏階數）之 $100\%$ 含 $C_{16}$ 與 $\Theta(8,8,8)$ 普查。
> 4. **Paper IV（Klein 瓶、半直積 $C_2$/$C_4$ 銳界 $C_{16}$ 定理與二分構件缺陷點圖 $C_8$ 恆等式）**：證明所有 Klein 瓶群 $\mathcal{K}_0 = \langle a,b \mid a b a^{-1}=b^{-1}\rangle$ 商群、所有半直積 $A \rtimes_\sigma C_2$ 與所有（無額外條件之）$\sigma^4 = \mathrm{id}_A$ 半直積 $A \rtimes_\sigma C_4$ 立方 Haar 圖皆必含 $C_4, C_8$ 或 **$C_{16}$**（並於正規 $2$-核提升下涵蓋 $A \rtimes_\sigma C_{2^r}$、$\mathrm{GL}(2,3)$ 與 $\mathrm{Dic}_{4m}$）；同時推廣 Paper II 恆等式為**二分二端點構件之精確缺陷點圖 $C_8(H)$ 恆等式**，免求解器純解析排除所有 $|V(H)| \le 28$（每側 $n \le 14$）的無 $\{C_4,C_8\}$ 二分二端點立方構件（與 $0\text{--}1$ 端點距離無關）。
> 5. **Paper V（導出中心二進 Theta 提升至冪零類 9、半直積 $C_6$ 完備結晶群定理與任意階構件解析拉伸下界）**：引入正規阿貝爾子群 $A = \gamma_m(H)$ 單步 Theta 提升（僅須正規無須中心），藉由五組自由類 3 $\Theta(16,16,16)$ 見證（涵蓋全 `36/36` 個 $81$ 階類 3 商群）**無條件完全解決所有質數、任意指數與無 Sylow-$3$ 限制之至多類 $7$ 冪零群立方 Haar 圖**（於確切類 7 之 $UT_8(\mathbb{F}_3)$ 提升得 $C_{128}$），並證明類 4 $L=16$ 無共通終點障礙（`0/98,304`）後以雙生 $\Theta(32,32,32)$ 推進至**全質數 $p \ge 5$（及 Sylow-$3$ 類 $\le 7$）之至多類 $9$ 冪零群**（於確切類 9 之 $UT_{10}(\mathbb{F}_5)$ 提升得 $C_{64}, C_{512}$）；第二部分完備化晶體學循環半直積家族 $A \rtimes_\sigma C_m$（$m \in \{1,2,3,4,6\}$），無條件證明 $\sigma^6 = \mathrm{id}_A$ 下之 $A \rtimes_\sigma C_6$ 必含 $C_4, C_8, C_{16}$ 或 $C_{32}$（於 $(\mathbb{Z}_5 \times \mathbb{Z}_5^6) \rtimes C_6$ 達銳界），於分圓多項式 $\Phi_6(\sigma)=\sigma^2-\sigma+1=0$／Frobenius 群強化為銳界 $C_{16}$；第三部分透過 $2$-連通與窮舉 `302,090` 種 Menger–蜘蛛構型消除，無條件證明任意階數 $n$ 無橋簡單 $\{C_4, C_8\}$-free 二端點立方構件必滿足 $\max S(H) \ge 8$（一般，故對所有 $\min S(H) \in \{1,2,3,4\}$ 無條件成立 Garcia 拉伸不等式 $\max S \ge 2 \min S$）與 $\max S(H) \ge 9$（二分），連同精確 $0\text{--}1$ 橋串聯超可加性（$\max S \ge 9k - 1$／$\ge 10k - 1$）。
> 6. **Paper VI（一般可解 $\mathrm{dl} \le 3$ 與小於 $1000$ 階全單純商群之立方 Haar 圖通用定理）**：先於自由亞阿貝爾群 $M_2 = F_2/F_2''$ 構造含 `9` 元射影支撐的 $32$-圈見證 $w_{M_2}$ 與 $w_{12}, w_{13}, W_{C_5}$，搭配 Pappus $\Theta(4,4,4)$ **無條件完全解決任意有限與無窮亞阿貝爾群及正規 $2$-擴張**（$2^k \le 64$）；再以一般非阿貝爾迭代 $\Theta$-複合解決**所有阿貝爾被二面體 $D_n$ ($1 \le n \le \infty$)、雙循環 $\mathrm{Dic}_{4m}$ ($1 \le m \le \infty$)** 及 **全部小於 $1000$ 階非阿貝爾單群**（$A_5, \mathrm{PSL}_2(7), A_6, \mathrm{PSL}_2(8), \mathrm{PSL}_2(11)$ 全 `323,868` 生成對／`141` 軌道 `100%` 通過，如 $F_3^5 \rtimes A_5$ 階 `14,580`）；第三部分結合 `115` 組凍結 $M_2$-閉合 $\Theta(32)$ 見證與全次數 mod-$2$ DDF／Bareiss 結式，無條件證明 **所有奇數階阿貝爾化之有限 $\mathrm{dl}(\Gamma/N) \le 3$ 可解群**（$2 \nmid |(\Gamma/N)/(\Gamma/N)'|$，$O_2(\Gamma)=1$ 時統一界 $2^k \le 512$，含非正規 Sylow-$2$ 如 $C_3^3 \rtimes A_4$）；第四部分藉 $2$-激進商化解偶阿貝爾化之類 $\le 2$ 冪零群、循環交換子 $2$-群（無界類 $D_{2^n}, Q_{2^n}, \mathrm{SD}_{2^n}, M_{2^n}$）、非循環 $S_3$-中心商群，以及 **一切偶階不可約 Frobenius 商群 $V \rtimes C_e$（$p \ge 3$ 奇質數、全體偶數 $e \ge 4$ 至無窮，全 `19/19` 有限群全 Galois 因子 $\times$ 全軌道 `100%` 閉合）**（僅餘 $F_{20}$ Orbit B 且 $A_0 \ne 1$ 一例），並對照切寬 $2$（$D_\infty$）與切寬 $3$（$C_3 \rtimes \mathbb{Z}$）$\Theta(L)$ 拓撲障礙與階 `30,618` 的 $F_3^6 \rtimes F_{42}$ 實體控制。
> 7. **Paper VII（安全 $2+2$ 拆點不可能定理、極小反例覆蓋橋接與位元遮罩多步 `DEAD_V` 構件拉伸界）**：建立一般 $r+(d-r)$ 安全拆點結構理論（臨界埠圖 $T(v)$ 連通分量判準與 $d=4$ 的 `3/11` 同構類），證明**二分模 $3$ 超額守恆定律**（$E_3 \ne 1$ 且二分頂點 $T(v) = \emptyset$），並對**任意** $r \ge 2$ 明確構造 $E_3 = 1$（`2,909` 頂點、`3/3` $C_8$）及二分 $E_3 = 2$（`20,462` 頂點、`H_62` $3$-連通、`6/6` Type-C $C_{16}$）之一般 $3$-連通無 $\{C_4, \dots, C_{2^r}\}$ 障礙群；第二部分對接三角形商 $2$-退化提升（純 $E_3$ 極小性即強迫 $|V_3| > \frac{2}{3}|V|$）、全圍長稠密度不等式 $\frac{|V_3|}{|V|} \ge \frac{4(g-1)}{5g-3}$（$g \ge 10 \implies \frac{36}{47}$）、二分 $1$-團和缺陷 $E_3 \ge 3$ 與 $2$-邊割 $3$-連通原子對接；第三部分導入 $O(1)$ 蜘蛛過濾與增量位元遮罩 3 步 `DEAD_V` 引擎，將全域無 $\{C_4, C_8\}$ 構件拉伸推至 **一般 $\max S(K) \ge 16$**（非 $3$-連通 $\ge 18$）、**二分 $\max S(K) \ge 21$**（非 $3$-連通 $\ge 23$），並鎖定 $H^+$ $3$-連通一般 $\min S = 13 \implies \ge 19$（無條件無橋 $\min S = 12 \implies \ge 18$）與無條件無橋二分 $\min S = 13 \implies \ge 23$。
> 8. **Paper VIII（零例外偶階 Frobenius、萬有反演商群、$M_2$ 障壁與中心亞阿貝爾 Frobenius 通用定理）**：先閉合 Paper VI 殘留之 $F_{20}$ Orbit B 雙共軛根（$t \in \{2,3\}$），使偶階不可約 Frobenius（$e \ge 4$）達成零例外；再藉萬有奇核反演前像 $U_{\mathrm{inv}} = \mathbb{Z} \rtimes_{\mathrm{inv}} \mathbb{Z}^2$（僅含 `[2]` 扭點）與 $D_\infty \times \mathbb{Z}$ 徹底閉合 $C_n \rtimes_{\mathrm{inv}} C_4$（全 $3$ 軌）、$C_n \rtimes_{\mathrm{inv}} C_6$（全 $4$ 非交換軌）與 $D_{2n} \times C_r$ 典範對合軌道（對照 $D_\infty \times C_2$ 與 $K_0$ 之 $L \le 12$ 障礙）；第三部分證明自由亞阿貝爾群 $M_2$ 在 $L \in \{8,12,16\}$ 為零 $\Theta$ 並以 $M_2$-閉合 $\Theta(32)$ 與 **Haar Shore-1 $\leftrightarrow$ Inverse-Shift 對偶** 將 $\mathbb{Z}[\omega]\rtimes C_6$ 與 $\mathbb{Z}[i]\rtimes C_4$ 分別壓縮至 `[7]` 與 `[3, 5, 13]`（於階 $> 10^{14}$ 之 $\Gamma_4, \Gamma_{10}$ 實測成 `256`-圈）；第四部分透過 $\mathbb{Z}^2$-平衡 Laurent 結式/GCD 證明 **萬有中心亞阿貝爾 Frobenius 定理**：對任意有限阿貝爾中心因子 $B$ 與任意可約/不可約定點自由 $C_p^d \rtimes C_e$，Orbit A 在**全部 $e \ge 4$ 達到零例外**（$e=3$ 銳減至鴿籠 $F_{21}$）、Orbit B `(0,k),(1,2k)` 在**全部 $e \ge 5$ 達到零例外**，並窮舉閉合 $F_{20}$、$F_{42}$（全 `24` 型）與 $\mathbb{F}_9 \rtimes C_4$ 全軌道（含階 $> 9.3 \times 10^{14}$ 實體控制）。
> 9. **Paper IX（零溢位 C99/OpenMP 構件引擎、無條件 $\min S \le 13$ 二分門檻與 $\{C_4, C_8, C_{16}, C_{32}\}$-free 極小反例階數下限）**：將深度 4 `DEAD_V`、參數化 `forb_mask` 與精確 $V=C$ MRV 回溯編譯為可攜式零溢位 C99/OpenMP 引擎，驗證 `8` 組核心定理全部通過 `failed=0, overflows=0, vc_sols=0`：純 $\{C_4, C_8\}$-free 構件推升至一般 $\max S(K) \ge 18$ 與無橋 $\min S = 13 \implies \ge 20$、二分 $\max S(K) \ge 25$ 且 **$\min S = 13 \implies \ge 27 > 26$ 無條件全面閉合全部奇數二分門檻 $\min S \le 13$**；利用極小反例 $2$-邊割原子不縮邊之遺傳無圈性，推進 $\{C_4, C_8, C_{16}\}$-free 至 $\ge 21$（一般）/ $\ge 27$（二分），並首次確立 $\{C_4, C_8, C_{16}, C_{32}\}$-free 原子界 **$\max S(K) \ge 22$（一般，$H^+$ 非 $3$-連通 $\ge 24$）** 與 **$\max S(K) \ge 29$（二分，$H^+$ 非 $3$-連通 $\ge 31$）**，配合握手奇偶性強制任何非 $3$-邊連通立方極小反例滿足 **$|V(G)| \ge 48$（一般）與 $|V(G)| \ge 60$（二分）**。
> 10. **Paper X（萬有反演亞阿貝爾定理、$|Q| < 10{,}000$ 有限單群 `100%` 窮舉閉合與 2-DFS 極小反例階數界 $|V(G)| \ge 68, 52$）**：首先透過 $2$-維萬有反演前像 $U_{\mathrm{inv},2} = \mathbb{Z}^2 \rtimes_{\mathrm{inv}} \mathbb{Z}^2$ 在 $(2a_1, 2a_2) \in A^2$ 全五大分枝消除一切核奇偶與循環商群假設，使**任意** $2$-生成非阿貝爾反演亞阿貝爾商群（含階 `1,125,000` 偶核實體控制）非退化至 Paper VI 即取得無關 $v_2$ 之 $\Theta(8)/\Theta(16)$，僅留唯一 Cutwidth-$3$ 銳界 $C_3 \rtimes_{\mathrm{inv}} C_{2m}$（$2m \ge 8$）；其次以 `simple_p10_engine.c` 完成 $1{,}000 \le |Q| < 10{,}000$ 全部 `11` 個有限單群（含 $\mathrm{PSL}_2(13..27)$、$A_7$、$\mathrm{PSL}_3(3)$、$\mathrm{PSU}_3(3)$ 與散在單群 **$M_{11}$**，共 `51,358` 軌道、`334,041,624` 組生成對）第一原理單純性與零遺漏窮舉（`total_missed = 0`），配合 $O_2=1$ 實體提升至階 $8.95 \times 10^9$；第三於 `stretch_p10_engine.c` 導入雙趟 DFS 預計算與度 $2$ 鏈跳躍（`~8.9x` 加速），將 $\{C_4,C_8,C_{16},C_{32}\}$-free 原子界推升至 **$\max S(K) \ge 33$（二分）** 與 **$\max S(K) \ge 24$（一般）**，迫使任何非 $3$-邊連通立方極小反例滿足 **$|V(G)| \ge 68 > 66$（二分）與 $|V(G)| \ge 52 > 50$（一般）**，雙雙嚴格超越 Ducoffe–Dumitru（2026）門檻。
> 11. **Paper XI（$3$-端點二分缺陷 $C_8$ 界 $|V(G)| \ge 62$、對稱折半二分 $C_{32}$ 界 $|V(G)| \ge 72$ 與 Garcia $\min S \le 19$、通用 $V_4$/$C_3$ 亞阿貝爾定理與 $|Q| < 34{,}440$ 有限單群全窮舉）**：第一，建立二分 $3$-端點原子精確缺陷點圖恆等式 $C_8(A) = C_4(Q) - \sum_{e \in E_3}(\lambda(e)-1)$（全 `5` 類埠圖 `8` 組對照）、單射風箏映射 $\phi : E_3^{(\lambda=3)} \hookrightarrow E_3^{(\lambda=2)}$ 與源／目標三角形不相交性（$e_3 \le \lfloor \frac{6}{5}(n-2) \rfloor$），解析消除 $n \le 14$ 並確立 **$|V(A)| \ge 31$、$|V(G)| \ge 62$**；第二，於 `stretch_p11_engine.c` 導入 $0 \leftrightarrow 1$ 端點反轉對稱折半與 $O(n)$ BFS 可達檢查，由 **`C32_Bip_m3_M33`** 確立 $\max S(K) \ge 35$（非 $3$-邊連通二分 **$|V(G)| \ge 72 > 66$**），並由 **`C32_Bip_m17_M37`**（$\max S(K) \ge 39$）結合二分奇偶與 Menger 拆解確立**無條件無橋二分 Garcia 不等式至 $\min S(H) \le 19$**（端點距 $\ge 19$ 得 **$|V(G)| \ge 80$**）；第三，完成指數-$2$ 作用（$V_4$）亞阿貝爾定理（Case 0 涵蓋任意 $2$-群；$O_2(V)=1$ 下 Case 1 壁紙群 $p2gg$ $L \le 12$ 零障礙與 `20/20` 混模 / `3,376/3,376` 奇比；Case 2/3/4 `162/162` 混模閉合）及雙 Cayley 軌道非分裂 $C_3$-作用；第四，藉 `simple_p11_engine.c` 完成 $10{,}000 \le |Q| < 33{,}000$ 全數 `8` 個有限單群（含 $\mathrm{Sz}(8)$、$\mathrm{PSp}_4(3)$、$\mathrm{PSL}_3(4)$、$\mathrm{PSL}_2(32)$，共 **`166,084` 軌 / `4,093,330,896` 生成對**）零遺漏窮舉（完成全數 **`24/24`** 個 $|Q| < 34{,}440$ 單群與階 $36$ 位之 $\mathbb{F}_3^{65} \rtimes \mathrm{Sz}(8)$ 提升）。

---

## Papers & Main Results

| Paper | Title & Downloads | Key Theorems & Verified Certificates |
| :--- | :--- | :--- |
| **Paper I** | **Power-of-Two Cycles in Cubic Haar Graphs over Nilpotent Groups of Class at Most Six**<br>[PDF](paper1_nilpotent_haar/paper1_nilpotent_haar.pdf) · [Typst](paper1_nilpotent_haar/paper1_nilpotent_haar.typ) · [LaTeX](paper1_nilpotent_haar/paper1_nilpotent_haar.tex) · [Verifier](paper1_nilpotent_haar/verify_paper1.py) · [Certs](paper1_nilpotent_haar/certificates/paper1_certificates.json) | Unconditional class $\le 4$ (any prime/exponent/3-Sylow + normal $2$-kernels, sharp $C_{32}$ odd-order); unconditional classes $5, 6$ for Sylow-3 class $\le 4$ (all $p \ge 5$ groups of class $\le 6$, verified on $UT_7(\mathbb{F}_5)$ of order $5^{21}$, class $6$, $\exp 25$); universal $(\mathbb{Z}/p^k\mathbb{Z})\langle X,Y\rangle/(X,Y)^7$ $C_{64}$ certificate (`992/992` deg-6 gcds $= 1$); `0/288` deg-5 length-32 barrier; high-girth $UT_4(\mathbb{F}_p)$ & $UT_6(\mathbb{F}_p)/\langle I+E_{16}\rangle$; regular $\Theta(2^k,2^k,2^k)$ covers. |
| **Paper II** | **The Sharp 38-Vertex Bound for $\{C_4, C_8\}$-Free Cubic Bipartite Graphs and Dyadic Theta Cover Obstructions**<br>[PDF](paper2_cubic_bipartite_c4c8/paper2_cubic_bipartite_c4c8.pdf) · [Typst](paper2_cubic_bipartite_c4c8/paper2_cubic_bipartite_c4c8.typ) · [LaTeX](paper2_cubic_bipartite_c4c8/paper2_cubic_bipartite_c4c8.tex) · [Verifier](paper2_cubic_bipartite_c4c8/verify_paper2.py) · [Certs](paper2_cubic_bipartite_c4c8/certificates/paper2_certificates.json) | Exact quadratic $C_8$ point-graph gap identity; Star-$K_4$ & $L(D)$ ($K_{1,3}$) structural obstruction eliminating $n \le 17$ analytically; elimination of $5/6$ profiles + degree-$18$ solver certificate at $n=18$; sharp $38$-vertex minimum ($n \ge 19$) via $B(19;\{0,1,8\})$; dyadic cover obstruction $\Theta(2^k,2^k,2^k)$ for all finite cover degrees $d \le 18$. |
| **Paper III** | **Power-of-Two Cycles in Semidirect $C_3$-Extension Cubic Haar Graphs and Two-Attachment Cubic Gadget Bounds**<br>[PDF](paper3_semidirect_and_gadgets/paper3_semidirect_and_gadgets.pdf) · [Typst](paper3_semidirect_and_gadgets/paper3_semidirect_and_gadgets.typ) · [LaTeX](paper3_semidirect_and_gadgets/paper3_semidirect_and_gadgets.tex) · [Verifier](paper3_semidirect_and_gadgets/verify_paper3.py) · [Certs](paper3_semidirect_and_gadgets/certificates/paper3_certificates.json) | Unconditional $A \rtimes_\sigma C_3$ ($\sigma^3=\mathrm{id}_A$) theorem ($C_4\dots C_{32}$; sharp $C_{16}$ for $1+\sigma+\sigma^2=0$, $|S\bmod A|\le 2$) + $\mathrm{SL}(2,3)$ (`176` pairs); exact two-attachment closure equivalence + bipartite $n\le 36$ bound (sharp at $n=38$); soundness-checked exact $n_{\min}(\{C_4,C_8\}\text{-free}) = 20$ (`0` for $n\le 18$; `3` classes at $n=20$, all girth $3$, non-bipartite, hitting $\{3,7\}$, $C_{16}$ present), forcing $n_{\min}(\{C_4,C_8,C_{16}\}\text{-free}) \ge 22$ (bridge $\ge 44$) and sharp $n_{\min}^{\mathrm{cl}} = 24$ via `MARKSTROM24 - {0,1}`; $4,802$-vertex girth-$14$ $\{C_4,C_8,C_{16}\}$-free stretch witness (`min S = 13`, path `31 >= 26`); zero-gap `3 <= |G| <= 47` census (`151` 2-gen / `196` OEIS groups, `20,114` pairs, `3,518` `{C_4,C_8}`-free classes = `2,752` abelian + `766` nonabelian, `3,518/3,518` contain both $C_{16}$ & $\Theta(8,8,8)$). |
| **Paper IV** | **Sharp $C_{16}$ Bounds for Semidirect $C_2$-, $C_4$-, and Klein-Bottle Cubic Haar Graphs and the Defect Point-Graph $C_8$ Identity for Bipartite Gadgets**<br>[PDF](paper4_semidirect_c2_c4_and_gadget_gap/paper4_semidirect_c2_c4_and_gadget_gap.pdf) · [Typst](paper4_semidirect_c2_c4_and_gadget_gap/paper4_semidirect_c2_c4_and_gadget_gap.typ) · [LaTeX](paper4_semidirect_c2_c4_and_gadget_gap/paper4_semidirect_c2_c4_and_gadget_gap.tex) · [Verifier](paper4_semidirect_c2_c4_and_gadget_gap/verify_paper4.py) · [Certs](paper4_semidirect_c2_c4_and_gadget_gap/certificates/paper4_certificates.json) | Sharp $C_{16}$ for all Klein-bottle quotients $\mathcal{K}_0 = \langle a,b \mid a b a^{-1} = b^{-1} \rangle$ (`w_KB`), all $A \rtimes_\sigma C_2$ (`w_G10`), and **all** general $A \rtimes_\sigma C_4$ ($\sigma^4 = \mathrm{id}_A$ only, `w_G10` in both `(1,0)` and `(1,2)`); Gaussian/Frobenius ($\sigma^2=-\mathrm{id}_A$) direct $16$-words without conjugation; normal $2$-kernel lifting (`A \rtimes_\sigma C_{2^r}`, $\mathrm{GL}(2,3)$ `416` pairs, $\mathrm{Dic}_{4m}$, $C_{13}\rtimes_5 C_4$ `312` classes, $\mathbb{F}_5^4 \rtimes_{\mathrm{shift}} C_4$ order `2,500`, `25` Klein-bottle quotients); Exact Defect Point-Graph $C_8(H)$ identity on `7` controls, local $K_{2,2}$-free capacities (`6, 6, 4, -2`), and solver-free Defect Star-$K_4$ bound $\|V(H)\| \ge 30$ ($n \le 14$) regardless of $p_0\text{--}\ell_0$ distance. |
| **Paper V** | **Derived-Central Dyadic Theta Lifting to Nilpotent Class Nine, Universal Semidirect $C_6$ Cubic Haar Graphs, and Analytic Stretch Bounds for Two-Attachment Cubic Gadgets**<br>[PDF](paper5_theta_lifting_c6_and_gadget_stretch/paper5_theta_lifting_c6_and_gadget_stretch.pdf) · [Typst](paper5_theta_lifting_c6_and_gadget_stretch/paper5_theta_lifting_c6_and_gadget_stretch.typ) · [LaTeX](paper5_theta_lifting_c6_and_gadget_stretch/paper5_theta_lifting_c6_and_gadget_stretch.tex) · [Verifier](paper5_theta_lifting_c6_and_gadget_stretch/verify_paper5.py) · [Certs](paper5_theta_lifting_c6_and_gadget_stretch/certificates/paper5_certificates.json) | Abelian normal $\Theta(2^k,2^k,2^k)$ lifting ($A=\gamma_m(H)$): unconditional nilpotent **class $\le 7$** across **all primes, all exponents, zero Sylow-3 restriction** (`5` class-3 $\Theta(16,16,16)$ triples covering `36/36` order-$81$ quotients; tested on exact class-7 $UT_8(\mathbb{F}_3) \to C_{128}$); `0/98,304` free class-4 $L=16$ barrier + companion $\Theta(32,32,32)$ settling **class $\le 9$** ($p \ge 5$ / Sylow-3 class $\le 7$; tested on exact class-9 $UT_{10}(\mathbb{F}_5) \to C_{64}, C_{512}$) + abelian-by-(class $\le 2$) covers (`T8_plus` `216/216` $UT_3(\mathbb{F}_3)$, MITM `216/216` $M_{27}$); complete crystallographic $A \rtimes_\sigma C_6$ ($\sigma^6=\mathrm{id}_A \implies C_4\dots C_{32}$ sharp on $(\mathbb{Z}_5\times\mathbb{Z}_5^6)\rtimes C_6$ order `468,750`; $\Phi_6(\sigma)=0$ / Frobenius $A \rtimes C_6 \implies$ sharp $C_{16}$; $A \rtimes_\sigma C_{3\cdot 2^r}$; `AGL(1,7)`, `C_{13} |>_4 C_6`, `(C_3 x C_7) |> C_6`); arbitrary-$n$ analytic Menger–spider elimination (`302,090` configs $\to 0$) proving $\max S(H) \ge 8$ (general, unconditional Garcia stretch for $\min S \le 4$), $\max S(H) \ge 9$ (bipartite), and series superadditivity ($\ge 9k-1$ / $\ge 10k-1$). |
| **Paper VI** | **Universal Solvable Derived-Length Three, Even-Order Frobenius, and Finite Simple Quotient Cubic Haar Graphs**<br>[PDF](paper6_solvable_dl3_and_simple_haar/paper6_solvable_dl3_and_simple_haar.pdf) · [Typst](paper6_solvable_dl3_and_simple_haar/paper6_solvable_dl3_and_simple_haar.typ) · [LaTeX](paper6_solvable_dl3_and_simple_haar/paper6_solvable_dl3_and_simple_haar.tex) · [Verifier](paper6_solvable_dl3_and_simple_haar/verify_paper6.py) · [Certs](paper6_solvable_dl3_and_simple_haar/certificates/paper6_certificates.json) | Universal metabelian & normal-$2$-by-metabelian resolution (`W_{M_2}` `9`-elem `Z_supp`, `W_12`/`W_13`/`W_{C_5}`, Pappus $\Theta(4,4,4)$, $2^k \le 64$); universal $A$-by-$D_n$ ($n \le \infty$), $A$-by-$\mathrm{Dic}_{4m}$ ($m \le \infty$), and `100%` across all `323,868` pairs (`141` orbits) of all simple quotients $|Q|<1000$ ($A_5, \mathrm{PSL}_2(7), A_6, \mathrm{PSL}_2(8)$ sharp $L=32$ size-`4,536`, $\mathrm{PSL}_2(11)$; lifted $F_3^5 \rtimes A_5$); **Universal Odd-Abelianization Solvable $\mathrm{dl}(\Gamma/N) \le 3$ Theorem** (`115` frozen $M_2$-closed $\Theta(32)$ wits, `T32_D`, $p=3$ lines, mod-$2$ DDF $\mathcal{E}_2 = \{A_4, F_{56}, F_{80}, F_{240}(0,1)\}$, $2^k \le 512$ when $O_2=1$, incl. $C_3^3 \rtimes A_4$); even-ab class-$\le 2$, $D_{2^n}/Q_{2^n}/\mathrm{SD}_{2^n}/M_{2^n}$, non-cyclic $S_3$-central, and **universal all-even-$e \ge 4$ irreducible Frobenius theorem** (`max |\det|=7 < 14`, `purex7`, `19/19` Galois-complete groups, sole $F_{20}$ Orbit B boundary, $F_3^6 \rtimes F_{42}$ order `30,618` $\to C_{128}$) + Cutwidth-2/3 ($D_\infty$, $C_3 \rtimes \mathbb{Z}$) $\Theta(L)$ obstructions. |
| **Paper VII** | **Impossibility of Safe $2+2$ Vertex Splitting, Minimal-Counterexample Covering Bridge, and Bitmask Multi-Step Stretch Bounds for $\{C_4, C_8\}$-Free Cubic Gadgets**<br>[PDF](paper7_stretch_safe_splitting_and_covering_bridge/paper7_stretch_safe_splitting_and_covering_bridge.pdf) · [Typst](paper7_stretch_safe_splitting_and_covering_bridge/paper7_stretch_safe_splitting_and_covering_bridge.typ) · [LaTeX](paper7_stretch_safe_splitting_and_covering_bridge/paper7_stretch_safe_splitting_and_covering_bridge.tex) · [Verifier](paper7_stretch_safe_splitting_and_covering_bridge/verify_paper7.py) · [Certs](paper7_stretch_safe_splitting_and_covering_bridge/certificates/paper7_certificates.json) | Safe $r+(d-r)$ vertex splitting characterization ($\Delta(T(v)) \le 1$ at $d=4$, `3/11` iso classes), Bipartite Mod-$3$ Excess Conservation ($E_3 \ne 1$, $T(v)=\emptyset$), explicit $3$-conn $\{C_4,\dots,C_{2^r}\}$-free obstructions for **every** $r \ge 2$ (`G1` `2,909v`, $E_3=1$; bipartite `G2` `20,462v`, $E_3=2$, `H_62` $3$-conn); minimal-counterexample covering bridge ($2$-deg triangle lift $|V_3| > \frac{2}{3}|V|$, all-girth density $\frac{4(g-1)}{5g-3}$, bipartite $1$-clique-sum $E_3 \ge 3$, $2$-edge-cut $3$-conn atoms); $O(1)$ spider filter + bitmask multi-step `DEAD_V` proving global **$\max S(K) \ge 16$** (general; non-$3$-conn $\ge 18$), **$\max S(K) \ge 21$** (bipartite; non-$3$-conn $\ge 23$), $H^+$ $3$-conn $\min S=13 \implies \ge 19$ (bridgeless $\min S=12 \implies \ge 18$), and unconditional bridgeless bipartite $\min S=13 \implies \ge 23$. |
| **Paper VIII** | **Exception-Free Even Frobenius, Universal Inversion Quotients, Free Metabelian $M_2$ Barrier, and Universal Central-Metabelian Frobenius Lifting**<br>[PDF](paper8_central_metabelian_frobenius_and_inversion_haar/paper8_central_metabelian_frobenius_and_inversion_haar.pdf) · [Typst](paper8_central_metabelian_frobenius_and_inversion_haar/paper8_central_metabelian_frobenius_and_inversion_haar.typ) · [LaTeX](paper8_central_metabelian_frobenius_and_inversion_haar/paper8_central_metabelian_frobenius_and_inversion_haar.tex) · [Verifier](paper8_central_metabelian_frobenius_and_inversion_haar/verify_paper8.py) · [Certs](paper8_central_metabelian_frobenius_and_inversion_haar/certificates/paper8_certificates.json) | Exception-free even Frobenius ($e \ge 4$) via $F_{20}$ Orbit B ($t \in \{2,3\}$) on $\mathbb{F}_3^4/\mathbb{F}_7^4/C_2^4 \rtimes F_{20}$; universal odd-kernel inversion quotients $U_{\mathrm{inv}} = \mathbb{Z} \rtimes_{\mathrm{inv}} \mathbb{Z}^2$ (`[2]` torsion only) & $D_\infty \times \mathbb{Z}$ closing $C_n \rtimes_{\mathrm{inv}} C_4/C_6$ (`3` + `4` orbits) and involutive $D_{2n}\times C_r$ vs. $L \le 12$ barriers on $D_\infty \times C_2$ / $K_0$; sharp $M_2$ barrier ($0$ Thetas at $L \in \{8,12,16\}$, `144` triple endpoints) + $M_2$-closed $\Theta(32)$ & Shore-1 duality compressing $\mathbb{Z}[\omega]\rtimes C_6$ to `[7]` and $\mathbb{Z}[i]\rtimes C_4$ to `[3,5,13]` ($\Gamma_4, \Gamma_{10}$ order $>10^{14}$); **Universal Central-Metabelian Frobenius Theorem** across arbitrary finite abelian $B$ and irreducible/reducible $C_p^d \rtimes C_e$: **zero exceptions** for $e \ge 4$ Orbit A (`FINITE_ORBIT_A_PATCHES` + `REDUCIBLE_ORBIT_A_PATCHES`, $e=3 \to F_{21}$ $|F_{21}|=21<23<24$) & $e \ge 5$ Orbit B `(0,k),(1,2k)`, plus all-orbit $F_{20}, F_{42}, \mathbb{F}_9\rtimes C_4$ & controls up to $5^{17}\cdot 1{,}224 > 9.3 \times 10^{14}$. |
| **Paper IX** | **Zero-Overflow C99/OpenMP Stretch Engine, Unconditional $\min S \le 13$ Bipartite Bounds, and $\{C_4, C_8, C_{16}, C_{32}\}$-Free Minimal-Counterexample Atom Order Bounds**<br>[PDF](paper9_c99_stretch_and_c32_minimal_atoms/paper9_c99_stretch_and_c32_minimal_atoms.pdf) · [Typst](paper9_c99_stretch_and_c32_minimal_atoms/paper9_c99_stretch_and_c32_minimal_atoms.typ) · [LaTeX](paper9_c99_stretch_and_c32_minimal_atoms/paper9_c99_stretch_and_c32_minimal_atoms.tex) · [C99](paper9_c99_stretch_and_c32_minimal_atoms/stretch_p9_engine.c) · [Verifier](paper9_c99_stretch_and_c32_minimal_atoms/verify_paper9.py) · [Certs](paper9_c99_stretch_and_c32_minimal_atoms/certificates/paper9_certificates.json) | Portable zero-overflow C99/OpenMP depth-4 `DEAD_V` + `forb_mask` + MRV $V=C$ backtracker (`failed=0, overflows=0, vc_sols=0` across `8` regimes); pure $\{C_4, C_8\}$-free $\max S(K) \ge 18$ general (bridgeless $\min S=13 \implies \ge 20$) & $\ge 25$ bipartite (**unconditional bridgeless $\min S=13 \implies \ge 27 > 26$**); hereditary uncontracted $2$-edge-cut minimal-counterexample atoms pushing $\{C_4, C_8, C_{16}\}$-free to $\ge 21$ general / $\ge 27$ bipartite and $\{C_4, C_8, C_{16}, C_{32}\}$-free to **$\max S(K) \ge 22$ general ($H^+$ non-$3$-conn $\ge 24$, $k$-series $\ge 23k-1$)** and **$\max S(K) \ge 29$ bipartite ($H^+$ non-$3$-conn $\ge 31$, unconditional $\min S \le 14$, $k$-series $\ge 30k-1$)**, yielding Handshaking parity lower bounds **$\|V(G)\| \ge 48$ (general)** and **$\|V(G)\| \ge 60$ (bipartite)** for all non-$3$-edge-connected cubic minimal counterexamples. |
| **Paper X** | **Universal Inversion-Metabelian Lifting, Complete Exhaustion of Finite Simple Groups $\|Q\| < 10{,}000$, and 2-DFS Minimal-Counterexample Order Bounds $\|V(G)\| \ge 68, 52$**<br>[PDF](paper10_inversion_metabelian_simple10k_and_c32_order_bounds/paper10_inversion_metabelian_simple10k_and_c32_order_bounds.pdf) · [Typst](paper10_inversion_metabelian_simple10k_and_c32_order_bounds/paper10_inversion_metabelian_simple10k_and_c32_order_bounds.typ) · [LaTeX](paper10_inversion_metabelian_simple10k_and_c32_order_bounds/paper10_inversion_metabelian_simple10k_and_c32_order_bounds.tex) · [C99-Stretch](paper10_inversion_metabelian_simple10k_and_c32_order_bounds/stretch_p10_engine.c) · [C99-Simple](paper10_inversion_metabelian_simple10k_and_c32_order_bounds/simple_p10_engine.c) · [Verifier](paper10_inversion_metabelian_simple10k_and_c32_order_bounds/verify_paper10.py) · [Certs](paper10_inversion_metabelian_simple10k_and_c32_order_bounds/certificates/paper10_certificates.json) | Universal Inversion-Metabelian Theorem via $U_{\mathrm{inv},2} = \mathbb{Z}^2 \rtimes_{\mathrm{inv}} \mathbb{Z}^2$ (arbitrary kernel parity/rank, arbitrary abelian $A$ across all 5 $(2a_1, 2a_2)$ cases, reducing only to Paper VI or Cutwidth-3 $C_3 \rtimes_{\mathrm{inv}} C_{2m}$ for $2m \ge 8$; verified on $\mathbb{F}_5^6 \rtimes (C_6 \rtimes_{\mathrm{inv}} (C_4\times C_3))$ order `1,125,000`); exhaustive C99/OpenMP proof of normal-closure simplicity & `0` missed orbits across all `11` simple groups $1{,}000 \le |Q| < 10{,}000$ (`51,358` orbits, `334,041,624` pairs incl. sporadic **$M_{11}$**, completing $16/16$ simple $|Q|<10{,}000$ + controls up to order `8.95e9`); 2-DFS C99 engine pushing $\{C_4,C_8,C_{16},C_{32}\}$-free atoms to **$\max S(K) \ge 33$ (bipartite)** & **$\max S(K) \ge 24$ (general)**, forcing **$\|V(G)\| \ge 68 > 66$ (bipartite)** and **$\|V(G)\| \ge 52 > 50$ (general)** for all non-$3$-edge-connected cubic minimal counterexamples. |
| **Paper XI** | **Analytic $3$-Attachment Bipartite $C_8$ Bounds ($\|V(G)\| \ge 62$), Symmetry-Halved $C_{32}$ Bipartite Bounds ($\|V(G)\| \ge 72$, Garcia $\le 19$), Universal $V_4$/$C_3$ Lifting, and Complete Exhaustion of Finite Simple Groups $\|Q\| < 34{,}440$**<br>[PDF](paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar/paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.pdf) · [Typst](paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar/paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.typ) · [LaTeX](paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar/paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.tex) · [C99-Stretch](paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar/stretch_p11_engine.c) · [C99-Simple](paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar/simple_p11_engine.c) · [Verifier](paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar/verify_paper11.py) · [Certs](paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar/certificates/paper11_certificates.json) | Analytic $3$-attachment bipartite defect point-graph $C_8(A)$ identity across all `5` port-graph topologies (`8` controls) + injective kite map & source–target disjointness ($e_3 \le \lfloor \frac{6}{5}(n-2)\rfloor$), eliminating $n \le 14$ to prove **$\|V(A)\| \ge 31$**, **$\|V(G)\| \ge 62$** for bridgeless non-c4ec $\{C_4, C_8, C_{16}, C_{32}\}$-free bipartite cubic graphs; symmetry-halved 2-DFS C99 engine (`failed=0, overflows=0, vc_sols=0`) certifying **$\max S(K) \ge 35$ (`C32_Bip_m3_M33`, non-3ec $\|V(G)\| \ge 72 > 66$)** and **$\max S(K) \ge 39$ at $\min S \ge 17$ (`C32_Bip_m17_M37`, unconditional bridgeless bipartite Garcia $\min S \le 19$, $\|V(G)\| \ge 80$ at port dist $\ge 19$)**; universal $V_4$-metabelian (unrestricted Case 0 incl. $2$-groups; $O_2(V)=1$ Cases 1–4 atop $p2gg$ $L \le 12$ barrier: `20/20` + `3,376` odd ratios & `162/162`) + dual-orbit non-split $C_3$-action; complete C99 exhaustion of all `8` simple groups $10{,}000 \le |Q| < 33{,}000$ (`166,084` orbits, `4,093,330,896` pairs incl. **$\mathrm{Sz}(8)$**, **`0` missed**), finishing all **`24/24`** simple groups $\|Q\| < 34{,}440$ + $\mathbb{F}_3^{65} \rtimes \mathrm{Sz}(8)$. |

---

## Comparison with Related Literature (2023–2026)

| Reference | Regime / Family | Sharpness & Comparison with Our Results |
| :--- | :--- | :--- |
| Liu–Montgomery (*J. Amer. Math. Soc.* 36, 2023) | Sufficiently large average degree | Leaves bounded-degree / cubic graphs completely open. |
| Markström (*Congr. Numer.* 171, 2004); Garcia (`arXiv:2609.04686`, 2026) | Small $\{4,8\}$-free bounds & two-attachment stretch | Cubic $f(3)=24$ (Markström) & general $\delta \ge 3$ $n \ge 24$ (Garcia). Papers III, V, VII & IX establish $n_{\min}(\{C_4,C_8\}\text{-free}) = 20$, $n_{\min}^{\mathrm{cl}} = 24$, $\max S(K) \ge 18$ general ($\min S \le 9$, bridgeless $\min S=13 \implies \ge 20$) and $\ge 25$ bipartite (**unconditional bridgeless $\min S=13 \implies \ge 27 > 26$**), plus $\{4,8,16,32\}$-free $\max S(K) \ge 22/29$. |
| Carr (`arXiv:2605.22844`, 2026) | Predominantly cubic structure of minimal counterexamples | Motivates Papers II–V, VII & IX cubic, $E_3(G)$ reduction, safe $2+2$ splitting, all-girth density $\frac{4(g-1)}{5g-3}$, and two-attachment atom reductions. |
| Ducoffe–Dumitru (`arXiv:2609.28594`, 2026) | General $n \ge 41$, cubic $n \ge 50$, bipartite cubic $n \ge 66$ ($\{4,8,16,32\}$-free) | Complements Paper II's sharp $38$-vertex $\{C_4, C_8\}$-free cubic bipartite threshold, Paper IV's $|V(H)| \ge 30$ bipartite gadget bound, Paper VII's covering bridge & $E_3 \ge 3$, Paper IX's $|V(G)| \ge 48/60$, Paper X's non-$3$-edge-connected $|V(G)| \ge 52, 68$, and **Paper XI's non-c4ec bipartite $\|V(G)\| \ge 62$ & non-$3$-edge-connected bipartite $\|V(G)\| \ge 72 > 66$ ($\ge 80$ at port dist $\ge 19$)**. |
| Tranquilli (`arXiv:2608.02675`, 2026) | Cubic bipartite minimal counterexamples $\ge 60$ | Orthogonal computational bound vs. our algebraic/analytic point-graph gap identities and Paper IX's $|V(G)| \ge 60$ non-$3$-edge-connected bipartite atom bound. |
| Burkhart (`arXiv:2611.05060`, 2026) | Odd-order Cayley & finite nilpotent Cayley graphs | Figure-eight & involution arguments fail on cubic non-Cayley Haar graphs. Papers I, III–VI & VIII resolve nilpotent **class $\le 7$** (all primes), **class $\le 9$** ($p \ge 5$), **all metabelian** & abelian-by-$D_n$/$\mathrm{Dic}_{4m}$/simple $|Q|<1000$, **all odd-abelianization solvable $\mathrm{dl}(\Gamma/N) \le 3$**, **all $U_{\mathrm{inv}}$ odd-kernel inversion quotients**, and **zero-exception even Frobenius ($e \ge 4$) & Universal Central-Metabelian Frobenius ($e \ge 4$ Orbit A / $e \ge 5$ Orbit B)**. |

---

## Reproducing All Verifications

Requires **Python 3.10+** with **zero third-party packages** (standard library only):

```bash
python verify_all.py
```

Or run each paper's standalone verifier individually:

```bash
python paper1_nilpotent_haar/verify_paper1.py
python paper2_cubic_bipartite_c4c8/verify_paper2.py
python paper3_semidirect_and_gadgets/verify_paper3.py
python paper4_semidirect_c2_c4_and_gadget_gap/verify_paper4.py
python paper5_theta_lifting_c6_and_gadget_stretch/verify_paper5.py
python paper6_solvable_dl3_and_simple_haar/verify_paper6.py
python paper7_stretch_safe_splitting_and_covering_bridge/verify_paper7.py
python paper8_central_metabelian_frobenius_and_inversion_haar/verify_paper8.py
python paper9_c99_stretch_and_c32_minimal_atoms/verify_paper9.py
python paper10_inversion_metabelian_simple10k_and_c32_order_bounds/verify_paper10.py
python paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar/verify_paper11.py
# Optional C99/OpenMP native parity checks inside paper9_*/ - paper11_*/:
python paper9_c99_stretch_and_c32_minimal_atoms/verify_paper9.py --fast-c
python paper10_inversion_metabelian_simple10k_and_c32_order_bounds/verify_paper10.py --fast-c
python paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar/verify_paper11.py --fast-c
```

All outputs are checked deterministically against the committed files in `*/certificates/*.json`, and every file in the repository is checksummed in [`SHA256SUMS.txt`](SHA256SUMS.txt).

---

## Repository Structure

```text
.
├── CITATION.cff
├── LICENSE
├── README.md
├── SHA256SUMS.txt
├── verify_all.py
├── paper1_nilpotent_haar/
│   ├── README.md
│   ├── verify_paper1.py
│   ├── certificates/paper1_certificates.json
│   ├── paper1_nilpotent_haar.typ
│   ├── paper1_nilpotent_haar.tex
│   └── paper1_nilpotent_haar.pdf
├── paper2_cubic_bipartite_c4c8/
│   ├── README.md
│   ├── verify_paper2.py
│   ├── certificates/paper2_certificates.json
│   ├── paper2_cubic_bipartite_c4c8.typ
│   ├── paper2_cubic_bipartite_c4c8.tex
│   └── paper2_cubic_bipartite_c4c8.pdf
├── paper3_semidirect_and_gadgets/
│   ├── README.md
│   ├── verify_paper3.py
│   ├── certificates/paper3_certificates.json
│   ├── paper3_semidirect_and_gadgets.typ
│   ├── paper3_semidirect_and_gadgets.tex
│   └── paper3_semidirect_and_gadgets.pdf
├── paper4_semidirect_c2_c4_and_gadget_gap/
│   ├── README.md
│   ├── verify_paper4.py
│   ├── certificates/paper4_certificates.json
│   ├── paper4_semidirect_c2_c4_and_gadget_gap.typ
│   ├── paper4_semidirect_c2_c4_and_gadget_gap.tex
│   └── paper4_semidirect_c2_c4_and_gadget_gap.pdf
├── paper5_theta_lifting_c6_and_gadget_stretch/
│   ├── README.md
│   ├── verify_paper5.py
│   ├── certificates/paper5_certificates.json
│   ├── paper5_theta_lifting_c6_and_gadget_stretch.typ
│   ├── paper5_theta_lifting_c6_and_gadget_stretch.tex
│   └── paper5_theta_lifting_c6_and_gadget_stretch.pdf
├── paper6_solvable_dl3_and_simple_haar/
│   ├── README.md
│   ├── verify_paper6.py
│   ├── certificates/paper6_certificates.json
│   ├── paper6_solvable_dl3_and_simple_haar.typ
│   ├── paper6_solvable_dl3_and_simple_haar.tex
│   └── paper6_solvable_dl3_and_simple_haar.pdf
├── paper7_stretch_safe_splitting_and_covering_bridge/
│   ├── README.md
│   ├── verify_paper7.py
│   ├── certificates/paper7_certificates.json
│   ├── paper7_stretch_safe_splitting_and_covering_bridge.typ
│   ├── paper7_stretch_safe_splitting_and_covering_bridge.tex
│   └── paper7_stretch_safe_splitting_and_covering_bridge.pdf
├── paper8_central_metabelian_frobenius_and_inversion_haar/
│   ├── README.md
│   ├── verify_paper8.py
│   ├── certificates/paper8_certificates.json
│   ├── paper8_central_metabelian_frobenius_and_inversion_haar.typ
│   ├── paper8_central_metabelian_frobenius_and_inversion_haar.tex
│   └── paper8_central_metabelian_frobenius_and_inversion_haar.pdf
├── paper9_c99_stretch_and_c32_minimal_atoms/
│   ├── README.md
│   ├── stretch_p9_engine.c
│   ├── verify_paper9.py
│   ├── certificates/paper9_certificates.json
│   ├── paper9_c99_stretch_and_c32_minimal_atoms.typ
│   ├── paper9_c99_stretch_and_c32_minimal_atoms.tex
│   └── paper9_c99_stretch_and_c32_minimal_atoms.pdf
├── paper10_inversion_metabelian_simple10k_and_c32_order_bounds/
│   ├── README.md
│   ├── stretch_p10_engine.c
│   ├── simple_p10_engine.c
│   ├── verify_paper10.py
│   ├── certificates/paper10_certificates.json
│   ├── paper10_inversion_metabelian_simple10k_and_c32_order_bounds.typ
│   ├── paper10_inversion_metabelian_simple10k_and_c32_order_bounds.tex
│   └── paper10_inversion_metabelian_simple10k_and_c32_order_bounds.pdf
└── paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar/
    ├── README.md
    ├── stretch_p11_engine.c
    ├── simple_p11_engine.c
    ├── verify_paper11.py
    ├── certificates/paper11_certificates.json
    ├── paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.typ
    ├── paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.tex
    └── paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar.pdf
```

---

## AI Assistance & Provenance

Portions of the search scripts, symbolic verifiers, and manuscript preparation were assisted by AI systems. Every theorem, proof, finite exhaustion, and numerical certificate was audited by the author and stands on the deterministic standard-library Python verifiers included in this repository.
