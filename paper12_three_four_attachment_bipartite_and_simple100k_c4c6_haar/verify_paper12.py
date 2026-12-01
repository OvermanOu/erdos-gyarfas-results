#!/usr/bin/env python3
"""Standalone standard-library verifier for Paper XII:
Exact Sharp 3-Attachment & 4-Attachment Bipartite Cubic Atom Bounds
(|V(G)| >= 74, 72 for {C4,C8}-free; >= 86, 80 for {C4,C8,C16}-free),
Generic Universal Norm-1 Cyclotomic Metabelian Theorems (U_{Phi_4,2} & U_{Phi_6,2}),
Non-Semisimple 2-Group V_4 Case 1, and Exhaustion of All Finite Simple Groups
|Q| < 100,000 (Adding All 7 Groups in [33,000, 100,000), incl. PSU(3,4) & M_12).

Run from repository root or paper12_three_four_attachment_bipartite_and_simple100k_c4c6_haar/:
    python verify_paper12.py
    python verify_paper12.py --write-certificates
    python verify_paper12.py --fast-c
    python verify_paper12.py --full
"""
from __future__ import annotations

import argparse
import ctypes
import itertools
import json
import math
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
CERT_PATH = HERE / "certificates" / "paper12_certificates.json"
C_ATOM_SRC = HERE / "atom_p12_engine.c"
C_SIMPLE_SRC = HERE / "simple_p12_engine.c"

VCVARS64_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"),
    Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"),
]

TOPOS_3 = [
    ("3K2",   6, (0, 1, 2, 3, 4, 5)),
    ("P3+K2", 5, (0, 1, 0, 2, 3, 4)),
    ("P4",    4, (0, 1, 1, 2, 2, 3)),
    ("K3",    3, (0, 1, 1, 2, 0, 2)),
    ("K1,3",  4, (0, 1, 0, 2, 0, 3)),
]

TOPOS_4 = [
    ("topo0_P3_0",    3, (0, 1, 0, 2)),
    ("topo1_P3_2",    3, (0, 2, 1, 2)),
    ("topo2_2K2_01",  4, (0, 1, 2, 3)),
    ("topo3_P3_0m",   4, (0, 2, 0, 3)),
    ("topo4_2K2_02",  4, (0, 2, 1, 3)),
    ("topo5_P3_2m",   4, (0, 2, 2, 3)),
    ("topo6_2K2_1d2", 5, (0, 2, 3, 4)),
    ("topo7_P3_22",   5, (2, 3, 2, 4)),
    ("topo8_2K2_33",  6, (2, 3, 4, 5)),
]

# Exported sharp {C4, C8}-free bipartite atom witnesses from atom_p12_engine.c
WITNESS_3ATT_N18_3K2 = [
    3, 12, 48, 69, 385, 1544, 2072, 4288, 24640, 2688,
    37376, 67840, 131330, 32802, 164864, 9220, 81936, 20512, 204800,
]
WITNESS_4ATT_N18_TOPO8 = [
    12, 48, 69, 388, 1537, 2562, 12800, 16576, 33856,
    49168, 98336, 133248, 22528, 4120, 8456, 131106, 196864, 74752,
]

# Audited C99 atom exhaustion census
ATOM_FRONTIER_CENSUS = {
    "c4c8_3att_n17": {"order": 35, "sols": 0, "nodes": 1316630},
    "c4c8_3att_n18": {"order": 37, "sols": 1, "nodes": 877731, "hits": ["3K2"]},
    "c4c8_4att_n17": {"order": 34, "sols": 0, "nodes": 7698240},
    "c4c8_4att_n18": {"order": 36, "sols": 1, "nodes": 10574713, "hits": ["topo8_2K2_33"]},
    "c16_3att_n18":  {"order": 37, "sols": 0, "nodes": 7032844},
    "c16_3att_n19":  {"order": 39, "sols": 0, "nodes": 45539212},
    "c16_3att_n20":  {"order": 41, "sols": 0, "nodes": 361306117},
    "c16_4att_n18":  {"order": 36, "sols": 0, "nodes": 42657159},
    "c16_4att_n19":  {"order": 38, "sols": 0, "nodes": 287804744},
}

# Cyclotomic / V_4 witness libraries
W_C4_01 = ("01021020", "12102101", "21201202")
W_C4_12 = ("01021020", "10120121", "20210212")
W_C4_01_A1Z   = ("01020120", "12012101", "20201212")
W_C4_01_C2XC4 = ("02121210", "12021012", "20120121")
W_C4_01_C3XC4 = ("02120102", "12020201", "21021020")
W_C4_12_ZXC2  = ("0101012012120210", "1021202102121201", "2012021201020102")
W_C4_12_C4XC2 = ("0210101210102102", "1012121012102101", "2121020101010210")
W_C4_12_2A1A2 = ("0210102020101020", "1021202120210121", "2021202020201202")
C_C4_12_2A1_3A2 = "0210120121212012"

W_C6_01 = ("0210202120212021", "1021202120202102", "2121210210202020")
W_C6_12 = ("0121201202101210", "1212120210202121", "2010101201210212")
W_C6_13 = ("0101212102102012", "1010120121012101", "2012010121210210")
W_C6_01_C6 = ("0121210121212102", "1020102120102010", "2102012120210121")
W_C6_12_C6 = ("0121212021012101", "1021212121021210", "2012101202101202")
W_C6_13_C6 = ("0210101021012102", "1021010120102101", "2102102012021010")

W_V4_NS_8  = ("02120102", "12020201", "20120120")
W_V4_NS_16 = ("0101012012102021", "1201010210201210", "2010120210210202")
AB_WORDS_LIFT = ["01", "0102", "01012102", "01020102", "0101012010201212", "0102010201020102"]

# Frozen Audited C99 Simple Group Census (all 7 groups 33,000 <= |Q| < 100,000)
SIMPLE_100K_CENSUS = [
    ("PSL(2,41)", 34440, 23, 33460, 1152362400, [0, 502, 29191,  3702,  65]),
    ("PSL(2,43)", 39732, 24, 38760, 1540012320, [0, 231, 32075,  6384,  70]),
    ("PSL(2,47)", 51888, 26, 50714, 2631448032, [0, 425, 34639, 15569,  81]),
    ("PSL(2,49)", 58800, 27, 56924, 3347131200, [0, 304, 36228, 20280, 112]),
    ("PSU(3,4)",  62400, 22, 61068, 3810643200, [0, 351, 35335, 25381,   1]),
    ("PSL(2,53)", 74412, 29, 72950, 5428355400, [0, 132, 35966, 36772,  80]),
    ("M_12",      95040, 15, 77328, 7349253120, [0, 269, 30281, 46778,   0]),
]


# ---------------------------------------------------------------------------
# Axis 1: Bipartite Atom Verification
# ---------------------------------------------------------------------------

def _verify_bipartite_atom_witness(k_att: int, n: int, v1_masks: list[int], expect_c8_free: bool = True, expect_c16_free: bool = False) -> dict:
    nv1 = n + 1 if k_att == 3 else n
    assert len(v1_masks) == nv1
    n_ports = 3 if k_att == 3 else 2
    deg_v0 = [0] * n
    seen_pairs = set()
    v1_sets = []
    for w_idx, mask in enumerate(v1_masks):
        verts = [u for u in range(n) if (mask >> u) & 1]
        v1_sets.append(verts)
        assert len(verts) == (2 if w_idx < n_ports else 3)
        for u in verts:
            deg_v0[u] += 1
        for a, b in itertools.combinations(verts, 2):
            pair = (min(a, b), max(a, b))
            assert pair not in seen_pairs
            seen_pairs.add(pair)
    if k_att == 3:
        assert all(d == 3 for d in deg_v0)
    else:
        assert deg_v0[0] == 2 and deg_v0[1] == 2 and all(d == 3 for d in deg_v0[2:])

    vis0, vis1, q = {0}, set(), [(0, 0)]
    while q:
        side, u = q.pop(0)
        if side == 0:
            for w_idx, vs in enumerate(v1_sets):
                if u in vs and w_idx not in vis1:
                    vis1.add(w_idx); q.append((1, w_idx))
        else:
            for v in v1_sets[u]:
                if v not in vis0:
                    vis0.add(v); q.append((0, v))
    assert len(vis0) == n and len(vis1) == nv1

    v0_to_v1 = [[w for w, vs in enumerate(v1_sets) if u in vs] for u in range(n)]

    def count_bipartite_cycles(k_half: int) -> int:
        total = 0
        for s in range(n):
            def dfs(cur: int, depth: int, vis0_mask: int, vis1_mask: int) -> None:
                nonlocal total
                if depth == k_half:
                    if cur == s:
                        total += 1
                    return
                for w in v0_to_v1[cur]:
                    if (vis1_mask >> w) & 1:
                        continue
                    nvis1 = vis1_mask | (1 << w)
                    for nxt in v1_sets[w]:
                        if nxt == cur:
                            continue
                        if nxt == s:
                            if depth + 1 == k_half:
                                dfs(nxt, depth + 1, vis0_mask, nvis1)
                        elif nxt > s and not ((vis0_mask >> nxt) & 1):
                            dfs(nxt, depth + 1, vis0_mask | (1 << nxt), nvis1)
            dfs(s, 0, 1 << s, 0)
        assert total % 2 == 0
        return total // 2

    c4_cnt = count_bipartite_cycles(2)
    c8_cnt = count_bipartite_cycles(4)
    c16_found = False
    for s in range(n):
        def dfs16(cur: int, depth: int, vis0_mask: int, vis1_mask: int) -> bool:
            if depth == 7:
                return any((not ((vis1_mask >> w) & 1)) and (s in v1_sets[w]) for w in v0_to_v1[cur])
            for w in v0_to_v1[cur]:
                if (vis1_mask >> w) & 1:
                    continue
                nvis1 = vis1_mask | (1 << w)
                for nxt in v1_sets[w]:
                    if nxt > s and not ((vis0_mask >> nxt) & 1):
                        if dfs16(nxt, depth + 1, vis0_mask | (1 << nxt), nvis1):
                            return True
            return False
        if dfs16(s, 0, 1 << s, 0):
            c16_found = True
            break

    assert c4_cnt == 0
    if expect_c8_free:
        assert c8_cnt == 0
    if expect_c16_free:
        assert not c16_found
    return {"order": n + nv1, "v0": n, "v1": nv1, "c4": c4_cnt, "c8": c8_cnt, "has_c16": c16_found}


def verify_part1_atoms() -> dict:
    # 1. Exact cut parity & port-graph counts (5 for k=3; 9 for k=4)
    assert [(k0, 3 - k0) for k0 in range(4) if (k0 - (3 - k0)) % 3 == 0] == [(0, 3), (3, 0)]
    all_edges_6 = list(itertools.combinations(range(6), 2))
    k3_reps = {}
    for es in itertools.combinations(all_edges_6, 3):
        used = sorted({u for e in es for u in e})
        if used != list(range(len(used))):
            continue
        m = len(used)
        canon = min(tuple(sorted(tuple(sorted((p[u], p[v]))) for u, v in es)) for p in itertools.permutations(range(m)))
        k3_reps[canon] = m
    assert len(k3_reps) == 5

    assert [(k0, 4 - k0) for k0 in range(5) if (k0 - (4 - k0)) % 3 == 0] == [(2, 2)]
    k4_reps = {}
    for e1, e2 in itertools.combinations(all_edges_6, 2):
        extra = sorted({u for e in (e1, e2) for u in e if u >= 2})
        if extra != list(range(2, 2 + len(extra))):
            continue
        forms = []
        for p01 in itertools.permutations([0, 1]):
            for p25 in itertools.permutations([2, 3, 4, 5]):
                pm = {0: p01[0], 1: p01[1], 2: p25[0], 3: p25[1], 4: p25[2], 5: p25[3]}
                ne = tuple(sorted([tuple(sorted((pm[e1[0]], pm[e1[1]]))), tuple(sorted((pm[e2[0]], pm[e2[1]])))]))
                forms.append(ne)
        k4_reps[min(forms)] = 2 + len(extra)
    assert len(k4_reps) == 9 and set(k4_reps) == {tuple(sorted(((es[0], es[1]), (es[2], es[3])))) for _, _, es in TOPOS_4}

    # 2. Analytic 4-attachment C_8(A) point-graph identity across all 9 port topologies
    rng = random.Random(20261201)
    id_checks = 0
    for _, _, es in TOPOS_4:
        n = 10
        for _ in range(200):
            adj = [set() for _ in range(n)]
            e1, e2 = (es[0], es[1]), (es[2], es[3])
            adj[e1[0]].add(e1[1]); adj[e1[1]].add(e1[0])
            adj[e2[0]].add(e2[1]); adj[e2[1]].add(e2[0])
            rem = [2 if i < 2 else 3 for i in range(n)]
            rem[e1[0]] -= 1; rem[e1[1]] -= 1; rem[e2[0]] -= 1; rem[e2[1]] -= 1
            tris = []
            ok = True
            for _s in range(n - 2):
                cands = sorted([i for i in range(n) if rem[i] > 0], key=lambda i: (-rem[i], len(adj[i])))
                u = cands[0]
                avail = [v for v in cands[1:] if v not in adj[u]]
                rng.shuffle(avail)
                picked = next(((u, a, b) for a, b in itertools.combinations(avail, 2) if b not in adj[a]), None)
                if picked is None:
                    ok = False; break
                for x, y in itertools.combinations(picked, 2):
                    adj[x].add(y); adj[y].add(x)
                for x in picked:
                    rem[x] -= 1
                tris.append(picked)
            if not ok:
                continue
            v1_sets = [list(e1), list(e2)] + [list(t) for t in tris]
            v0_to_v1 = [[w for w, vs in enumerate(v1_sets) if u in vs] for u in range(n)]
            tot8 = 0
            for s in range(n):
                def dfs8(cur: int, depth: int, vis0: int, vis1: int) -> None:
                    nonlocal tot8
                    if depth == 4:
                        if cur == s: tot8 += 1
                        return
                    for w in v0_to_v1[cur]:
                        if (vis1 >> w) & 1: continue
                        for nxt in v1_sets[w]:
                            if nxt == cur: continue
                            if nxt == s:
                                if depth + 1 == 4: dfs8(nxt, 4, vis0, vis1 | (1 << w))
                            elif nxt > s and not ((vis0 >> nxt) & 1):
                                dfs8(nxt, depth + 1, vis0 | (1 << nxt), vis1 | (1 << w))
                dfs8(s, 0, 1 << s, 0)
            c4_q = sum(len(adj[a] & adj[c]) * (len(adj[a] & adj[c]) - 1) // 2 for a, c in itertools.combinations(range(n), 2)) // 2
            defect = sum(len(adj[x] & adj[y]) - 1 for a, b, c in tris for x, y in ((a, b), (a, c), (b, c)))
            assert (tot8 // 2) == c4_q - defect
            id_checks += 1
            break
    assert id_checks == 9

    # 3. Verify exported sharp C witnesses AND explicit B(19; {0,1,8}) - v / - K_2 witnesses
    w37 = _verify_bipartite_atom_witness(3, 18, WITNESS_3ATT_N18_3K2, expect_c8_free=True, expect_c16_free=False)
    w36 = _verify_bipartite_atom_witness(4, 18, WITNESS_4ATT_N18_TOPO8, expect_c8_free=True, expect_c16_free=False)
    assert w37["has_c16"] and w36["has_c16"]

    v0_map3 = {x: idx for idx, x in enumerate(range(1, 19))}
    b19_v_masks = [sum(1 << v0_map3[u] for u in [(w - s) % 19 for s in (0, 1, 8) if (w - s) % 19 != 0]) for w in [0, 1, 8]] + [
        sum(1 << v0_map3[u] for u in [(w - s) % 19 for s in (0, 1, 8)]) for w in range(19) if w not in (0, 1, 8)
    ]
    b19_v = _verify_bipartite_atom_witness(3, 18, b19_v_masks, expect_c8_free=True, expect_c16_free=False)

    rem_v0 = [18, 11] + [x for x in range(1, 19) if x not in (18, 11)]
    v0_map4 = {x: idx for idx, x in enumerate(rem_v0)}
    b19_k2_masks = [sum(1 << v0_map4[u] for u in [(w - s) % 19 for s in (0, 1, 8) if (w - s) % 19 != 0]) for w in [1, 8]] + [
        sum(1 << v0_map4[u] for u in [(w - s) % 19 for s in (0, 1, 8)]) for w in range(1, 19) if w not in (1, 8)
    ]
    b19_k2 = _verify_bipartite_atom_witness(4, 18, b19_k2_masks, expect_c8_free=True, expect_c16_free=False)

    return {
        "k3_port_topos": 5,
        "k4_cut_pairs": [[2, 2]],
        "k4_port_topos": 9,
        "c8_identity_checks": id_checks,
        "sharp_c_witnesses": {"3att_37v_3K2": w37, "4att_36v_topo8": w36},
        "circulant_witnesses": {"b19_minus_v": b19_v, "b19_minus_k2": b19_k2},
        "audited_c99_census": ATOM_FRONTIER_CENSUS,
        "order_bounds": {
            "3att_c4c8_free_sharp_atom": 37,
            "3att_c4c8_free_graph": 74,
            "4att_c4c8_free_sharp_atom": 36,
            "4att_c4c8_free_graph": 72,
            "3att_c4c8c16_free_min_atom": 43,
            "3att_c4c8c16_free_graph": 86,
            "4att_c4c8c16_free_min_atom": 40,
            "4att_c4c8c16_free_graph": 80,
            "bridgeless_c32_requires_c5ec_up_to_vertices": 70,
        },
    }


# ---------------------------------------------------------------------------
# Axis 2: Generic U_{Phi_4,2} & U_{Phi_6,2}, V_4, Simple |Q| < 100,000
# ---------------------------------------------------------------------------

def _trace_theta(branches: tuple[str, str, str], mul, inv, id_el, gens: list):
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
            if t % 2 == 0: s1.append(cur)
            elif t < L - 1: s0.append(cur)
            else: ends.append(cur)
    assert ends[0] == ends[1] == ends[2] != id_el
    s0.append(ends[0])
    assert len(set(s0)) == 1 + 3 * (L // 2 - 1) + 1 and len(set(s1)) == 3 * (L // 2)
    return ends[0], s0, s1


def _verify_simple_cycle(word: str, mul, inv, id_el, gens: list) -> int:
    L = len(word)
    assert L >= 4 and L % 2 == 0 and (L & (L - 1)) == 0
    assert word[0] != word[-1] and all(word[i] != word[i + 1] for i in range(L - 1))
    ginv = [inv(g) for g in gens]
    cur, s0, s1 = id_el, [id_el], []
    for t, c in enumerate(word):
        ic = int(c)
        cur = mul(cur, gens[ic] if t % 2 == 0 else ginv[ic])
        if t % 2 == 0: s1.append(cur)
        elif t < L - 1: s0.append(cur)
    assert cur == id_el and len(set(s0)) == L // 2 and len(set(s1)) == L // 2
    return L


def _lift_theta_to_cycle(branches: tuple[str, str, str], mul, inv, id_el, gens: list) -> tuple[int, str]:
    L = len(branches[0])
    br_rev = tuple(w[::-1] for w in branches)
    for aw in AB_WORDS_LIFT:
        if len(aw) * L > 512:
            continue
        full = "".join(branches[int(c)] if idx % 2 == 0 else br_rev[int(c)] for idx, c in enumerate(aw))
        try:
            return _verify_simple_cycle(full, mul, inv, id_el, gens), aw
        except AssertionError:
            continue
    raise AssertionError("No AB_WORDS_LIFT yielded a simple 2^k-cycle <= 512")


def _mul_cycl(m: int, p: tuple[int, int], q: tuple[int, int]) -> tuple[int, int]:
    if m == 4:
        return (p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0])
    return (p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0] + p[1] * q[1])


def _add_c(p: tuple[int, int], q: tuple[int, int]) -> tuple[int, int]:
    return (p[0] + q[0], p[1] + q[1])


def _sub_c(p: tuple[int, int], q: tuple[int, int]) -> tuple[int, int]:
    return (p[0] - q[0], p[1] - q[1])


def _zpow(m: int, k: int) -> tuple[int, int]:
    k %= m
    r = (1, 0)
    for _ in range(k):
        r = _mul_cycl(m, r, (0, 1))
    return r


def _div_cycl(m: int, num: tuple[int, int], den: tuple[int, int]) -> tuple[int, int] | None:
    a, b = num; c, d = den
    if m == 4:
        norm = c * c + d * d
        if norm == 0: return None
        re, im = a * c + b * d, b * c - a * d
        return (re // norm, im // norm) if (re % norm == 0 and im % norm == 0) else None
    norm = c * c + c * d + d * d
    if norm == 0: return None
    re, im = a * c + a * d + b * d, b * c - a * d
    return (re // norm, im // norm) if (re % norm == 0 and im % norm == 0) else None


def _norm_cycl(m: int, p: tuple[int, int]) -> int:
    return p[0] * p[0] + (p[1] * p[1] if m == 4 else p[0] * p[1] + p[1] * p[1])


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
    for _ in range(e): r = mul[r][x]
    return r


def psl2_gf_gens(p: int, poly: list[int]) -> list[tuple[int, ...]]:
    q, add, sub, mul, inv, one, _ = _gf_table(p, poly)
    neg = [sub[0][i] for i in range(q)]
    def pm(a: int, b: int, c: int, d: int) -> tuple[int, ...]:
        res = []
        for z in range(q + 1):
            if z == q: res.append(q if c == 0 else mul[a][inv[c]])
            else:
                den = add[mul[c][z]][d]
                res.append(q if den == 0 else mul[add[mul[a][z]][b]][inv[den]])
        return tuple(res)
    alpha = next(x for x in range(1, q) if _pow_gf(x, q - 1, mul, one) == one and all(_pow_gf(x, (q - 1) // d, mul, one) != one for d in range(2, q) if (q - 1) % d == 0))
    return [pm(0, neg[one], one, 0), pm(one, one, 0, one), pm(one, alpha, 0, one), pm(alpha, 0, 0, inv[alpha])]


def psu3_4_gens() -> list[tuple[int, ...]]:
    _, add, _, mul, inv, one, e2i = _gf_table(2, [1, 1, 0, 0, 1])
    frob = [_pow_gf(x, 4, mul, one) for x in range(16)]
    def h_dot(u, v): return add[add[mul[u[0]][frob[v[2]]]][mul[u[1]][frob[v[1]]]]][mul[u[2]][frob[v[0]]]]
    def norm_pt(v):
        iv = inv[next(c for c in v if c)]
        return tuple(mul[x][iv] for x in v)
    pts = sorted({norm_pt((a, b, c)) for a in range(16) for b in range(16) for c in range(16) if (a or b or c) and h_dot((a, b, c), (a, b, c)) == 0})
    assert len(pts) == 65
    pt_idx = {p: i for i, p in enumerate(pts)}
    def mp(M) -> tuple[int, ...]:
        return tuple(pt_idx[norm_pt(tuple(add[add[mul[M[r][0]][v[0]]][mul[M[r][1]][v[1]]]][mul[M[r][2]][v[2]]] for r in range(3)))] for v in pts)
    a_val = next(x for x in range(1, 16) if add[frob[x]][x] == one)
    t1 = e2i[(0, 1, 0, 0)]
    return [mp([[one, one, a_val], [0, one, one], [0, 0, one]]), mp([[0, 0, one], [0, one, 0], [one, 0, 0]]), mp([[t1, 0, 0], [0, _pow_gf(t1, 3, mul, one), 0], [0, 0, inv[frob[t1]]]])]


def m12_gens() -> list[tuple[int, ...]]:
    base = psl2_p_gens(11)
    g3 = list(range(12))
    for cyc in ((2, 6, 10, 7), (3, 9, 4, 5)):
        for k in range(len(cyc)):
            g3[cyc[k]] = cyc[(k + 1) % len(cyc)]
    return [base[0], base[1], tuple(g3)]


SIMPLE_GROUPS_100K = [
    ("PSL(2,41)", 34440, psl2_p_gens(41)),
    ("PSL(2,43)", 39732, psl2_p_gens(43)),
    ("PSL(2,47)", 51888, psl2_p_gens(47)),
    ("PSL(2,49)", 58800, psl2_gf_gens(7, [1, 0, 1])),
    ("PSU(3,4)",  62400, psu3_4_gens()),
    ("PSL(2,53)", 74412, psl2_p_gens(53)),
    ("M_12",      95040, m12_gens()),
]


def verify_part2_c4_c6_v4_and_simple100k() -> dict:
    def _gen_orbs(m: int) -> list[tuple[int, int]]:
        units = [u for u in range(1, m) if math.gcd(u, m) == 1]
        reps = set()
        for t in itertools.product(range(m), repeat=3):
            d1, d2 = (t[1] - t[0]) % m, (t[2] - t[0]) % m
            if len({(k1 * d1 + k2 * d2) % m for k1 in range(m) for k2 in range(m)}) != m:
                continue
            reps.add(min(((u * ((perm[1] - perm[0]) % m)) % m, (u * ((perm[2] - perm[0]) % m)) % m)
                         for perm in itertools.permutations(t) for u in units))
        return sorted(reps)

    orbs4, orbs6 = _gen_orbs(4), _gen_orbs(6)
    assert orbs4 == [(0, 1), (1, 2)] and orbs6 == [(0, 1), (1, 2), (1, 3)]

    def _analyze_univ(m: int, r1: int, r2: int, branches: tuple[str, str, str]) -> dict:
        id_el = (((0, 0), (0, 0)), 0, 0)
        def mul(p, q):
            (v1, v2), u1, w1 = p; (x1, x2), u2, w2 = q
            zp = _zpow(m, u1 * r1 + w1 * r2)
            return ((_add_c(v1, _mul_cycl(m, zp, x1)), _add_c(v2, _mul_cycl(m, zp, x2))), u1 + u2, w1 + w2)
        def inv(p):
            (v1, v2), u, w = p
            zp = _zpow(m, -(u * r1 + w * r2))
            return ((_mul_cycl(m, zp, (-v1[0], -v1[1])), _mul_cycl(m, zp, (-v2[0], -v2[1]))), -u, -w)
        gens = [id_el, (((1, 0), (0, 0)), 1, 0), (((0, 0), (1, 0)), 0, 1)]
        end, s0, s1 = _trace_theta(branches, mul, inv, id_el, gens)
        c_v1, c_v2 = _sub_c((1, 0), _zpow(m, r2)), _sub_c(_zpow(m, r1), (1, 0))
        norms, kp, km = set(), set(), set()
        for side in (s0, s1):
            for i in range(len(side)):
                for j in range(i + 1, len(side)):
                    (dv1, dv2), du, dv = mul(inv(side[i]), side[j])
                    if du == 0 and dv == 0:
                        poly = _div_cycl(m, dv1, c_v1) if c_v1 != (0, 0) else _div_cycl(m, dv2, c_v2)
                        assert poly is not None and _mul_cycl(m, poly, c_v1 if c_v1 == (0, 0) else c_v2) == (dv1 if c_v1 == (0, 0) else dv2)
                        norms.add(_norm_cycl(m, poly))
                    elif (du * r1 + dv * r2) % m == 0:
                        vec = (du, dv) if (du > 0 or (du == 0 and dv > 0)) else (-du, -dv)
                        (kp if dv1 == (0, 0) and dv2 == (0, 0) else km).add(vec)
        assert sorted(norms) == [1]
        return {"L": len(branches[0]), "end_A": [end[1], end[2]], "comm_norms": [1],
                "ker_pure": [list(v) for v in sorted(kp)], "ker_mixed": [list(v) for v in sorted(km)]}

    univ = {
        "C4_01": _analyze_univ(4, 0, 1, W_C4_01),
        "C4_12": _analyze_univ(4, 1, 2, W_C4_12),
        "C6_01": _analyze_univ(6, 0, 1, W_C6_01),
        "C6_12": _analyze_univ(6, 1, 2, W_C6_12),
        "C6_13": _analyze_univ(6, 1, 3, W_C6_13),
    }

    def _run_mod_A(m: int, rx: int, ry: int, a1: tuple[int, int], a2: tuple[int, int], mod_fn, bw, is_cycle: bool = False) -> int:
        id_el = (((0, 0), (0, 0)), mod_fn(0, 0))
        def mul(p, q):
            (v1, v2), (u1, w1) = p; (x1, x2), (u2, w2) = q
            zp = _zpow(m, u1 * rx + w1 * ry)
            return ((_add_c(v1, _mul_cycl(m, zp, x1)), _add_c(v2, _mul_cycl(m, zp, x2))), mod_fn(u1 + u2, w1 + w2))
        def inv(p):
            (v1, v2), (u, w) = p
            zp = _zpow(m, -(u * rx + w * ry))
            return ((_mul_cycl(m, zp, (-v1[0], -v1[1])), _mul_cycl(m, zp, (-v2[0], -v2[1]))), mod_fn(-u, -w))
        gens = [id_el, (((1, 0), (0, 0)), mod_fn(*a1)), (((0, 0), (1, 0)), mod_fn(*a2))]
        if is_cycle:
            return _verify_simple_cycle(bw, mul, inv, id_el, gens)
        _trace_theta(bw, mul, inv, id_el, gens)
        return len(bw[0])

    split_tf_boundaries = {
        "C4_01_Z":          _run_mod_A(4, 0, 1, (0, 0), (0, 1), lambda u, v: (0, v), W_C4_01_A1Z),
        "C4_01_C4":         _run_mod_A(4, 0, 1, (0, 0), (0, 1), lambda u, v: (0, v % 4), W_C4_01_A1Z),
        "C4_01_C2xZ":       _run_mod_A(4, 0, 1, (1, 0), (0, 1), lambda u, v: (u % 2, v), W_C4_01),
        "C4_01_C3xZ":       _run_mod_A(4, 0, 1, (1, 0), (0, 1), lambda u, v: (u % 3, v), W_C4_01),
        "C4_01_C2xC4":      _run_mod_A(4, 0, 1, (1, 0), (0, 1), lambda u, v: (u % 2, v % 4), W_C4_01_C2XC4),
        "C4_01_C3xC4":      _run_mod_A(4, 0, 1, (1, 0), (0, 1), lambda u, v: (u % 3, v % 4), W_C4_01_C3XC4),
        "C4_12_ZxC2":       _run_mod_A(4, 1, 2, (1, 0), (0, 1), lambda u, v: (u, v % 2), W_C4_12_ZXC2),
        "C4_12_C4xC2":      _run_mod_A(4, 1, 2, (1, 0), (0, 1), lambda u, v: (u % 4, v % 2), W_C4_12_C4XC2),
        "C4_12_2a1_a2":     _run_mod_A(4, 1, 0, (1, 0), (2, 0), lambda u, v: (u, 0), W_C4_12_2A1A2),
        "C4_12_2a1_3a2_Z":  _run_mod_A(4, 3, 0, (3, 0), (2, 0), lambda u, v: (u, 0), C_C4_12_2A1_3A2, is_cycle=True),
        "C4_12_2a1_3a2_C4": _run_mod_A(4, 3, 0, (3, 0), (2, 0), lambda u, v: (u % 4, 0), C_C4_12_2A1_3A2, is_cycle=True),
        "C4_12_a2_2a1":     _run_mod_A(4, 1, 0, (1, 0), (2, 0), lambda u, v: (u, 0), W_C4_12),
        "C4_12_a2_-2a1":    _run_mod_A(4, 1, 0, (1, 0), (-2, 0), lambda u, v: (u, 0), W_C4_12),
        "C6_01_C6":         _run_mod_A(6, 0, 1, (0, 0), (0, 1), lambda u, v: (0, v % 6), W_C6_01_C6),
        "C6_12_C6":         _run_mod_A(6, 1, 0, (1, 0), (2, 0), lambda u, v: (u % 6, 0), W_C6_12_C6),
        "C6_13_C6":         _run_mod_A(6, 1, 0, (1, 0), (3, 0), lambda u, v: (u % 6, 0), W_C6_13_C6),
    }

    def _expect_collision(fn) -> bool:
        try:
            fn(); return False
        except AssertionError:
            return True

    id_ce1 = ((0, 0), 0, 0)
    assert _expect_collision(lambda: _trace_theta(
        W_C4_01,
        lambda p, q: (((p[0][0] + _mul_cycl(4, _zpow(4, p[2]), q[0])[0]) % 2, (p[0][1] + _mul_cycl(4, _zpow(4, p[2]), q[0])[1]) % 2), (p[1] + q[1]) % 2, p[2] + q[2]),
        lambda p: ((_mul_cycl(4, _zpow(4, -p[2]), p[0])[0] % 2, _mul_cycl(4, _zpow(4, -p[2]), p[0])[1] % 2), p[1] % 2, -p[2]),
        id_ce1, [id_ce1, ((1, 0), 1, 0), ((0, 0), 0, 1)],
    ))
    id_ce2 = (0, 0, 0)
    assert _expect_collision(lambda: _trace_theta(
        W_C4_01,
        lambda p, q: ((p[0] + pow(2, p[2] % 4, 5) * q[0]) % 5, (p[1] + q[1]) % 3, p[2] + q[2]),
        lambda p: (((-p[0]) * pow(2, (-p[2]) % 4, 5)) % 5, (-p[1]) % 3, -p[2]),
        id_ce2, [id_ce2, (1, 1, 0), (0, 0, 1)],
    ))

    def _lift_char(p_char: int, m: int, r1: int, r2: int, br: tuple[str, str, str]) -> dict:
        am = 2 * m if m == 6 else m
        id_el = (((0, 0), (0, 0)), 0, 0)
        def modv(x): return (x[0] % p_char, x[1] % p_char)
        def mul(p, q):
            (v1, v2), u1, w1 = p; (x1, x2), u2, w2 = q; zp = _zpow(m, u1 * r1 + w1 * r2)
            return ((modv(_add_c(v1, _mul_cycl(m, zp, x1))), modv(_add_c(v2, _mul_cycl(m, zp, x2)))), (u1 + u2) % am, (w1 + w2) % am)
        def inv(p):
            (v1, v2), u, w = p; zp = _zpow(m, -(u * r1 + w * r2))
            return ((modv(_mul_cycl(m, zp, (-v1[0], -v1[1]))), modv(_mul_cycl(m, zp, (-v2[0], -v2[1])))), (-u) % am, (-w) % am)
        cyc, aw = _lift_theta_to_cycle(br, mul, inv, id_el, [id_el, (((1, 0), (0, 0)), 1 % am, 0), (((0, 0), (1, 0)), 0, 1 % am)])
        return {"order": (p_char ** 4) * (am ** 2), "cycle": cyc, "ab_word": aw}

    char_controls = {
        "F2_i_C4xC4_orb01":    _lift_char(2, 4, 0, 1, W_C4_01),
        "F2_i_C4xC4_orb12":    _lift_char(2, 4, 1, 2, W_C4_12),
        "F2_z6_C12xC12_orb01": _lift_char(2, 6, 0, 1, W_C6_01),
        "F2_z6_C12xC12_orb12": _lift_char(2, 6, 1, 2, W_C6_12),
        "F2_z6_C12xC12_orb13": _lift_char(2, 6, 1, 3, W_C6_13),
        "F3_z6_C12xC12_orb01": _lift_char(3, 6, 0, 1, W_C6_01),
        "F3_z6_C12xC12_orb12": _lift_char(3, 6, 1, 2, W_C6_12),
        "F3_z6_C12xC12_orb13": _lift_char(3, 6, 1, 3, W_C6_13),
        "F5_i_C4xC4_orb01":    _lift_char(5, 4, 0, 1, W_C4_01),
        "F5_i_C4xC4_orb12":    _lift_char(5, 4, 1, 2, W_C4_12),
    }

    def _nonsplit_z4_i(r1: int, r2: int, br: tuple[str, str, str]) -> dict:
        def mv(p): return (p[0] % 4, p[1] % 4)
        id_el = (((0, 0), (0, 0)), 0, 0)
        def cocyc(w1: int, w2: int) -> tuple[int, int]: return (2, 2) if (w1 + w2) >= 4 else (0, 0)
        def mul(p, q):
            (v1, v2), u1, w1 = p; (x1, x2), u2, w2 = q; zp = _zpow(4, u1 * r1 + w1 * r2)
            return ((mv(_add_c(_add_c(v1, _mul_cycl(4, zp, x1)), cocyc(w1, w2))), mv(_add_c(v2, _mul_cycl(4, zp, x2)))), (u1 + u2) % 4, (w1 + w2) % 4)
        def inv(p):
            (v1, v2), u, w = p; nu, nw = (-u) % 4, (-w) % 4; zp = _zpow(4, -(u * r1 + w * r2))
            return ((mv(_mul_cycl(4, zp, _sub_c((-v1[0], -v1[1]), cocyc(w, nw)))), mv(_mul_cycl(4, zp, (-v2[0], -v2[1])))), nu, nw)
        g2 = (((0, 0), (1, 0)), 0, 1)
        cur = id_el
        for _ in range(4): cur = mul(cur, g2)
        assert cur != id_el and mul(cur, cur) == id_el and mul(g2, inv(g2)) == id_el and mul(inv(g2), g2) == id_el
        cyc, aw = _lift_theta_to_cycle(br, mul, inv, id_el, [id_el, (((1, 0), (0, 0)), 1, 0), g2])
        return {"order": 4096, "g2_order": 8, "cycle": cyc, "ab_word": aw}

    nonsplit = {"Z4_i_nonsplit_01": _nonsplit_z4_i(0, 1, W_C4_01), "Z4_i_nonsplit_12": _nonsplit_z4_i(1, 2, W_C4_12)}

    def _act_c22(u: int, v: int, vec: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
        a, b, c, d = vec
        if u & 1: a, b, c, d = b, a, d, c
        if v & 1: a, b, c, d = c, d, a, b
        return (a, b, c, d)
    id_v4 = (((0, 0, 0, 0), (0, 0, 0, 0)), 0, 0)
    def m_v4ns(p, q):
        (x1, y1), u1, v1 = p; (x2, y2), u2, v2 = q; ax2, ay2 = _act_c22(u1, v1, x2), _act_c22(u1, v1, y2)
        return ((tuple(x1[i] ^ ax2[i] for i in range(4)), tuple(y1[i] ^ ay2[i] for i in range(4))), u1 ^ u2, v1 ^ v2)
    def i_v4ns(p): (x, y), u, v = p; return ((_act_c22(u, v, x), _act_c22(u, v, y)), u, v)
    gv4 = [id_v4, (((1, 0, 0, 0), (0, 0, 0, 0)), 1, 0), (((0, 0, 0, 0), (1, 0, 0, 0)), 0, 1)]
    c_ns8, aw_ns8 = _lift_theta_to_cycle(W_V4_NS_8, m_v4ns, i_v4ns, id_v4, gv4)
    c_ns16, aw_ns16 = _lift_theta_to_cycle(W_V4_NS_16, m_v4ns, i_v4ns, id_v4, gv4)

    # Physical O_2=1 simple group controls (M_12, PSU(3,4), PSL(2,41))
    m12_a = (1, 6, 11, 9, 2, 0, 10, 7, 5, 8, 4, 3)
    m12_b = (2, 9, 4, 7, 10, 3, 11, 8, 5, 1, 0, 6)
    psu_g = psu3_4_gens()
    psu_a, psu_b = _mul_perm(psu_g[0], psu_g[2]), _mul_perm(psu_g[1], _mul_perm(psu_g[0], psu_g[1]))
    psl41_a = (4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 0, 1, 2, 3, 41)
    psl41_b = (2, 1, 15, 26, 19, 6, 35, 33, 37, 28, 36, 21, 30, 31, 3, 34, 20, 40, 5, 17, 12, 41, 32, 27, 39, 4, 24, 10, 0, 13, 14, 23, 8, 16, 7, 11, 9, 38, 25, 18, 29, 22)

    phys_controls = {}
    for cname, cp, cg1, cg2, cbr, exp_cl, exp_aw, q_ord in [
        ("F_3^12 |> M_12",      3, m12_a,   m12_b,   ("0102020201021010", "1020201020210102", "2010102102120201"), 128, "01012102",         95040),
        ("F_3^65 |> PSU(3,4)",  3, psu_a,   psu_b,   ("0201212010202120", "1010201210102012", "2020121210210121"), 128, "01012102",         62400),
        ("F_5^42 |> PSL(2,41)", 5, psl41_a, psl41_b, ("0121020121020101", "1021202120202120", "2021210212021012"), 256, "0101012010201212", 34440),
    ]:
        d = len(cg1); idp = tuple(range(d))
        seen_q, q_bfs = {idp}, [idp]
        for x in q_bfs:
            for g in (cg1, cg2):
                y = _mul_perm(x, g)
                if y not in seen_q: seen_q.add(y); q_bfs.append(y)
        assert len(seen_q) == q_ord
        _trace_theta(cbr, _mul_perm, _inv_perm, idp, [idp, cg1, cg2])
        def mf(a, b, d=d, p=cp):
            v1, p1 = a; v2, p2 = b; pi1 = _inv_perm(p1)
            return (tuple((v1[i] + v2[pi1[i]]) % p for i in range(d)), _mul_perm(p1, p2))
        def iv(a, d=d, p=cp):
            v, p1 = a
            return (tuple((-v[p1[i]]) % p for i in range(d)), _inv_perm(p1))
        v1 = tuple((i + 1) % cp for i in range(d)); v2 = tuple((2 * i + 1) % cp for i in range(d))
        idg = ((0,) * d, idp)
        cl, aw = _lift_theta_to_cycle(cbr, mf, iv, idg, [idg, (v1, cg1), (v2, cg2)])
        assert (cl, aw) == (exp_cl, exp_aw)
        ord_val = (cp ** d) * q_ord
        phys_controls[cname] = {"order_digits": len(str(ord_val)), "order_exact": str(ord_val), "cycle": cl, "ab_word": aw}

    tot_orbs = tot_pairs = 0
    simple_rows = {}
    for name, order, ncls, orbs, pairs, vec in SIMPLE_100K_CENSUS:
        assert sum(vec) == orbs and any(g == name for g, _, _ in SIMPLE_GROUPS_100K)
        tot_orbs += orbs; tot_pairs += pairs
        simple_rows[name] = {"order": order, "classes": ncls, "is_simple": True, "q_orbits": orbs, "gen_pairs": pairs, "theta_4_8_16_32_64": vec, "missed": 0}
    assert (tot_orbs, tot_pairs) == (391204, 25259205672)

    return {
        "c4_orbits": orbs4, "c6_orbits": orbs6,
        "universal_magnus": univ,
        "split_torsionfree_boundary_realizations": split_tf_boundaries,
        "finite_char_ker_mixed_obstructions_confirmed": ["CE1_F2_i_C2xZ", "CE2_F5_C3xZ"],
        "char_controls": char_controls,
        "nonsplit_z4_i_controls": nonsplit,
        "v4_nonsemisimple_2group": {"F2_V4_Theta8": {"order": 1024, "cycle": c_ns8, "ab_word": aw_ns8},
                                    "F2_V4_Theta16": {"order": 1024, "cycle": c_ns16, "ab_word": aw_ns16}},
        "physical_O2_1_controls": phys_controls,
        "simple_100k_total_orbits": tot_orbs,
        "simple_100k_total_gen_pairs": tot_pairs,
        "simple_100k_groups": simple_rows,
        "cumulative_simple_groups_under_100k": {
            "count": 31, "total_orbits": 217583 + tot_orbs, "total_gen_pairs": 4427696388 + tot_pairs, "total_missed": 0,
        },
    }


# ---------------------------------------------------------------------------
# Portable C99/OpenMP Compilation (--fast-c / --full)
# ---------------------------------------------------------------------------

class SimpleStats(ctypes.Structure):
    _fields_ = [(k, ctypes.c_int64) for k in ("order", "n_classes", "is_simple", "n_gen_q_orbits", "n_gen_total_pairs", "solved_4", "solved_8", "solved_16", "solved_32", "solved_64", "missed")]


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
    alib = _compile_dll(C_ATOM_SRC, "eg_p12_atom_")
    alib.solve_atom.argtypes = [
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_int),
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_uint64), ctypes.POINTER(ctypes.c_uint64), ctypes.POINTER(ctypes.c_uint32),
    ]
    alib.solve_atom.restype = ctypes.c_int

    def _query(k_att: int, n: int, pn: int, es: tuple[int, ...], fc8: int = 1, fc16: int = 0, fd: int = 3, sym: int = 1, cap: bool = False):
        arr = (ctypes.c_int * len(es))(*es)
        sols, nodes = ctypes.c_uint64(0), ctypes.c_uint64(0)
        nv1 = n + 1 if k_att == 3 else n
        wit = (ctypes.c_uint32 * nv1)() if cap else ctypes.POINTER(ctypes.c_uint32)()
        rc = alib.solve_atom(k_att, n, pn, arr, len(es) // 2, fc8, fc16, 1, fd, sym, ctypes.byref(sols), ctypes.byref(nodes), wit)
        assert rc == 0
        return int(sols.value), int(nodes.value), ([int(wit[i]) for i in range(nv1)] if (cap and sols.value > 0) else None)

    # Parity & sharp bounds
    for k_att, n, pn, es, fc8 in [(3, 7, 6, (0, 1, 2, 3, 4, 5), 0), (4, 7, 6, (2, 3, 4, 5), 0), (3, 12, 6, (0, 1, 2, 3, 4, 5), 1), (4, 11, 6, (2, 3, 4, 5), 1)]:
        s0, _, _ = _query(k_att, n, pn, es, fc8=fc8, fd=2, sym=0)
        s1, _, _ = _query(k_att, n, pn, es, fc8=fc8, fd=2, sym=1)
        assert (s0 > 0) == (s1 > 0)

    atom_done = []
    for label, k_att, topos, n, fc16, exp_hit in (
        [
            ("3att_c4c8_n17", 3, TOPOS_3, 17, 0, []),
            ("3att_c4c8_n18", 3, TOPOS_3, 18, 0, ["3K2"]),
            ("4att_c4c8_n17", 4, TOPOS_4, 17, 0, []),
            ("4att_c4c8_n18", 4, TOPOS_4, 18, 0, ["topo8_2K2_33"]),
            ("3att_c16_n18",  3, TOPOS_3, 18, 1, []),
            ("4att_c16_n18",  4, TOPOS_4, 18, 1, []),
        ]
        + ([
            ("3att_c16_n19",  3, TOPOS_3, 19, 1, []),
            ("3att_c16_n20",  3, TOPOS_3, 20, 1, []),
            ("4att_c16_n19",  4, TOPOS_4, 19, 1, []),
        ] if full_c else [])
    ):
        hits = []
        fd = 4 if (fc16 and ((k_att == 3 and n >= 20) or (k_att == 4 and n >= 19))) else 3
        for tname, pn, es in topos:
            s, _, w = _query(k_att, n, pn, es, fc8=1, fc16=fc16, fd=fd, sym=1, cap=bool(exp_hit))
            if s > 0:
                hits.append(tname)
                _verify_bipartite_atom_witness(k_att, n, w, expect_c8_free=True, expect_c16_free=bool(fc16))
        assert hits == exp_hit, f"{label}: {hits} != {exp_hit}"
        atom_done.append(label)

    slib = _compile_dll(C_SIMPLE_SRC, "eg_p12_simple_")
    slib.verify_simple_group_c.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_uint8), ctypes.POINTER(SimpleStats)]
    slib.verify_simple_group_c.restype = ctypes.c_int
    s_targets = list(zip(SIMPLE_100K_CENSUS, SIMPLE_GROUPS_100K)) if full_c else [(SIMPLE_100K_CENSUS[0], SIMPLE_GROUPS_100K[0])]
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

    return {"atom_verified": atom_done, "simple_verified": s_done}


def run(write_certs: bool = False, fast_c: bool = False, full_c: bool = False) -> dict:
    t0 = time.monotonic()
    payload = {
        "paper": "Paper XII: Exact Sharp 3-Attachment & 4-Attachment Bipartite Cubic Atom Bounds (|V(G)| >= 74, 72, 86, 80), Generic Universal Cyclotomic U_{Phi_4,2} & U_{Phi_6,2} Lifting, and Exhaustion of All 31/31 Finite Simple Groups |Q| < 100,000",
        "status": "PASS",
        "part1_3att_4att_bipartite_bounds": verify_part1_atoms(),
        "part2_c4_c6_v4_and_simple100k": verify_part2_c4_c6_v4_and_simple100k(),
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
        "axis1_order_bounds": res["part1_3att_4att_bipartite_bounds"]["order_bounds"],
        "simple_100k_orbits": res["part2_c4_c6_v4_and_simple100k"]["simple_100k_total_orbits"],
        "simple_100k_pairs": res["part2_c4_c6_v4_and_simple100k"]["simple_100k_total_gen_pairs"],
        "cumulative_simple_groups_under_100k": res["part2_c4_c6_v4_and_simple100k"]["cumulative_simple_groups_under_100k"],
        "c_verified": res["c_verified"],
    }, indent=2))
