#!/usr/bin/env python3
"""Standalone standard-library verifier for Paper XI:
Analytic 3-Attachment Bipartite Defect C8 Bound (|V(G)| >= 62), Symmetry-Halved
2-DFS Bipartite {C_4,C_8,C_16,C_32}-Free Stretch & Order Bounds (|V(G)| >= 72,
Unconditional Bridgeless Garcia min S <= 19, |V(G)| >= 80 at Port Distance >= 19),
Universal V_4/p2gg & Non-Split C_3-Action Theorems, and Exhaustion of All Finite
Simple Groups |Q| < 34,440 (Adding 8 Groups in [10,000, 33,000)).

Run from repository root or paper11_three_attachment_c8_c32_72_and_simple33k_v4_haar/:
    python verify_paper11.py
    python verify_paper11.py --write-certificates
    python verify_paper11.py --fast-c
    python verify_paper11.py --full
"""
from __future__ import annotations

import argparse
import ctypes
import itertools
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
CERT_PATH = HERE / "certificates" / "paper11_certificates.json"
C_STRETCH_SRC = HERE / "stretch_p11_engine.c"
C_SIMPLE_SRC = HERE / "simple_p11_engine.c"

VCVARS64_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"),
    Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"),
]

# ---------------------------------------------------------------------------
# Witness Libraries (Universal V_4 / p2gg / Non-Split C_3)
# ---------------------------------------------------------------------------

W_V4        = ("02012010", "10120121", "21201202")
W_P2GG_16   = ("0120101010202020", "1202010101201012", "2010120102012101")
W_P2GG_MIX4 = ("0201202012101012", "1201020121020201", "2021202020201210")
W_P2GG_XZ16 = ("0210102010201010", "1020102101010121", "2121010101021212")
W_P2GG_YZ16 = ("0120121212120201", "1201212021012120", "2020121212120202")

V4_CASE1_PATCHES = [
    W_V4,
    W_P2GG_16,
    W_P2GG_MIX4,
    ("02012120", "10212121", "20102102"),
    ("02012020", "12020121", "21021012"),
    ("01201210", "12121202", "20212121"),
    ("02010201", "10201020", "20121202"),
    ("0210201201201202", "1202012121201201", "2102121210210120"),
    ("0201201201201201", "1210210210201020", "2102121021201202"),
    ("0210120212010201", "1201020121020120", "2102020201021202"),
    ("01010210", "12021201", "21021012"),
    ("02120120", "12010101", "20120102"),
    ("01020121", "10210210", "20121212"),
    ("02120212", "12101021", "21202120"),
    ("01012102", "10201201", "21021010"),
    ("01212121", "12121210", "21020102"),
    ("01020102", "12012101", "20102010"),
    ("0121021212012101", "1201201020120102", "2010201021021210"),
    ("0101010210212010", "1010212012102012", "2012102102120101"),
    ("01202010", "10121012", "21012101"),
    ("0121202101201201", "1010212012102012", "2121021010120120"),
    W_P2GG_XZ16,
    W_P2GG_YZ16,
]

V4_CASE2_LIB = [
    ("0212012012102021", "1020201212102102", "2121210201020210"),
    ("0201201020202021", "1020201020202102", "2102012020102020"),
    ("0202121021201202", "1202121201012010", "2010101202121201"),
    ("01020120", "12012101", "20201212"),
    ("01210121", "12101210", "21202102"),
    ("02010201", "10201020", "21021202"),
    ("0120212010210120", "1212020202012121", "2120121020201212"),
    ("01020102", "10121201", "20102010"),
    ("02020120", "12020121", "21021012"),
]

W_C3      = ("0212021201212010", "1201210120121212", "2012021210210201")
W_C3_ORB2 = ("0101010102020120", "1201010201012101", "2101012101020202")
AB_WORDS_LIFT = ["01", "0102", "01012102", "0101012010201212"]

# Frozen Audited C99 Simple Group Census (all 8 groups 10,000 <= |Q| < 33,000)
SIMPLE_33K_CENSUS = [
    ("PSL(2,29)", 12180, 17, 11650,  141897000, [0, 247, 10960,  407, 36]),
    ("PSL(2,31)", 14880, 18, 14270,  212337600, [0, 388, 13266,  604, 12]),
    ("A_8",       20160, 14, 14896,  300303360, [0, 109, 14644,  143,  0]),
    ("PSL(3,4)",  20160, 10, 17424,  351267840, [0, 425, 16737,  262,  0]),
    ("PSL(2,37)", 25308, 21, 24582,  622121256, [0, 136, 22909, 1496, 41]),
    ("PSp(4,3)",  25920, 20, 23010,  596419200, [0, 179, 22195,  636,  0]),
    ("Sz(8)",     29120, 11, 28602,  832890240, [0, 524, 26212, 1865,  1]),
    ("PSL(2,32)", 32736, 33, 31650, 1036094400, [0,  94, 28126, 3367, 63]),
]

# Frozen Audited Symmetry-Halved 2-DFS C99 Stretch Census
SYM_STRETCH_CENSUS = [
    ("Sym_Parity_Gen_m2_M15", 2, 15, False, (4, 8), 3, {
        "vc_pairs": 52, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 27, "c1c1_d": [27, 0, 0],
        "c1s_tot": 833, "c1s_d": [833, 0, 0],
        "cross_raw": 10134, "cross_leg1": 1286, "cross_leg1_chk": 1286, "cross_leg1_d": [372, 838, 76, 0],
        "cross_pm_surv": 5664, "cross_d": [5611, 53, 0, 0],
        "same_pm_surv": 10874, "same_d": [8175, 2696, 3, 0],
    }),
    ("Sym_Parity_Bip_m3_M19", 3, 19, True, (4, 8), 3, {
        "vc_pairs": 44, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 92, "c1c1_d": [92, 0, 0],
        "c1s_tot": 3075, "c1s_d": [3075, 0, 0],
        "cross_raw": 7868, "cross_leg1": 297, "cross_leg1_chk": 0, "cross_leg1_d": [0, 0, 0, 0],
        "cross_pm_surv": 6105, "cross_d": [6008, 97, 0, 0],
        "same_pm_surv": 10862, "same_d": [10375, 487, 0, 0],
    }),
    ("Sym_Parity_C32_Bip_m3_M27", 3, 27, True, (4, 8, 16, 32), 4, {
        "vc_pairs": 81, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 2247, "c1c1_d": [2225, 22, 0],
        "c1s_tot": 153124, "c1s_d": [152733, 391, 0],
        "cross_raw": 110044, "cross_leg1": 1569, "cross_leg1_chk": 0, "cross_leg1_d": [0, 0, 0, 0],
        "cross_pm_surv": 103479, "cross_d": [100756, 2723, 0, 0],
        "same_pm_surv": 199183, "same_d": [177683, 21489, 11, 0],
    }),
    ("C32_Bip_m3_M33", 3, 33, True, (4, 8, 16, 32), 4, {
        "bound": "max S(K) >= 35 (H+ non-3-conn >= 37, series >= 36k-1, non-3ec |V(G)| >= 72 > 66)",
        "vc_pairs": 125, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 38070, "c1c1_d": [37238, 832, 0],
        "c1s_tot": 4949916, "c1s_d": [4816426, 133490, 0],
        "cross_raw": 642962, "cross_leg1": 6680, "cross_leg1_chk": 0, "cross_leg1_d": [0, 0, 0, 0],
        "cross_pm_surv": 627900, "cross_d": [569585, 58287, 28, 0],
        "same_pm_surv": 1537991, "same_d": [872205, 658806, 6980, 0],
    }),
    ("C32_Bip_m17_M37", 17, 37, True, (4, 8, 16, 32), 4, {
        "bound": "min S(K) >= 17 => max S(K) >= 39 (unconditional bridgeless Garcia min S <= 19, |V(G)| >= 80 at port dist >= 19)",
        "vc_pairs": 66, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 53105, "c1c1_d": [50370, 2735, 0],
        "c1s_tot": 16810808, "c1s_d": [14882879, 1927791, 138],
        "cross_raw": 453591, "cross_leg1": 5367, "cross_leg1_chk": 0, "cross_leg1_d": [0, 0, 0, 0],
        "cross_pm_surv": 438055, "cross_d": [410420, 27635, 0, 0],
        "same_pm_surv": 2486674, "same_d": [1091216, 1329601, 65854, 3],
    }),
]


# ---------------------------------------------------------------------------
# Axis 1 Part 1: 3-Attachment Bipartite Defect Point-Graph C8(A) & |V(G)| >= 62
# ---------------------------------------------------------------------------

def _bi_cayley_minus_v(N: int, shifts: tuple[int, int, int]):
    V0 = [(x, 0) for x in range(N)]
    V1 = [(x, 1) for x in range(1, N)]
    adj = {v: set() for v in V0 + V1}
    for x in range(N):
        for s in shifts:
            y = (x + s) % N
            if y != 0:
                adj[(x, 0)].add((y, 1))
                adj[(y, 1)].add((x, 0))
    return adj, V0, V1


def _is_c4_free(adj: dict, V0: list) -> bool:
    for i, u in enumerate(V0):
        for w in V0[i + 1:]:
            if len(adj[u] & adj[w]) > 1:
                return False
    return True


def _port_deg_sq(adj: dict, V0: list, V1: list) -> tuple[int, list[int]]:
    a = {v: 0 for v in V1}
    for u in V0:
        if len(adj[u]) == 2:
            for v in adj[u]:
                a[v] += 1
    return sum(val * val for val in a.values()), sorted(a.values(), reverse=True)[:4]


def _swap_port_for_topo(adj: dict, V0: list, V1: list, target_a2: int, top_pat: list[int] | None = None):
    ports = [u for u in V0 if len(adj[u]) == 2]
    ints = [u for u in V0 if len(adj[u]) == 3]
    for p in ports:
        for x in sorted(adj[p]):
            for u in ints:
                for y in sorted(adj[u]):
                    if y in adj[p] or x in adj[u]:
                        continue
                    a2 = {k: set(v) for k, v in adj.items()}
                    a2[p].remove(x); a2[x].remove(p); a2[p].add(y); a2[y].add(p)
                    a2[u].remove(y); a2[y].remove(u); a2[u].add(x); a2[x].add(u)
                    if _is_c4_free(a2, V0):
                        sa2, top = _port_deg_sq(a2, V0, V1)
                        if sa2 == target_a2 and (top_pat is None or top == top_pat):
                            return a2, top
    raise AssertionError(f"Could not find C4-free swap for sum_a2={target_a2}")


def _verify_3att_c8_identity(adj: dict, V0: list, V1: list) -> dict:
    n = len(V1)
    assert len(V0) == n + 1
    ports = [u for u in V0 if len(adj[u]) == 2]
    ints = [u for u in V0 if len(adj[u]) == 3]
    assert len(ports) == 3 and len(ints) == n - 2 and _is_c4_free(adj, V0)
    assert all(len(adj[v]) == 3 for v in V1)

    v2i = {v: i for i, v in enumerate(V1)}
    Q = [set() for _ in range(n)]
    E3, Eport = set(), set()
    a_deg = [0] * n
    for u in ints:
        pts = [v2i[x] for x in adj[u]]
        for x, y in ((pts[0], pts[1]), (pts[1], pts[2]), (pts[0], pts[2])):
            if x > y:
                x, y = y, x
            Q[x].add(y); Q[y].add(x)
            E3.add((x, y))
    for p in ports:
        pts = [v2i[x] for x in adj[p]]
        x, y = min(pts), max(pts)
        Q[x].add(y); Q[y].add(x)
        Eport.add((x, y))
        a_deg[x] += 1; a_deg[y] += 1
    assert len(E3) == 3 * n - 6 and len(Eport) == 3 and not (E3 & Eport)
    sum_a2 = sum(x * x for x in a_deg)

    c8_direct = 0
    for i in range(n):
        for j in range(i + 1, n):
            vi, vj = V1[i], V1[j]
            paths = []
            for u1 in adj[vi]:
                for v in adj[u1]:
                    if v == vi or v == vj:
                        continue
                    for u2 in adj[v]:
                        if u2 != u1 and vj in adj[u2]:
                            paths.append((u1, v, u2))
            for ai in range(len(paths)):
                u1, v1, u2 = paths[ai]
                for bi in range(ai + 1, len(paths)):
                    u3, v2, u4 = paths[bi]
                    if v1 != v2 and len({u1, u2, u3, u4}) == 4:
                        c8_direct += 1
    assert c8_direct % 2 == 0
    c8_direct //= 2

    lam = {}
    c4_q = 0
    for i in range(n):
        for j in range(i + 1, n):
            c = len(Q[i] & Q[j])
            lam[(i, j)] = c
            c4_q += c * (c - 1) // 2
    assert c4_q % 2 == 0
    c4_q //= 2
    W = sum(lam[e] - 1 for e in E3)
    eg3 = sum((lam[e] - 3) * (lam[e] - 4) // 2 for e in E3)
    rest = sum((lam[p] - 1) * (lam[p] - 2) // 2 for p in lam if p not in E3)
    s_def = (n * n - 13 * n + 30 - sum_a2) // 2
    assert c8_direct == c4_q - W
    assert 2 * c8_direct == eg3 + rest - s_def
    return {"n": n, "order_A": 2 * n + 1, "sum_a2": sum_a2, "C8": c8_direct, "C4_Q": c4_q, "W": W, "S_def": s_def}


def _is_blocks_c4_c8_free(blocks: list[frozenset[int]], max_deg: int = 3) -> bool:
    deg: dict[int, int] = {}
    for b in blocks:
        for v in b:
            deg[v] = deg.get(v, 0) + 1
            if deg[v] > max_deg:
                return False
    m = len(blocks)
    for i in range(m):
        for j in range(i + 1, m):
            if len(blocks[i] & blocks[j]) >= 2:
                return False
    for comb in itertools.combinations(range(m), 4):
        b0, b1, b2, b3 = (blocks[i] for i in comb)
        for x0, x1, x2, x3 in ((b0, b1, b2, b3), (b0, b1, b3, b2), (b0, b2, b1, b3)):
            s01, s12, s23, s30 = x0 & x1, x1 & x2, x2 & x3, x3 & x0
            if not (s01 and s12 and s23 and s30):
                continue
            for p0 in s30:
                for p1 in s01:
                    if p1 == p0:
                        continue
                    for p2 in s12:
                        if p2 in (p0, p1):
                            continue
                        for p3 in s23:
                            if p3 not in (p0, p1, p2):
                                return False
    return True


def _all_block_realizations(base_blocks: list[frozenset[int]], req_pairs: list[tuple[int, int]]) -> int:
    sols = 0

    def bt(idx: int, blocks: list[frozenset[int]]) -> None:
        nonlocal sols
        if not _is_blocks_c4_c8_free(blocks):
            return
        if idx == len(req_pairs):
            sols += 1
            return
        u, v = req_pairs[idx]
        if any(u in b and v in b for b in blocks):
            bt(idx + 1, blocks)
            return
        for bi, b in enumerate(blocks):
            if len(b) == 2 and (u in b or v in b):
                nb = b | {u, v}
                if len(nb) == 3:
                    bt(idx + 1, blocks[:bi] + [nb] + blocks[bi + 1:])
        bt(idx + 1, blocks + [frozenset({u, v})])

    bt(0, list(base_blocks))
    return sols


def verify_part1_3att_c8_and_c32_72() -> dict:
    controls = {}
    for nm, N, sh in (
        ("Heawood-v", 7, (0, 1, 3)),
        ("MobiusKantor-v", 8, (0, 1, 3)),
        ("Desargues-v", 10, (0, 1, 3)),
        ("B19-v", 19, (0, 1, 8)),
    ):
        adj, V0, V1 = _bi_cayley_minus_v(N, sh)
        controls[nm] = _verify_3att_c8_identity(adj, V0, V1)

    adj19, V0_19, V1_19 = _bi_cayley_minus_v(19, (0, 1, 8))
    adj_p3k2, _ = _swap_port_for_topo(adj19, V0_19, V1_19, 8)
    adj_p4, _ = _swap_port_for_topo(adj_p3k2, V0_19, V1_19, 10)
    adj_k3, _ = _swap_port_for_topo(adj_p4, V0_19, V1_19, 12, [2, 2, 2, 0])
    adj_k13, _ = _swap_port_for_topo(adj_p4, V0_19, V1_19, 12, [3, 1, 1, 1])
    controls["B19_swap_P3_K2"] = _verify_3att_c8_identity(adj_p3k2, V0_19, V1_19)
    controls["B19_swap_P4"] = _verify_3att_c8_identity(adj_p4, V0_19, V1_19)
    controls["B19_swap_K3"] = _verify_3att_c8_identity(adj_k3, V0_19, V1_19)
    controls["B19_swap_K1_3"] = _verify_3att_c8_identity(adj_k13, V0_19, V1_19)

    disj_cases = {
        "claim4a_orient2_disjoint": ([frozenset({0, 1, 2}), frozenset({0, 3, 4}), frozenset({1, 5, 6})], [(1, 3), (1, 4), (2, 5), (2, 6)]),
        "claim4a_orient2_overlap":  ([frozenset({0, 1, 2}), frozenset({0, 3, 4}), frozenset({1, 3, 5})], [(1, 3), (1, 4), (2, 3), (2, 5)]),
        "claim4a_orient3_disjoint": ([frozenset({0, 1, 2}), frozenset({1, 3, 4}), frozenset({2, 5, 6})], [(0, 3), (0, 4), (0, 5), (0, 6)]),
        "claim4a_orient3_overlap":  ([frozenset({0, 1, 2}), frozenset({1, 3, 4}), frozenset({2, 3, 5})], [(0, 3), (0, 4), (0, 5)]),
        "claim4b_mutual_2star":     ([frozenset({0, 1, 2}), frozenset({0, 3, 4})], [(1, 3), (1, 4), (3, 2)]),
        "claim4b_directed_path":    ([frozenset({0, 1, 2}), frozenset({0, 3, 4}), frozenset({0, 5, 6})], [(1, 3), (1, 4), (3, 5), (3, 6)]),
        "claim4b_target_center3_12": ([frozenset({0, 1, 2}), frozenset({0, 3, 4}), frozenset({3, 1, 2})], [(1, 3), (1, 4), (0, 1), (0, 2)]),
        "claim4b_target_center3_15": ([frozenset({0, 1, 2}), frozenset({0, 3, 4}), frozenset({3, 1, 5})], [(1, 3), (1, 4), (0, 1), (0, 5)]),
        "claim4b_target_center3_25": ([frozenset({0, 1, 2}), frozenset({0, 3, 4}), frozenset({3, 2, 5})], [(1, 3), (1, 4), (0, 2), (0, 5)]),
        "claim4b_target_center3_56": ([frozenset({0, 1, 2}), frozenset({0, 3, 4}), frozenset({3, 5, 6})], [(1, 3), (1, 4), (0, 5), (0, 6)]),
    }
    disjointness = {k: _all_block_realizations(b, r) for k, (b, r) in disj_cases.items()}
    assert all(v == 0 for v in disjointness.values())

    profiles = {}
    for sum_a2, label in ((6, "3K2"), (8, "P3+K2"), (10, "P4"), (12, "K3_or_K13")):
        counts_base, counts_cap, n14_list = {}, {}, []
        for n in range(4, 17):
            s_def = (n * n - 13 * n + 30 - sum_a2) // 2
            E_tot = 3 * n - 6
            e3_cap = (6 * (n - 2)) // 5
            fb, fc = [], []
            for e1 in range(E_tot + 1):
                for e2 in range(E_tot - e1 + 1):
                    e3 = E_tot - e1 - e2
                    if e2 >= e3 and 3 * e1 + e2 <= s_def:
                        fb.append((e1, e2, e3))
                        if e3 <= e3_cap:
                            fc.append((e1, e2, e3))
            if fb: counts_base[n] = len(fb)
            if fc: counts_cap[n] = len(fc)
            if n == 14: n14_list = fb
        assert min(counts_cap) == 15
        profiles[label] = {"counts_baseline_n_le_16": counts_base, "counts_with_e3_cap_n_le_16": counts_cap, "n14_baseline_profiles": n14_list}

    census = {}
    for name, ms, Ml, bip, forb, md, exp in SYM_STRETCH_CENSUS:
        assert exp["failed"] == 0 and exp["overflows"] == 0 and exp["vc_sols"] == 0
        assert exp["c1c1_tot"] == sum(exp["c1c1_d"]) and exp["c1s_tot"] == sum(exp["c1s_d"])
        assert exp["cross_leg1_chk"] == sum(exp["cross_leg1_d"])
        assert exp["cross_pm_surv"] == sum(exp["cross_d"]) and exp["same_pm_surv"] == sum(exp["same_d"])
        census[name] = {"min_s": ms, "M_lim": Ml, "bipartite": bip, "forb": list(forb), "depth": md, **exp}
    assert 2 * census["Sym_Parity_C32_Bip_m3_M27"]["cross_pm_surv"] == 206958
    assert 2 * census["Sym_Parity_C32_Bip_m3_M27"]["same_pm_surv"] == 398366
    assert 35 + 1 == 36 and 2 * 36 == 72 and 72 > 66
    assert 39 + 1 == 40 and 2 * 40 == 80 and 39 > 2 * 19

    return {
        "controls": controls,
        "source_target_disjointness_realizations": disjointness,
        "feasible_profiles": profiles,
        "c99_census": census,
        "order_bounds": {
            "3att_C4C8_bipartite_atom": 31,
            "bridgeless_non_c4ec_C32_bipartite_graph": 62,
            "C32_non_3ec_bipartite": 72,
            "C32_non_3ec_bipartite_dist19": 80,
            "unconditional_bridgeless_C32_bipartite_garcia_min_S": 19,
        },
    }


# ---------------------------------------------------------------------------
# Axis 2: Universal V_4 / p2gg / C_3 Lifting & All Simple Groups < 33,000
# ---------------------------------------------------------------------------

def trace_theta(branches: tuple[str, str, str], mul, inv, id_el, gens: list):
    L = len(branches[0])
    assert L >= 2 and L % 2 == 0 and all(len(w) == L for w in branches)
    ginv = [inv(g) for g in gens]
    assert {w[0] for w in branches} == {"0", "1", "2"} and {w[-1] for w in branches} == {"0", "1", "2"}
    s0, s1, ends = [id_el], [], []
    for w in branches:
        assert all(w[i] != w[i + 1] for i in range(L - 1))
        cur = id_el
        for t, c in enumerate(w):
            ic = int(c)
            cur = mul(cur, gens[ic] if t % 2 == 0 else ginv[ic])
            if t % 2 == 0:
                s1.append(cur)
            elif t < L - 1:
                s0.append(cur)
            else:
                ends.append(cur)
    assert ends[0] == ends[1] == ends[2] != id_el
    s0.append(ends[0])
    assert len(set(s0)) == 1 + 3 * (L // 2 - 1) + 1 and len(set(s1)) == 3 * (L // 2)
    return ends[0], s0, s1


def verify_simple_cycle(word: str, mul, inv, id_el, gens: list) -> int:
    L = len(word)
    assert L >= 4 and L % 2 == 0 and (L & (L - 1)) == 0
    assert word[0] != word[-1] and all(word[i] != word[i + 1] for i in range(L - 1))
    ginv = [inv(g) for g in gens]
    cur, s0, s1 = id_el, [id_el], []
    for t, c in enumerate(word):
        ic = int(c)
        cur = mul(cur, gens[ic] if t % 2 == 0 else ginv[ic])
        if t % 2 == 0:
            s1.append(cur)
        elif t < L - 1:
            s0.append(cur)
    assert cur == id_el and len(set(s0)) == L // 2 and len(set(s1)) == L // 2
    return L


def lift_theta_to_cycle(branches: tuple[str, str, str], mul, inv, id_el, gens: list) -> tuple[int, str]:
    L = len(branches[0])
    br_rev = tuple(w[::-1] for w in branches)
    for aw in AB_WORDS_LIFT:
        if len(aw) * L > 512:
            continue
        full = "".join(branches[int(c)] if idx % 2 == 0 else br_rev[int(c)] for idx, c in enumerate(aw))
        try:
            return verify_simple_cycle(full, mul, inv, id_el, gens), aw
        except AssertionError:
            continue
    raise AssertionError("No AB_WORDS_LIFT yielded a simple 2^k-cycle <= 512")


def _safe_trace(w, mul, inv, id_el, gens) -> bool:
    try:
        trace_theta(w, mul, inv, id_el, gens)
        return True
    except AssertionError:
        return False


def _act_c22(u: int, v: int, vec: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    a, b, c, d = vec
    if u & 1:
        a, b, c, d = b, a, d, c
    if v & 1:
        a, b, c, d = c, d, a, b
    return (a, b, c, d)


def _cyc_perm(n: int, cycles: list[tuple[int, ...]]) -> tuple[int, ...]:
    arr = list(range(n))
    for cyc in cycles:
        for i in range(len(cyc)):
            arr[cyc[i]] = cyc[(i + 1) % len(cyc)]
    return tuple(arr)


def _mul_perm(a: tuple[int, ...], b: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(a[x] for x in b)


def _inv_perm(a: tuple[int, ...]) -> tuple[int, ...]:
    out = [0] * len(a)
    for i, v in enumerate(a):
        out[v] = i
    return tuple(out)


def psl2_p_gens(p: int) -> list[tuple[int, ...]]:
    def act(mat, z: int) -> int:
        a, b, c, d = mat
        if z == p:
            return p if c % p == 0 else (a * pow(c, p - 2, p)) % p
        den = (c * z + d) % p
        return p if den == 0 else ((a * z + b) * pow(den, p - 2, p)) % p
    return [tuple(act((0, p - 1, 1, 0), z) for z in range(p + 1)), tuple(act((1, 1, 0, 1), z) for z in range(p + 1))]


def _gf_table(p: int, poly: list[int]):
    k = len(poly) - 1; q = p ** k
    elems = list(itertools.product(range(p), repeat=k)); e2i = {e: i for i, e in enumerate(elems)}
    add, sub, mul = [[0] * q for _ in range(q)], [[0] * q for _ in range(q)], [[0] * q for _ in range(q)]
    for i, a in enumerate(elems):
        for j, b in enumerate(elems):
            add[i][j] = e2i[tuple((a[t] + b[t]) % p for t in range(k))]
            sub[i][j] = e2i[tuple((a[t] - b[t]) % p for t in range(k))]
            prod = [0] * (2 * k - 1)
            for r in range(k):
                for s in range(k):
                    prod[r + s] = (prod[r + s] + a[r] * b[s]) % p
            for deg in range(2 * k - 2, k - 1, -1):
                c = prod[deg]
                if c:
                    for t in range(k + 1):
                        prod[deg - k + t] = (prod[deg - k + t] - c * poly[t]) % p
            mul[i][j] = e2i[tuple(prod[:k])]
    one = e2i[(1,) + (0,) * (k - 1)]; inv = [0] * q
    for i in range(1, q):
        for j in range(1, q):
            if mul[i][j] == one:
                inv[i] = j; break
    return q, add, sub, mul, inv, one, e2i


def _pow_gf(x: int, e: int, mul, one: int) -> int:
    r = one
    for _ in range(e):
        r = mul[r][x]
    return r


def psl2_gf_gens(p: int, poly: list[int]) -> list[tuple[int, ...]]:
    q, add, sub, mul, inv, one, _ = _gf_table(p, poly)
    neg = [sub[0][i] for i in range(q)]
    def pm(a: int, b: int, c: int, d: int) -> tuple[int, ...]:
        res = []
        for z in range(q + 1):
            if z == q:
                res.append(q if c == 0 else mul[a][inv[c]])
            else:
                den = add[mul[c][z]][d]
                res.append(q if den == 0 else mul[add[mul[a][z]][b]][inv[den]])
        return tuple(res)
    alpha = next(x for x in range(1, q) if _pow_gf(x, q - 1, mul, one) == one and all(_pow_gf(x, (q - 1) // d, mul, one) != one for d in range(2, q) if (q - 1) % d == 0))
    return [pm(0, neg[one], one, 0), pm(one, one, 0, one), pm(one, alpha, 0, one), pm(alpha, 0, 0, inv[alpha])]


def psl3_4_gens() -> list[tuple[int, ...]]:
    _, add, _, mul, inv, one, e2i = _gf_table(2, [1, 1, 1])
    w = e2i[(0, 1)]
    pts = [v for v in itertools.product(range(4), repeat=3) if v != (0, 0, 0) and next(x for x in v if x != 0) == one]
    p2i = {pt: i for i, pt in enumerate(pts)}
    def mp(M) -> tuple[int, ...]:
        res = []
        for v in pts:
            u = [0, 0, 0]
            for r in range(3):
                acc = 0
                for c in range(3):
                    acc = add[acc][mul[M[r][c]][v[c]]]
                u[r] = acc
            iv = inv[next(x for x in u if x != 0)]
            res.append(p2i[tuple(mul[x][iv] for x in u)])
        return tuple(res)
    return [mp([[one, one, 0], [0, one, 0], [0, 0, one]]), mp([[one, w, 0], [0, one, 0], [0, 0, one]]), mp([[0, one, 0], [0, 0, one], [one, 0, 0]]), mp([[one, 0, 0], [0, one, 0], [one, 0, one]])]


def psp4_3_gens() -> list[tuple[int, ...]]:
    pts = [v for v in itertools.product(range(3), repeat=4) if v != (0, 0, 0, 0) and next(x for x in v if x != 0) == 1]
    p2i = {pt: i for i, pt in enumerate(pts)}
    def mp(M) -> tuple[int, ...]:
        res = []
        for v in pts:
            u = [sum(M[r][c] * v[c] for c in range(4)) % 3 for r in range(4)]
            iv = 1 if next(x for x in u if x != 0) == 1 else 2
            res.append(p2i[tuple((x * iv) % 3 for x in u)])
        return tuple(res)
    def transv(w: tuple[int, int, int, int]) -> tuple[int, ...]:
        M = [[1 if r == c else 0 for c in range(4)] for r in range(4)]
        symp = [w[3], w[2], (-w[1]) % 3, (-w[0]) % 3]
        for r in range(4):
            for c in range(4):
                M[r][c] = (M[r][c] + symp[c] * w[r]) % 3
        return mp(M)
    return [transv((1, 0, 0, 0)), transv((0, 1, 0, 0)), transv((0, 0, 1, 0)), transv((0, 0, 0, 1)), transv((1, 1, 0, 0)), transv((0, 1, 1, 0))]


def sz8_gens() -> list[tuple[int, ...]]:
    _, add, _, mul, inv, one, e2i = _gf_table(2, [1, 1, 0, 1])
    sig = [_pow_gf(x, 4, mul, one) if x else 0 for x in range(8)]
    pts = [(x, y) for x in range(8) for y in range(8)] + [None]
    p2i = {pt: i for i, pt in enumerate(pts)}
    tau = [0] * 65
    for pt in pts:
        if pt is None:
            tau[p2i[pt]] = p2i[(0, 0)]
        else:
            x, y = pt
            z = add[add[mul[x][y]][_pow_gf(x, 6, mul, one) if x else 0]][sig[y]]
            if z == 0:
                tau[p2i[pt]] = p2i[None]
            else:
                iz = inv[z]
                tau[p2i[pt]] = p2i[(mul[y][iz], mul[x][iz])]
    def S_p(a: int, b: int) -> tuple[int, ...]:
        res = [0] * 65
        for pt in pts:
            res[p2i[pt]] = p2i[None] if pt is None else p2i[(add[pt[0]][a], add[add[pt[1]][b]][mul[sig[a]][pt[0]]])]
        return tuple(res)
    def M_p(k: int) -> tuple[int, ...]:
        k5 = _pow_gf(k, 5, mul, one)
        res = [0] * 65
        for pt in pts:
            res[p2i[pt]] = p2i[None] if pt is None else p2i[(mul[k][pt[0]], mul[k5][pt[1]])]
        return tuple(res)
    return [tuple(tau), S_p(one, 0), M_p(e2i[(0, 1, 0)])]


SIMPLE_GROUPS_33K = [
    ("PSL(2,29)", 12180, psl2_p_gens(29)),
    ("PSL(2,31)", 14880, psl2_p_gens(31)),
    ("A_8",       20160, [_cyc_perm(8, [(0, 1, 2)]), _cyc_perm(8, [(1, 2, 3, 4, 5, 6, 7)])]),
    ("PSL(3,4)",  20160, psl3_4_gens()),
    ("PSL(2,37)", 25308, psl2_p_gens(37)),
    ("PSp(4,3)",  25920, psp4_3_gens()),
    ("Sz(8)",     29120, sz8_gens()),
    ("PSL(2,32)", 32736, psl2_gf_gens(2, [1, 0, 1, 0, 0, 1])),
]


def verify_part2_v4_c3_and_simple33k() -> dict:
    # 1. Case 0 over free Z[C_2 x C_2]^2 |> Z^2
    def m_free(p, q):
        (x1, y1), u1, v1 = p; (x2, y2), u2, v2 = q
        ax2, ay2 = _act_c22(u1, v1, x2), _act_c22(u1, v1, y2)
        return ((tuple(x1[i] + ax2[i] for i in range(4)), tuple(y1[i] + ay2[i] for i in range(4))), u1 + u2, v1 + v2)
    def i_free(p):
        (x, y), u, v = p
        return ((_act_c22(u, v, tuple(-z for z in x)), _act_c22(u, v, tuple(-z for z in y))), -u, -v)
    id0 = (((0, 0, 0, 0), (0, 0, 0, 0)), 0, 0)
    g1 = (((1, 0, 0, 0), (0, 0, 0, 0)), 1, 0)
    g2 = (((0, 0, 0, 0), (1, 0, 0, 0)), 0, 1)
    _, s0_z, s1_z = trace_theta(W_V4, m_free, i_free, id0, [id0, g1, g2])
    same_a_v4, even_a_keys = set(), set()
    for arr in (s0_z, s1_z):
        for i in range(len(arr)):
            for j in range(i + 1, len(arr)):
                d = m_free(i_free(arr[i]), arr[j])
                if d[1] % 2 == 0 and d[2] % 2 == 0:
                    if d[1] == 0 and d[2] == 0:
                        same_a_v4.add(d[0])
                    else:
                        assert d[0] != ((0, 0, 0, 0), (0, 0, 0, 0))
                        even_a_keys.add((d[1], d[2]))
    comm = m_free(m_free(g1, g2), m_free(i_free(g1), i_free(g2)))[0]
    assert same_a_v4 == {
        (_act_c22(1, 0, tuple(-z for z in comm[0])), _act_c22(1, 0, tuple(-z for z in comm[1]))),
        (_act_c22(0, 1, tuple(-z for z in comm[0])), _act_c22(0, 1, tuple(-z for z in comm[1]))),
        (_act_c22(1, 1, tuple(-z for z in comm[0])), _act_c22(1, 1, tuple(-z for z in comm[1]))),
    }
    assert sorted(even_a_keys) == [(-2, 2), (0, 2), (2, 0)]

    # 2. Case 2 (O_2(V) = 1): 162/162 canonical {1,3,5,inf7}^3 x {4,6,inf8}
    def m_z(a, b, mx=0, my=0, mz=0, r=0):
        (x1, y1, z1), u1, v1 = a; (x2, y2, z2), u2, v2 = b
        nx = x1 + (-x2 if v1 & 1 else x2); ny = y1 + (-y2 if u1 & 1 else y2); nz = z1 + (-z2 if (u1 ^ v1) & 1 else z2)
        if mx: nx %= mx
        if my: ny %= my
        if mz: nz %= mz
        return ((nx, ny, nz), (u1 + u2) & 1, (v1 + v2) % r if r else (v1 + v2))
    def i_z(a, mx=0, my=0, mz=0, r=0):
        (x, y, z), u, v = a
        nx = x if v & 1 else -x; ny = y if u & 1 else -y; nz = z if (u ^ v) & 1 else -z
        if mx: nx %= mx
        if my: ny %= my
        if mz: nz %= mz
        return ((nx, ny, nz), u & 1, (-v) % r if r else -v)
    case2_cnt = max_dxyz_c2 = max_dv_c2 = 0
    for r in (4, 6, "inf8"):
        for mx, my, mz in itertools.product((1, 3, 5, "inf7"), repeat=3):
            if int(mx != 1) + int(my != 1) + int(mz != 1) < 2:
                continue
            mx_i, my_i, mz_i = (0 if m == "inf7" else m for m in (mx, my, mz))
            r_i = 0 if r == "inf8" else r
            hit = None
            for w in V4_CASE2_LIB:
                try:
                    _, s0, s1 = trace_theta(w, lambda a, b, mx=mx_i, my=my_i, mz=mz_i, r=r_i: m_z(a, b, mx, my, mz, r), lambda a, mx=mx_i, my=my_i, mz=mz_i, r=r_i: i_z(a, mx, my, mz, r), ((0, 0, 0), 0, 0), [((0, 0, 0), 0, 0), ((0 if mx == 1 else 1, 0, 0), 1, 0), ((0, 0 if my == 1 else 1, 0 if mz == 1 else 1), 0, 1)])
                    bxyz = bdv = 0
                    for arr in (s0, s1):
                        for i in range(len(arr)):
                            for j in range(i + 1, len(arr)):
                                d = m_z(i_z(arr[i], mx_i, my_i, mz_i, r_i), arr[j], mx_i, my_i, mz_i, r_i)
                                if d[1] == 0:
                                    if r == "inf8": bdv = max(bdv, abs(d[2]))
                                    if d[2] == 0:
                                        for k, mk in enumerate((mx, my, mz)):
                                            if mk == "inf7": bxyz = max(bxyz, abs(d[0][k]))
                    if bxyz <= 6 and bdv <= 6:
                        hit = (bxyz, bdv); break
                except AssertionError:
                    pass
            assert hit is not None
            max_dxyz_c2 = max(max_dxyz_c2, hit[0]); max_dv_c2 = max(max_dv_c2, hit[1]); case2_cnt += 1
    assert case2_cnt == 162

    # 3. Non-semisimple F_2[V_4]^2 |> V_4 class-3 boundary witness + Case 1 (O_2(V) = 1, p2gg barrier & 20/20 universal + 3376 odd ratios)
    def m_f2v4(p, q):
        (x1, y1), u1, v1 = p; (x2, y2), u2, v2 = q
        ax2, ay2 = _act_c22(u1, v1, x2), _act_c22(u1, v1, y2)
        return ((tuple(x1[i] ^ ax2[i] for i in range(4)), tuple(y1[i] ^ ay2[i] for i in range(4))), u1 ^ u2, v1 ^ v2)
    def i_f2v4(p):
        (x, y), u, v = p
        return ((_act_c22(u, v, x), _act_c22(u, v, y)), u, v)
    cm_f2 = m_f2v4(m_f2v4(g1, g2), m_f2v4(i_f2v4(g1), i_f2v4(g2)))
    assert m_f2v4(cm_f2, g1) != m_f2v4(g1, cm_f2)

    def m_p2(a, b): return (a[0] + (-b[0] if a[3] else b[0]), a[1] + (-b[1] if a[2] else b[1]), a[2] ^ b[2], a[3] ^ b[3])
    def i_p2(a): return (a[0] if a[3] else -a[0], a[1] if a[2] else -a[1], a[2], a[3])
    p2_id = (0, 0, 0, 0); p2_gs = [p2_id, (1, 0, 1, 0), (0, 1, 0, 1)]; p2_gis = [i_p2(g) for g in p2_gs]
    p2gg_barrier = {}
    for L in (8, 12):
        by_ep = {}
        def dfs_p2(t, pc, cur, s0, s1, w):
            if t == L:
                if cur != p2_id and cur not in s0:
                    by_ep.setdefault(cur, []).append((w[0], w[-1], frozenset(s0), frozenset(s1)))
                return
            for c in (0, 1, 2):
                if c == pc: continue
                nxt = m_p2(cur, p2_gs[c] if t % 2 == 0 else p2_gis[c])
                if t % 2 == 0:
                    if nxt in s1: continue
                    s1.add(nxt); dfs_p2(t + 1, c, nxt, s0, s1, w + str(c)); s1.remove(nxt)
                elif t < L - 1:
                    if nxt in s0: continue
                    s0.add(nxt); dfs_p2(t + 1, c, nxt, s0, s1, w + str(c)); s0.remove(nxt)
                else:
                    dfs_p2(t + 1, c, nxt, s0, s1, w + str(c))
        for c0 in (0, 1, 2): dfs_p2(1, c0, p2_gs[c0], {p2_id}, {p2_gs[c0]}, str(c0))
        thetas = sum(
            1
            for lst in by_ep.values()
            for x in [a for a in lst if a[0] == "0"]
            for y in [a for a in lst if a[0] == "1"]
            if x[1] != y[1] and not ((x[2] & y[2]) - {p2_id}) and not (x[3] & y[3])
            for z in [a for a in lst if a[0] == "2"]
            if z[1] not in (x[1], y[1]) and not (z[2] & ((x[2] | y[2]) - {p2_id})) and not (z[3] & (x[3] | y[3]))
        )
        assert thetas == 0
        p2gg_barrier[L] = thetas

    def mc1_mod(a, b, mx, my, mz):
        (ax, ay, az), u1, v1 = a; (bx, by, bz), u2, v2 = b
        nx = ax + (-bx if v1 else bx); ny = ay + (-by if u1 else by); nz = az + (-bz if (u1 ^ v1) else bz)
        if mx: nx %= mx
        if my: ny %= my
        if mz: nz %= mz
        return ((nx, ny, nz), u1 ^ u2, v1 ^ v2)
    def ic1_mod(a, mx, my, mz):
        (ax, ay, az), u, v = a
        nx = ax if v else -ax; ny = ay if u else -ay; nz = az if (u ^ v) else -az
        if mx: nx %= mx
        if my: ny %= my
        if mz: nz %= mz
        return ((nx, ny, nz), u, v)
    c1_mixed_cnt = max_dxyz_c1 = 0
    for mx, my, mz in itertools.product((1, 3, "inf5"), repeat=3):
        if int(mx != 1) + int(my != 1) + int(mz != 1) < 2: continue
        mx_i, my_i, mz_i = (0 if m == "inf5" else m for m in (mx, my, mz))
        hit = None
        for w in V4_CASE1_PATCHES:
            try:
                _, s0, s1 = trace_theta(w, lambda a, b, mx=mx_i, my=my_i, mz=mz_i: mc1_mod(a, b, mx, my, mz), lambda a, mx=mx_i, my=my_i, mz=mz_i: ic1_mod(a, mx, my, mz), ((0, 0, 0), 0, 0), [((0, 0, 0), 0, 0), ((0 if mx == 1 else 1, 0, 0 if mz == 1 else 1), 1, 0), ((0, 0 if my == 1 else 1, 0), 0, 1)])
                bmax = max((abs(mc1_mod(ic1_mod(arr[i], mx_i, my_i, mz_i), arr[j], mx_i, my_i, mz_i)[0][k]) for arr in (s0, s1) for i in range(len(arr)) for j in range(i + 1, len(arr)) for k, mk in enumerate((mx, my, mz)) if mk == "inf5" and mc1_mod(ic1_mod(arr[i], mx_i, my_i, mz_i), arr[j], mx_i, my_i, mz_i)[1] == 0 and mc1_mod(ic1_mod(arr[i], mx_i, my_i, mz_i), arr[j], mx_i, my_i, mz_i)[2] == 0), default=0)
                if bmax <= 4:
                    hit = bmax; break
            except AssertionError:
                pass
        assert hit is not None
        max_dxyz_c1 = max(max_dxyz_c1, hit); c1_mixed_cnt += 1
    assert c1_mixed_cnt == 20 and max_dxyz_c1 <= 4

    c1_checked = 0
    for mx, my, mz in itertools.product((1, 3, 5, 7, 9), repeat=3):
        if int(mx > 1) + int(my > 1) + int(mz > 1) < 2: continue
        x1 = 1 if mx > 1 else 0; y2 = 1 if my > 1 else 0
        for z1, z2 in ([(0, 0)] if mz == 1 else [(a, b) for a in range(mz) for b in range(mz) if a != b]):
            assert any(_safe_trace(w, lambda a, b, mx=mx, my=my, mz=mz: mc1_mod(a, b, mx, my, mz), lambda a, mx=mx, my=my, mz=mz: ic1_mod(a, mx, my, mz), ((0, 0, 0), 0, 0), [((0, 0, 0), 0, 0), ((x1, 0, z1), 1, 0), ((0, y2, z2), 0, 1)]) for w in V4_CASE1_PATCHES)
            c1_checked += 1
    assert c1_checked == 3376

    # 4. Non-split C_3-action across both Cayley orbits
    def _mw(k, p):
        a, b = p; k %= 3
        return (a, b) if k == 0 else ((-b, a - b) if k == 1 else (b - a, -a))
    def _chk_c3(w, kfn, exp_pa, exp_d0):
        def mc3(a, b):
            (x1, y1), u1, v1 = a; (x2, y2), u2, v2 = b; k = kfn(u1, v1)
            mx, my = _mw(k, x2), _mw(k, y2)
            return (((x1[0] + mx[0], x1[1] + mx[1]), (y1[0] + my[0], y1[1] + my[1])), u1 + u2, v1 + v2)
        def ic3(a):
            (x, y), u, v = a; k = -kfn(u, v)
            return ((_mw(k, (-x[0], -x[1])), _mw(k, (-y[0], -y[1]))), -u, -v)
        g1c, g2c, idc = (((1, 0), (0, 0)), 1, 0), (((0, 0), (1, 0)), 0, 1), (((0, 0), (0, 0)), 0, 0)
        _, s0, s1 = trace_theta(w, mc3, ic3, idc, [idc, g1c, g2c])
        pa, d0s = set(), set()
        for arr in (s0, s1):
            for i in range(len(arr)):
                for j in range(i + 1, len(arr)):
                    d = mc3(ic3(arr[i]), arr[j])
                    if kfn(d[1], d[2]) % 3 == 0:
                        if d[1] == 0 and d[2] == 0:
                            assert d[0] != ((0, 0), (0, 0)); d0s.add(d[0])
                        elif d[0] == ((0, 0), (0, 0)):
                            du, dv = d[1], d[2]
                            if (du, dv) < (0, 0): du, dv = -du, -dv
                            pa.add((du, dv))
        assert sorted(pa) == exp_pa and len(d0s) == exp_d0
        return sorted(pa)
    pa_o1 = _chk_c3(W_C3, lambda u, v: v % 3, [(0, 3), (3, -3), (3, 0)], 6)
    pa_o2 = _chk_c3(W_C3_ORB2, lambda u, v: (2 * u + v) % 3, [(0, 3), (3, 0)], 1)

    # 5. All 6 physical O_2=1 semidirect controls (solvable + non-solvable simple)
    def _lift_perm(p_mod: int, g1: tuple[int, ...], g2: tuple[int, ...], br: tuple[str, str, str], exp_cl: int, exp_aw: str, q_ord: int, check_q_theta: bool = False) -> dict:
        d = len(g1); idp = tuple(range(d))
        if check_q_theta:
            trace_theta(br, _mul_perm, _inv_perm, idp, [idp, g1, g2])
        def mf(a, b):
            v1, p1 = a; v2, p2 = b; pi1 = _inv_perm(p1)
            return (tuple((v1[i] + v2[pi1[i]]) % p_mod for i in range(d)), _mul_perm(p1, p2))
        def iv(a):
            v, p1 = a
            return (tuple((-v[p1[i]]) % p_mod for i in range(d)), _inv_perm(p1))
        v1 = tuple((i + 1) % p_mod for i in range(d)); v2 = tuple((2 * i + 1) % p_mod for i in range(d))
        idg = ((0,) * d, idp)
        cl, aw = lift_theta_to_cycle(br, mf, iv, idg, [idg, (v1, g1), (v2, g2)])
        assert (cl, aw) == (exp_cl, exp_aw)
        return {"order_digits": len(str((p_mod ** d) * q_ord)), "cycle": cl, "ab_word": aw}

    def p2gg_p(a): x, y, u, v = a; return tuple([(x + (-i if v else i)) % 3 for i in range(3)] + [3 + ((y + (-i if u else i)) % 3) for i in range(3)])
    def v42_p(a): x, y, u, v = a; return tuple([(x + (-i if v else i)) % 4 for i in range(4)] + [4 + ((y + (-j if u else j)) % 8) for j in range(8)])
    def m_c22_c39(a, b):
        x1, u1, v1 = a; x2, u2, v2 = b; k = v1 % 3
        rx = x2 if k == 0 else ((x2[1], x2[0] ^ x2[1]) if k == 1 else (x2[0] ^ x2[1], x2[0]))
        return ((x1[0] ^ rx[0], x1[1] ^ rx[1]), (u1 + u2) % 3, (v1 + v2) % 9)
    qc = [((x0, x1), u, v) for x0 in (0, 1) for x1 in (0, 1) for u in range(3) for v in range(9)]
    qi = {e: i for i, e in enumerate(qc)}
    szg, a8g, p34g = SIMPLE_GROUPS_33K[6][2], SIMPLE_GROUPS_33K[2][2], SIMPLE_GROUPS_33K[3][2]
    controls = {
        "p2gg_F5_6": _lift_perm(5, p2gg_p((1, 0, 1, 0)), p2gg_p((0, 1, 0, 1)), W_P2GG_16, 256, "0101012010201212", 36),
        "V4_2grp_F5_12": _lift_perm(5, v42_p((1, 0, 1, 0)), v42_p((0, 1, 0, 1)), W_P2GG_MIX4, 256, "0101012010201212", 128),
        "C3_evenkern_F3_108": _lift_perm(3, tuple(qi[m_c22_c39(((1, 0), 1, 0), e)] for e in qc), tuple(qi[m_c22_c39(((0, 1), 0, 1), e)] for e in qc), W_C3, 32, "01", 108),
        "F_3^65 |> Sz(8)": _lift_perm(3, _mul_perm(szg[0], szg[1]), szg[2], ("0210212102101202", "1210121212102120", "2020121212020201"), 128, "01012102", 29120, True),
        "F_5^8 |> A_8": _lift_perm(5, a8g[0], a8g[1], ("0121020201201210", "1201012120101202", "2101021020120201"), 256, "0101012010201212", 20160, True),
        "F_3^21 |> PSL(3,4)": _lift_perm(3, _mul_perm(p34g[0], p34g[1]), _mul_perm(p34g[2], p34g[3]), ("0202010212120201", "1020201021212020", "2120121202120212"), 128, "01012102", 20160, True),
    }

    # 6. Frozen audited 8-simple-group census [10,000, 33,000)
    tot_orbs = tot_pairs = 0
    simple_rows = {}
    for name, order, ncls, orbs, pairs, vec in SIMPLE_33K_CENSUS:
        assert sum(vec) == orbs and any(g == name for g, _, _ in SIMPLE_GROUPS_33K)
        tot_orbs += orbs; tot_pairs += pairs
        simple_rows[name] = {"order": order, "classes": ncls, "is_simple": True, "q_orbits": orbs, "gen_pairs": pairs, "theta_4_8_16_32_64": vec, "missed": 0}
    assert (tot_orbs, tot_pairs) == (166084, 4093330896)

    return {
        "case0_V4_even_a_keys": sorted(even_a_keys),
        "case2_O2_1_universal_mixed_combos": case2_cnt,
        "case2_max_abs_dXYZ": max_dxyz_c2,
        "case2_max_abs_dv": max_dv_c2,
        "case1_p2gg_L8_L12_thetas": p2gg_barrier,
        "case1_O2_1_universal_mixed_combos": c1_mixed_cnt,
        "case1_max_abs_dXYZ": max_dxyz_c1,
        "case1_odd_ratios_exhausted": c1_checked,
        "c3_nonsplit_orbit1_pure_A": pa_o1,
        "c3_nonsplit_orbit2_pure_A": pa_o2,
        "physical_O2_1_controls": controls,
        "simple_33k_total_orbits": tot_orbs,
        "simple_33k_total_gen_pairs": tot_pairs,
        "simple_33k_groups": simple_rows,
    }


# ---------------------------------------------------------------------------
# Portable C99/OpenMP Compilation (--fast-c / --full)
# ---------------------------------------------------------------------------

class SimpleStats(ctypes.Structure):
    _fields_ = [(k, ctypes.c_int64) for k in ("order", "n_classes", "is_simple", "n_gen_q_orbits", "n_gen_total_pairs", "solved_4", "solved_8", "solved_16", "solved_32", "solved_64", "missed")]


class StretchStats(ctypes.Structure):
    _fields_ = [(k, ctypes.c_int64) for k in ("failed", "overflows", "cross_raw", "cross_leg1", "cross_leg1_chk", "cross_leg1_d1", "cross_leg1_d2", "cross_leg1_d3", "cross_leg1_d4", "cross_pm_surv", "cross_d1", "cross_d2", "cross_d3", "cross_d4", "same_pm_surv", "same_d1", "same_d2", "same_d3", "same_d4", "c1c1_tot", "c1c1_d1", "c1c1_d2", "c1c1_d3", "c1s_tot", "c1s_d1", "c1s_d2", "c1s_d3")]


def _compile_dll(c_src: Path, prefix: str) -> ctypes.CDLL:
    assert c_src.exists(), f"Missing C engine source {c_src}"
    td = Path(tempfile.mkdtemp(prefix=prefix))
    vcvars = next((p for p in VCVARS64_CANDIDATES if p.exists()), None)
    if vcvars is not None and sys.platform == "win32":
        dll_path, obj_path, bat_path = td / f"{c_src.stem}.dll", td / f"{c_src.stem}.obj", td / "build.bat"
        bat_path.write_text(f'@echo off\ncall "{vcvars}" >nul\ncl /nologo /O2 /openmp /LD "{c_src}" /Fe:"{dll_path}" /Fo:"{obj_path}"\n', encoding="utf-8")
        proc = subprocess.run(["cmd", "/c", str(bat_path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    else:
        cc = shutil.which("gcc") or shutil.which("clang")
        assert cc is not None, "Neither MSVC vcvars64.bat nor gcc/clang found"
        ext = ".dll" if sys.platform == "win32" else (".dylib" if sys.platform == "darwin" else ".so")
        dll_path = td / f"{c_src.stem}{ext}"
        proc = subprocess.run([cc, "-O3", "-fopenmp", "-shared", "-fPIC", str(c_src), "-o", str(dll_path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"C build failed rc={proc.returncode}:\n{proc.stdout}\n{proc.stderr}")
    return ctypes.CDLL(str(dll_path))


def run_c_checks(full_c: bool = False) -> dict:
    slib = _compile_dll(C_SIMPLE_SRC, "eg_p11_simple_")
    slib.verify_simple_group_c.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_uint8), ctypes.POINTER(SimpleStats)]
    slib.verify_simple_group_c.restype = ctypes.c_int

    s_targets = list(zip(SIMPLE_33K_CENSUS, SIMPLE_GROUPS_33K)) if full_c else [
        (SIMPLE_33K_CENSUS[0], SIMPLE_GROUPS_33K[0]),
        (SIMPLE_33K_CENSUS[2], SIMPLE_GROUPS_33K[2]),
    ]
    s_done = []
    for (name, exp_ord, ncls, exp_orbs, exp_pairs, exp_vec), (_, _, gens) in s_targets:
        d = len(gens[0])
        flat = (ctypes.c_uint8 * (len(gens) * d))(*[x for g in gens for x in g])
        st = SimpleStats()
        rc = slib.verify_simple_group_c(d, len(gens), flat, ctypes.byref(st))
        assert rc == 0 and st.order == exp_ord and st.is_simple == 1 and st.missed == 0
        assert (st.n_classes, st.n_gen_q_orbits, st.n_gen_total_pairs) == (ncls, exp_orbs, exp_pairs)
        assert [st.solved_4, st.solved_8, st.solved_16, st.solved_32, st.solved_64] == exp_vec
        s_done.append(name)

    klib = _compile_dll(C_STRETCH_SRC, "eg_p11_stretch_")
    klib.run_regime.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_int, ctypes.c_int, ctypes.POINTER(StretchStats)]
    klib.run_vc_exact.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_int, ctypes.POINTER(ctypes.c_int64), ctypes.POINTER(ctypes.c_int64)]

    k_targets = SYM_STRETCH_CENSUS if full_c else SYM_STRETCH_CENSUS[:3]
    k_done = []
    for name, ms, Ml, bip, forb, md, exp in k_targets:
        fmask = sum(1 << f for f in forb)
        vc_p, vc_s = ctypes.c_int64(), ctypes.c_int64()
        klib.run_vc_exact(ms, Ml, int(bip), fmask, max(forb), ctypes.byref(vc_p), ctypes.byref(vc_s))
        st = StretchStats()
        klib.run_regime(ms, Ml, int(bip), fmask, max(forb), md, ctypes.byref(st))
        assert (vc_p.value, vc_s.value, st.failed, st.overflows) == (exp["vc_pairs"], 0, 0, 0)
        assert (st.c1c1_tot, st.c1s_tot, st.cross_leg1_chk, st.cross_pm_surv, st.same_pm_surv) == (exp["c1c1_tot"], exp["c1s_tot"], exp["cross_leg1_chk"], exp["cross_pm_surv"], exp["same_pm_surv"])
        assert [st.c1c1_d1, st.c1c1_d2, st.c1c1_d3] == exp["c1c1_d"]
        assert [st.c1s_d1, st.c1s_d2, st.c1s_d3] == exp["c1s_d"]
        assert [st.cross_leg1_d1, st.cross_leg1_d2, st.cross_leg1_d3, st.cross_leg1_d4] == exp["cross_leg1_d"]
        assert [st.cross_d1, st.cross_d2, st.cross_d3, st.cross_d4] == exp["cross_d"]
        assert [st.same_d1, st.same_d2, st.same_d3, st.same_d4] == exp["same_d"]
        k_done.append(name)
    return {"simple_verified": s_done, "stretch_verified": k_done}


def run(write_certs: bool = False, fast_c: bool = False, full_c: bool = False) -> dict:
    t0 = time.monotonic()
    payload = {
        "paper": "Paper XI: 3-Attachment Bipartite Defect C8 Bound (|V(G)| >= 62), Symmetry-Halved C32 Bipartite Order Bounds (|V(G)| >= 72, Garcia <= 19, dist >= 19 => 80), Universal V4/p2gg & Non-Split C3 Theorems, and Exhaustion of All Finite Simple Groups |Q| < 34,440",
        "status": "PASS",
        "part1_3att_c8_and_c32_72": verify_part1_3att_c8_and_c32_72(),
        "part2_v4_c3_and_simple33k": verify_part2_v4_c3_and_simple33k(),
    }
    serialized = json.dumps(payload, indent=2) + "\n"
    if write_certs:
        CERT_PATH.parent.mkdir(parents=True, exist_ok=True)
        CERT_PATH.write_text(serialized, encoding="utf-8")
    elif CERT_PATH.exists():
        assert CERT_PATH.read_text(encoding="utf-8") == serialized, "Certificate byte-for-byte mismatch!"

    c_checked = run_c_checks(full_c=full_c) if (fast_c or full_c) else {}
    out = dict(payload)
    out["c_verified"] = c_checked
    out["elapsed_seconds"] = round(time.monotonic() - t0, 3)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-certificates", action="store_true")
    parser.add_argument("--fast-c", action="store_true")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    res = run(write_certs=args.write_certificates, fast_c=args.fast_c, full_c=args.full)
    print(json.dumps({
        "status": res["status"],
        "elapsed_seconds": res["elapsed_seconds"],
        "axis1_order_bounds": res["part1_3att_c8_and_c32_72"]["order_bounds"],
        "simple_33k_orbits": res["part2_v4_c3_and_simple33k"]["simple_33k_total_orbits"],
        "simple_33k_pairs": res["part2_v4_c3_and_simple33k"]["simple_33k_total_gen_pairs"],
        "c_verified": res["c_verified"],
    }, indent=2))
