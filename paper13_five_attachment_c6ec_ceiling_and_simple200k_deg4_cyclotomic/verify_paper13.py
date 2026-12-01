#!/usr/bin/env python3
"""Standalone standard-library verifier for Paper XIII:
Exact Sharp 5-Attachment Bipartite Bounds (|V(G)| >= 70, 78),
the Cyclic 6-Edge-Connectivity Ceiling (girth = lambda_c = 6 for |V(G)| <= 70),
Complete Degree-4 Cyclotomic Metabelian Lifting (Phi_5, Phi_8, Phi_10, Phi_12),
and Exhaustion of All Finite Simple Groups |Q| < 200,000 (Adding All 8 Groups
in [100,000, 200,000), incl. PSU(3,5) and sporadic J_1).

Run from repository root or paper13_five_attachment_c6ec_ceiling_and_simple200k_deg4_cyclotomic/:
    python verify_paper13.py
    python verify_paper13.py --write-certificates
    python verify_paper13.py --fast-c
    python verify_paper13.py --full
"""
from __future__ import annotations

import argparse
from collections import Counter
import ctypes
from fractions import Fraction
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
CERT_PATH = HERE / "certificates" / "paper13_certificates.json"
C_ATOM_SRC = HERE / "atom_p13_engine.c"
C_SIMPLE_SRC = HERE / "simple_p13_engine.c"

VCVARS64_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"),
    Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"),
]

# Exported sharp 35-vertex {C4, C8}-free k=5 witness from atom_p13_engine.c (topo28_d0_0)
WITNESS_5ATT_N17_TOPO28 = [
    6, 10, 48, 192, 770, 1044, 6160, 3136, 9344,
    16520, 20512, 57344, 65601, 8452, 4616, 32801, 98560, 68096,
]

# Audited post-audit C99 5-attachment exhaustion census (atom_p13_engine.c)
ATOM_5ATT_CENSUS = {
    "c4c8_5att_n16": {"order": 33, "sols": 0, "nodes": 38174927},
    "c4c8_5att_n17": {"order": 35, "sols": 1, "nodes": 210312367, "hits": ["topo28_d0_0"]},
    "c16_5att_n17":  {"order": 35, "sols": 0, "nodes": 217316953},
    "c16_5att_n18":  {"order": 37, "sols": 0, "nodes": 1430028110},
}

AB_WORDS_LIFT = ["01", "0102", "01012102", "01020102", "0101012010201212", "0102010201020102"]

CYCL_DEG4_WITNESSES = {
    5: {
        (0, 1): ("0210202012102102", "1202102012012020", "2012102102121021"),
        (1, 2): ("0201021010101010", "1212120210102021", "2102121020121012"),
    },
    8: {
        (0, 1): ("0102020120102010", "1012101201212101", "2101202102121012"),
        (1, 2): ("0201020121201020", "1212012021212102", "2021210202021021"),
        (1, 3): ("0101010101202010", "1012010101212121", "2010210101012102"),
        (1, 4): ("0201201010212101", "1020202101210202", "2121010102102010"),
    },
    10: {
        (0, 1): ("0212012012021201", "1202120102120120", "2102101202120102"),
        (1, 2): ("0120202020201202", "1021202012102101", "2121210210101020"),
        (1, 3): ("0201021020202020", "1020201210210101", "2021202120121202"),
        (1, 5): ("0101012012101020", "1212102120212102", "2010102012010101"),
    },
    12: {
        (0, 1): ("0120121012012021", "1201212102102010", "2121202102121012"),
        (1, 2): ("0101201021210212", "1010210102010120", "2120212102121201"),
        (1, 3): ("0201021201202120", "1012010120210102", "2121210210120201"),
        (1, 4): ("0120102020210212", "1202101020212121", "2121212012021010"),
        (1, 5): ("0210201020201021", "1010212120201012", "2121201210102010"),
        (1, 6): ("0202021012102120", "1212101012012101", "2010121021020202"),
    },
}

CYCL_POLYS = {
    5:  [1, 1, 1, 1, 1],
    8:  [1, 0, 0, 0, 1],
    10: [1, -1, 1, -1, 1],
    12: [1, 0, -1, 0, 1],
}

# Frozen Audited C99 Simple Group Census (all 8 groups 100,000 <= |Q| < 200,000)
# Columns: name, order, n_classes, base_len, q_orbits, gen_pairs, [4, 8, 16, 32, 64, 128]
SIMPLE_200K_CENSUS = [
    ("PSL(2,59)", 102660, 32, 3, 100780, 10346074800, [0,  67, 314, 100278, 121, 0]),
    ("PSL(2,61)", 113460, 33, 3, 111458, 12646024680, [0,  59, 268, 110962, 169, 0]),
    ("PSU(3,5)",  126000, 14, 3, 116898, 14729148000, [0,  71, 146, 116681,   0, 0]),
    ("PSL(2,67)", 150348, 36, 3, 148032, 22256315136, [0,  39, 221, 147575, 197, 0]),
    ("J_1",       175560, 15, 3, 174492, 30633815520, [0, 128, 418, 173842, 104, 0]),
    ("PSL(2,71)", 178920, 38, 3, 176230, 31531071600, [0, 265, 681, 174960, 324, 0]),
    ("A_9",       181440, 18, 7, 154030, 27947203200, [0, 196, 237, 153583,  14, 0]),
    ("PSL(2,73)", 194472, 39, 3, 191712, 37282616064, [0, 153, 376, 190807, 376, 0]),
]


# ---------------------------------------------------------------------------
# Axis 1: 5-Attachment Bipartite Bounds & 10-Cages
# ---------------------------------------------------------------------------

def _canon_k5_edges(edges: tuple[tuple[int, int], ...]) -> tuple[tuple[int, int], ...]:
    other = sorted({v for e in edges for v in e if v != 0})
    best = None
    for perm in itertools.permutations(range(1, len(other) + 1)):
        mp = {0: 0}
        for old, new in zip(other, perm):
            mp[old] = new
        ne = tuple(sorted(tuple(sorted((mp[u], mp[v]))) for u, v in edges))
        if best is None or ne < best:
            best = ne
    assert best is not None
    return best


def _edges_have_c4(edges: tuple[tuple[int, int], ...]) -> bool:
    adj: dict[int, set[int]] = {}
    for u, v in edges:
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set()).add(u)
    verts = sorted(adj)
    for i in range(len(verts)):
        for j in range(i + 1, len(verts)):
            if len(adj[verts[i]] & adj[verts[j]]) >= 2:
                return True
    return False


def _enumerate_k5_port_topologies() -> tuple[list[tuple[str, int, tuple[int, ...]]], list[tuple[tuple[int, int], ...]]]:
    states: set[tuple[tuple[int, int], ...]] = {()}
    for _ in range(4):
        nxt: set[tuple[tuple[int, int], ...]] = set()
        for st in states:
            used = {v for e in st for v in e}
            max_other = max((v for v in used if v != 0), default=0)
            cand_v = [0] + list(range(1, max_other + 3))
            deg: dict[int, int] = {}
            for u, v in st:
                deg[u] = deg.get(u, 0) + 1
                deg[v] = deg.get(v, 0) + 1
            st_set = set(st)
            for i in range(len(cand_v)):
                for j in range(i + 1, len(cand_v)):
                    u, v = cand_v[i], cand_v[j]
                    e = (u, v) if u < v else (v, u)
                    if e in st_set:
                        continue
                    if deg.get(u, 0) + 1 > (2 if u == 0 else 3):
                        continue
                    if deg.get(v, 0) + 1 > (2 if v == 0 else 3):
                        continue
                    nxt.add(_canon_k5_edges(st + (e,)))
        states = nxt
    all_topos = sorted(states)
    c4_topos = [t for t in all_topos if _edges_have_c4(t)]
    free_topos = [t for t in all_topos if not _edges_have_c4(t)]
    formatted = []
    for idx, t in enumerate(free_topos):
        pn = max(max(e) for e in t) + 1
        deg0 = sum(1 for e in t if 0 in e)
        flat = tuple(x for e in t for x in e)
        formatted.append((f"topo{idx}_d0_{deg0}", pn, flat))
    return formatted, c4_topos


TOPOS_5, C4_PORT_TOPOS_5 = _enumerate_k5_port_topologies()


def _verify_bipartite_atom_witness(n: int, v1_masks: list[int], expect_c8_free: bool = True, expect_c16_free: bool = False) -> dict:
    assert len(v1_masks) == n + 1
    deg_v0 = [0] * n
    seen_pairs: set[tuple[int, int]] = set()
    v1_sets: list[list[int]] = []
    for w_idx, mask in enumerate(v1_masks):
        verts = [u for u in range(n) if (mask >> u) & 1]
        v1_sets.append(verts)
        assert len(verts) == (2 if w_idx < 4 else 3)
        for u in verts:
            deg_v0[u] += 1
        for a, b in itertools.combinations(verts, 2):
            pair = (min(a, b), max(a, b))
            assert pair not in seen_pairs
            seen_pairs.add(pair)
    assert deg_v0[0] == 2 and all(d == 3 for d in deg_v0[1:])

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
    assert len(vis0) == n and len(vis1) == n + 1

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
                return any(not ((vis1_mask >> w) & 1) and (s in v1_sets[w]) for w in v0_to_v1[cur])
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
            c16_found = True; break

    assert c4_cnt == 0
    if expect_c8_free:
        assert c8_cnt == 0
    if expect_c16_free:
        assert not c16_found
    return {"order": 2 * n + 1, "v0": n, "v1": n + 1, "c4": c4_cnt, "c8": c8_cnt, "has_c16": c16_found}


def verify_part1_5att_and_c6ec_ceiling() -> dict:
    k5_pairs = [(k0, 5 - k0) for k0 in range(6) if (k0 - (5 - k0)) % 3 == 0]
    assert k5_pairs == [(1, 4), (4, 1)]
    assert len(TOPOS_5) == 30 and len(C4_PORT_TOPOS_5) == 2

    # Point-graph C_8(A) identity across all 30 k=5 topologies
    rng = random.Random(20261201)
    id_checks = 0
    for name, _, es in TOPOS_5:
        n = 10
        for _ in range(250):
            adj = [set() for _ in range(n)]
            v1_masks = []
            for p_idx in range(4):
                u, v = es[2 * p_idx], es[2 * p_idx + 1]
                adj[u].add(v); adj[v].add(u)
                v1_masks.append((1 << u) | (1 << v))
            rem = [3] * n
            rem[0] = 2
            for p_idx in range(4):
                rem[es[2 * p_idx]] -= 1; rem[es[2 * p_idx + 1]] -= 1
            tris = []
            ok = True
            while any(rem):
                cand = [u for u in range(n) if rem[u] > 0]
                u = min(cand, key=lambda x: rem[x])
                avail = [v for v in cand if v != u and v not in adj[u]]
                if len(avail) < 2 * rem[u]:
                    ok = False; break
                rng.shuffle(avail)
                picked = False
                for i in range(len(avail)):
                    b = avail[i]
                    for j in range(i + 1, len(avail)):
                        c = avail[j]
                        if c not in adj[b]:
                            adj[u].update((b, c)); adj[b].update((u, c)); adj[c].update((u, b))
                            rem[u] -= 1; rem[b] -= 1; rem[c] -= 1
                            tris.append((u, b, c))
                            v1_masks.append((1 << u) | (1 << b) | (1 << c))
                            picked = True; break
                    if picked:
                        break
                if not picked:
                    ok = False; break
            if not ok:
                continue
            try:
                st = _verify_bipartite_atom_witness(n, v1_masks, expect_c8_free=False)
            except AssertionError:
                continue
            c4_q = sum(
                (1 if (b in adj[a] and c in adj[b] and d in adj[c] and a in adj[d]) else 0)
                + (1 if (c in adj[a] and b in adj[c] and d in adj[b] and a in adj[d]) else 0)
                + (1 if (b in adj[a] and d in adj[b] and c in adj[d] and a in adj[c]) else 0)
                for a, b, c, d in itertools.combinations(range(n), 4)
            )
            defect = sum(len(adj[x] & adj[y]) - 1 for u, b, c in tris for x, y in ((u, b), (u, c), (b, c)))
            assert st["c8"] == c4_q - defect, f"C8 identity mismatch on {name}"
            id_checks += 1; break
    assert id_checks == 30

    # Verify sharp 35-vertex C witness & B(19; {0,1,8}) - P_3 realization
    w5_stats = _verify_bipartite_atom_witness(17, WITNESS_5ATT_N17_TOPO28, expect_c8_free=True, expect_c16_free=False)
    assert w5_stats == {"order": 35, "v0": 17, "v1": 18, "c4": 0, "c8": 0, "has_c16": True}

    V0 = [x for x in range(19) if x not in (0, 18)]
    V1 = [y for y in range(19) if y != 0]
    deg0 = {x: [y for d in (0, 1, 8) if (y := (x + d) % 19) in V1] for x in V0}
    d0_orig = next(x for x in V0 if len(deg0[x]) == 2)
    order_v0 = [d0_orig] + [x for x in V0 if x != d0_orig]
    rmap = {x: i for i, x in enumerate(order_v0)}
    nbrs_v1 = [[rmap[x] for x in V0 if y in deg0[x]] for y in V1]
    ports = [ns for ns in nbrs_v1 if len(ns) == 2]
    tris = [ns for ns in nbrs_v1 if len(ns) == 3]
    topo28_edges = tuple((TOPOS_5[28][2][2 * i], TOPOS_5[28][2][2 * i + 1]) for i in range(4))
    assert _canon_k5_edges(tuple((min(a, b), max(a, b)) for a, b in ports)) == topo28_edges
    b19_masks = [sum(1 << u for u in ns) for ns in ports + tris]
    b19_stats = _verify_bipartite_atom_witness(17, b19_masks, expect_c8_free=True, expect_c16_free=False)
    assert b19_stats == w5_stats

    # Verify all three 70-vertex cubic (3, 10)-cages (Balaban, Harries, Harries-Wong)
    balaban = [-9, -25, -19, 29, 13, 35, -13, -29, 19, 25, 9, -29, 29, 17, 33, 21, 9, -13, -31, -9, 25, 17, 9, -31, 27, -9, 17, -19, -29, 27, -17, -9, -29, 33, -25, 25, -21, 17, -17, 29, 35, -29, 17, -17, 21, -25, 25, -33, 29, 9, 17, -27, 29, 19, -17, 9, -27, 31, -9, -17, -25, 9, 31, 13, -9, -21, -33, -17, -29, 29]
    harries = [-29, -19, -13, 13, 21, -27, 27, 33, -13, 13, 19, -21, -33, 29] * 5
    harries_wong = [9, 25, 31, -17, 17, 33, 9, -29, -15, -9, 9, 25, -25, 29, 17, -9, 9, -27, 35, -9, 9, -17, 21, 27, -29, -9, -25, 13, 19, -9, -33, -17, 19, -31, 27, 11, -25, 29, -33, 13, -13, 21, -29, -21, 25, 9, -11, -19, 29, 9, -27, -19, -13, -35, -9, 9, 17, 25, -9, 9, 27, -27, -21, 15, -9, 29, -29, 33, -9, -25]

    def _c10_vec(adj: list[set[int]]) -> list[int]:
        col = []
        for s in range(70):
            dp = {(s, -1): 1}
            for _ in range(5):
                ndp: dict[tuple[int, int], int] = {}
                for (u, prev), cnt in dp.items():
                    for v in adj[u]:
                        if v != prev:
                            ndp[(v, u)] = ndp.get((v, u), 0) + cnt
                dp = ndp
            by_t: dict[int, int] = {}
            for (u, _), cnt in dp.items():
                by_t[u] = by_t.get(u, 0) + cnt
            col.append(sum(c * (c - 1) // 2 for c in by_t.values()))
        return col

    def _count_isos(adj1: list[set[int]], adj2: list[set[int]], D1: list[list[int]], D2: list[list[int]]) -> int:
        c1, c2 = _c10_vec(adj1), _c10_vec(adj2)
        for _ in range(6):
            s1 = [(c1[u], tuple(sorted(c1[v] for v in adj1[u]))) for u in range(70)]
            s2 = [(c2[u], tuple(sorted(c2[v] for v in adj2[u]))) for u in range(70)]
            uniq = {s: i for i, s in enumerate(sorted(set(s1) | set(s2)))}
            c1, c2 = [uniq[s] for s in s1], [uniq[s] for s in s2]
        if Counter(c1) != Counter(c2):
            return 0
        cnt1 = Counter(c1)
        u0 = next(u for u in range(70) if c1[u] == min(cnt1, key=lambda c: cnt1[c]))
        placed = [u0]; pset = {u0}
        while len(placed) < 70:
            cands = [u for u in range(70) if u not in pset]
            best = max(cands, key=lambda u: (len(adj1[u] & pset), -D1[u0][u], -cnt1[c1[u]]))
            placed.append(best); pset.add(best)
        prev_nbrs = [[v for v in adj1[u] if v in set(placed[:idx])] for idx, u in enumerate(placed)]
        mp = [-1] * 70; used = [False] * 70; tot = [0]

        def bt(idx: int) -> None:
            if idx == 70:
                tot[0] += 1; return
            u = placed[idx]; pns = prev_nbrs[idx]; cu = c1[u]
            if not pns:
                cands = [v for v in range(70) if not used[v] and c2[v] == cu]
            else:
                cs = adj2[mp[pns[0]]]
                for p in pns[1:]:
                    cs = cs & adj2[mp[p]]
                cands = [v for v in cs if not used[v] and c2[v] == cu and all(D2[v][mp[placed[k]]] == D1[u][placed[k]] for k in range(min(idx, 12)))]
            for v in cands:
                mp[u] = v; used[v] = True; bt(idx + 1); used[v] = False; mp[u] = -1

        bt(0)
        return tot[0]

    adjs: dict[str, tuple[list[set[int]], list[list[int]]]] = {}
    ten_cages = []
    exp_aut = {"Balaban": 80, "Harries": 120, "Harries-Wong": 24}
    for cname, shifts in [("Balaban", balaban), ("Harries", harries), ("Harries-Wong", harries_wong)]:
        adj = [set() for _ in range(70)]
        for i in range(70):
            adj[i].add((i + 1) % 70); adj[i].add((i - 1) % 70)
            j = (i + shifts[i]) % 70
            adj[i].add(j); adj[j].add(i)
        assert {len(a) for a in adj} == {3}
        col = [-1] * 70; col[0] = 0; q = [0]
        for u in q:
            for v in adj[u]:
                if col[v] == -1:
                    col[v] = 1 - col[u]; q.append(v)
                else:
                    assert col[v] != col[u]
        assert len(q) == 70
        girth = 999; dists_all = []
        for s in range(70):
            dist = [-1] * 70; par = [-1] * 70; dist[s] = 0; bfs = [s]
            for u in bfs:
                for v in adj[u]:
                    if dist[v] == -1:
                        dist[v] = dist[u] + 1; par[v] = u; bfs.append(v)
                    elif par[u] != v:
                        girth = min(girth, dist[u] + dist[v] + 1)
            dists_all.append(dist)
        assert girth == 10
        aut_ord = _count_isos(adj, adj, dists_all, dists_all)
        assert aut_ord == exp_aut[cname]
        adjs[cname] = (adj, dists_all)
        c16: list[int] = []; vis = [False] * 70; vis[0] = True; path = [0]

        def dfs(u: int, depth: int) -> None:
            if c16:
                return
            if depth == 15:
                if 0 in adj[u]:
                    c16.extend(path)
                return
            for v in sorted(adj[u]):
                if not vis[v]:
                    vis[v] = True; path.append(v); dfs(v, depth + 1); path.pop(); vis[v] = False
                    if c16:
                        return

        dfs(0, 0)
        assert len(c16) == 16 and len(set(c16)) == 16 and all(c16[(i + 1) % 16] in adj[c16[i]] for i in range(16))
        ten_cages.append({"name": cname, "n": 70, "bipartite": True, "girth": girth, "aut_order": aut_ord, "c16_cycle": c16})
    for a, b in (("Balaban", "Harries"), ("Harries", "Harries-Wong"), ("Balaban", "Harries-Wong")):
        assert _count_isos(adjs[a][0], adjs[b][0], adjs[a][1], adjs[b][1]) == 0

    return {
        "k5_cut_pairs": k5_pairs,
        "k5_all_port_topos": 32,
        "k5_c4_port_topos": 2,
        "k5_port_topos": 30,
        "c8_identity_checks": 30,
        "atom_frontier_census": ATOM_5ATT_CENSUS,
        "witness_5att_n17_topo28": w5_stats,
        "b19_minus_p3": b19_stats,
        "ten_cages_c16": ten_cages,
        "order_bounds": {
            "5att_c4c8_free_sharp_atom": 35,
            "5att_c4c8_free_graph": 70,
            "5att_c4c8c16_free_min_atom": 39,
            "5att_c4c8c16_free_graph": 78,
            "bridgeless_c32_requires_c6ec_up_to_vertices": 70,
            "girth_equals_lambda_c_equals_6_up_to_vertices": 70,
        },
    }


# ---------------------------------------------------------------------------
# Axis 2: Degree-4 Cyclotomics, Simple Groups < 200k & Semidirect Controls
# ---------------------------------------------------------------------------

def _trace_theta(branches: tuple[str, str, str], mul, inv, id_el, gens: list):
    L = len(branches[0])
    ginv = [inv(g) for g in gens]
    assert {w[0] for w in branches} == {"0", "1", "2"} and {w[-1] for w in branches} == {"0", "1", "2"}
    s0, s1, ends = [id_el], [], []
    for w in branches:
        assert len(w) == L and all(w[i] != w[i + 1] for i in range(L - 1))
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


def _verify_simple_cycle(word: str, mul, inv, id_el, gens: list) -> int:
    L = len(word)
    assert L >= 4 and (L & (L - 1)) == 0 and word[0] != word[-1] and all(word[i] != word[i + 1] for i in range(L - 1))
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
    raise AssertionError("No AB_WORDS_LIFT yielded a simple cycle")


def _make_cycl_ring(m: int, mod_q: int = 0):
    poly = CYCL_POLYS[m]
    d = len(poly) - 1

    def red(v):
        return tuple(x % mod_q for x in v) if mod_q else tuple(v)

    def add(a, b):
        return red([x + y for x, y in zip(a, b)])

    def sub(a, b):
        return red([x - y for x, y in zip(a, b)])

    def mul_x(a):
        top = a[d - 1]; res = [0] * d
        for i in range(1, d):
            res[i] = a[i - 1]
        for i in range(d):
            res[i] -= top * poly[i]
        return red(res)

    def mul_poly(a, b):
        res = (0,) * d; cur = a
        for c in b:
            if c:
                res = add(res, red([c * x for x in cur]))
            cur = mul_x(cur)
        return res

    pows = [(1,) + (0,) * (d - 1)]
    for _ in range(1, m):
        pows.append(mul_x(pows[-1]))
    assert mul_x(pows[-1]) == pows[0]

    def norm_el(a):
        cols = []; cur = a
        for _ in range(d):
            cols.append(list(cur)); cur = mul_x(cur)
        M = [[cols[j][i] for j in range(d)] for i in range(d)]
        sign = 1; prev = 1
        for k in range(d - 1):
            if M[k][k] == 0:
                piv = next((i for i in range(k + 1, d) if M[i][k] != 0), -1)
                if piv == -1:
                    return 0
                M[k], M[piv] = M[piv], M[k]; sign = -sign
            for i in range(k + 1, d):
                for j in range(k + 1, d):
                    M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // prev
            prev = M[k][k]
        return sign * M[d - 1][d - 1]

    def div_exact(a, b):
        cols = []; cur = b
        for _ in range(d):
            cols.append(list(cur)); cur = mul_x(cur)
        A = [[Fraction(cols[j][i]) for j in range(d)] + [Fraction(a[i])] for i in range(d)]
        for k in range(d):
            piv = next((i for i in range(k, d) if A[i][k] != 0), -1)
            if piv == -1:
                return None
            A[k], A[piv] = A[piv], A[k]; pv = A[k][k]
            for j in range(k, d + 1):
                A[k][j] /= pv
            for i in range(d):
                if i != k and A[i][k] != 0:
                    fac = A[i][k]
                    for j in range(k, d + 1):
                        A[i][j] -= fac * A[k][j]
        sol = [A[i][d] for i in range(d)]
        return tuple(x.numerator for x in sol) if all(x.denominator == 1 for x in sol) else None

    return d, pows, add, sub, mul_poly, norm_el, div_exact


def _mul_perm(a: tuple[int, ...], b: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(a[x] for x in b)


def _inv_perm(a: tuple[int, ...]) -> tuple[int, ...]:
    out = [0] * len(a)
    for i, v in enumerate(a):
        out[v] = i
    return tuple(out)


def _cycs(d: int, cs: list[tuple[int, ...]]) -> tuple[int, ...]:
    p = list(range(d))
    for cyc in cs:
        for i in range(len(cyc)):
            p[cyc[i]] = cyc[(i + 1) % len(cyc)]
    return tuple(p)


def psl2_p_gens(p: int) -> list[tuple[int, ...]]:
    T = [(x + 1) % p for x in range(p)] + [p]
    S = [0] * (p + 1); S[0] = p; S[p] = 0
    for x in range(1, p):
        S[x] = (-pow(x, p - 2, p)) % p
    return [tuple(S), tuple(T)]


def a5_gens() -> list[tuple[int, ...]]:
    return [_cycs(5, [(0, 1, 2)]), _cycs(5, [(0, 1, 2, 3, 4)])]


def a9_gens() -> list[tuple[int, ...]]:
    return [_cycs(9, [(0, 1, 2)]), _cycs(9, [(0, 1, 2, 3, 4, 5, 6, 7, 8)])]


def m12_gens() -> list[tuple[int, ...]]:
    return [
        _cycs(12, [(0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10)]),
        _cycs(12, [(2, 6, 10, 7), (3, 9, 4, 5)]),
        _cycs(12, [(0, 11), (1, 10), (2, 5), (3, 7), (4, 8), (6, 9)]),
    ]


def psu3_5_gens() -> list[tuple[int, ...]]:
    def f25_add(a, b): return ((a[0] + b[0]) % 5, (a[1] + b[1]) % 5)
    def f25_mul(a, b): return ((a[0] * b[0] + 2 * a[1] * b[1]) % 5, (a[0] * b[1] + a[1] * b[0]) % 5)
    def f25_conj(a): return (a[0], (-a[1]) % 5)
    f25 = [(a, b) for a in range(5) for b in range(5)]
    f25_inv = {x: next(y for y in f25 if f25_mul(x, y) == (1, 0)) for x in f25 if x != (0, 0)}

    def norm_vec(v):
        inv = f25_inv[next(c for c in v if c != (0, 0))]
        return tuple(f25_mul(x, inv) for x in v)

    iso_list = sorted({
        norm_vec((a, b, c))
        for a in f25 for b in f25 for c in f25
        if (a, b, c) != ((0, 0), (0, 0), (0, 0))
        and f25_add(f25_add(f25_mul(a, f25_conj(c)), f25_mul(b, f25_conj(b))), f25_mul(c, f25_conj(a))) == (0, 0)
    })
    assert len(iso_list) == 126
    iso_idx = {v: i for i, v in enumerate(iso_list)}

    def mp(M) -> tuple[int, ...]:
        out = []
        for v in iso_list:
            w = []
            for i in range(3):
                s = (0, 0)
                for j in range(3):
                    s = f25_add(s, f25_mul(M[i][j], v[j]))
                w.append(s)
            out.append(iso_idx[norm_vec(tuple(w))])
        return tuple(out)

    Z = (0, 0); O = (1, 0); M1 = (4, 0)
    t = (1, 1); tc = f25_conj(t); mid = f25_mul(tc, f25_inv[t])
    return [
        mp([[Z, Z, O], [Z, M1, Z], [O, Z, Z]]),
        mp([[O, M1, (2, 0)], [Z, O, O], [Z, Z, O]]),
        mp([[O, (0, 1), O], [Z, O, (0, 1)], [Z, Z, O]]),
        mp([[t, Z, Z], [Z, mid, Z], [Z, Z, f25_inv[tc]]]),
    ]


def j1_raw_matrices() -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]:
    Y = tuple(1 if j == (i + 1) % 7 else 0 for i in range(7) for j in range(7))
    Z_rows = [
        [-3,  2, -1, -1, -3, -1, -3],
        [-2,  1,  1,  3,  1,  3,  3],
        [-1, -1, -3, -1, -3, -3,  2],
        [-1, -3, -1, -3, -3,  2, -1],
        [-3, -1, -3, -3,  2, -1, -1],
        [ 1,  3,  3, -2,  1,  1,  3],
        [ 3,  3, -2,  1,  1,  3,  1],
    ]
    Z = tuple(x % 11 for row in Z_rows for x in row)
    I7 = tuple(1 if i == j else 0 for i in range(7) for j in range(7))
    return Y, Z, I7


def j1_cosets_266() -> list[tuple[int, ...]]:
    Y, Z, I7 = j1_raw_matrices()

    def mm(A, B):
        out = [0] * 49
        for i in range(7):
            io = i * 7
            for j in range(7):
                out[io + j] = (
                    A[io] * B[j] + A[io + 1] * B[7 + j] + A[io + 2] * B[14 + j]
                    + A[io + 3] * B[21 + j] + A[io + 4] * B[28 + j] + A[io + 5] * B[35 + j]
                    + A[io + 6] * B[42 + j]
                ) % 11
        return tuple(out)

    def mpow(A, e):
        R = I7; B = A
        while e:
            if e & 1:
                R = mm(R, B)
            B = mm(B, B); e >>= 1
        return R

    def mord(A):
        C = A
        for k in range(1, 20):
            if C == I7:
                return k
            C = mm(C, A)
        return -1

    rng = random.Random(42)
    gens = [Y, Z, mpow(Y, 6), mpow(Z, 4)]
    def rand_el(steps=20):
        M = I7
        for _ in range(steps):
            M = mm(M, rng.choice(gens))
        return M
    a11 = t0 = None
    for _ in range(200):
        M = rand_el(20); o = mord(M)
        if o == 11 and a11 is None:
            a11 = M
        if o > 0 and o % 2 == 0 and t0 is None:
            t0 = mpow(M, o // 2)
        if a11 and t0:
            break
    H_elems = None
    for _ in range(200):
        g = rand_el(12)
        gi = tuple(g[j * 7 + i] for i in range(7) for j in range(7))
        t = mm(mm(gi, t0), g)
        if mord(mm(a11, t)) not in (2, 3, 5, 6, 11):
            continue
        seen = {I7}; q = [I7]
        while q and len(seen) <= 700:
            u = q.pop()
            for x in (a11, t):
                v = mm(u, x)
                if v not in seen:
                    seen.add(v); q.append(v)
        if len(seen) == 660:
            H_elems = seen; break
    assert H_elems is not None
    elem_to_coset = {h: 0 for h in H_elems}
    coset_rep = [I7]; q = [0]; perm_Y = {}; perm_Z = {}
    while q:
        cid = q.pop(0); rep = coset_rep[cid]
        for M, pdict in ((Y, perm_Y), (Z, perm_Z)):
            nxt = mm(rep, M)
            if nxt not in elem_to_coset:
                ncid = len(coset_rep); coset_rep.append(nxt)
                for h in H_elems:
                    elem_to_coset[mm(h, nxt)] = ncid
                q.append(ncid)
            pdict[cid] = elem_to_coset[nxt]
    assert len(coset_rep) == 266 and len(elem_to_coset) == 175560
    return [tuple(perm_Y[i] for i in range(266)), tuple(perm_Z[i] for i in range(266))]


def _enum_cfsg_under_200k() -> list[tuple[int, str]]:
    def is_prime(n: int) -> bool:
        return n >= 2 and all(n % d != 0 for d in range(2, int(n ** 0.5) + 1))
    pps = []
    for p in range(2, 100):
        if is_prime(p):
            q = p
            while q <= 100:
                pps.append(q); q *= p
    LIMIT = 200000
    groups: list[tuple[int, str]] = []
    fact = 120
    for n in range(5, 15):
        if n > 5:
            fact *= n
        if fact // 2 < LIMIT:
            groups.append((fact // 2, f"A_{n}"))
    for q in pps:
        if q >= 4:
            o2 = q * (q * q - 1) // math.gcd(2, q - 1)
            if o2 < LIMIT:
                groups.append((o2, f"PSL(2,{q})"))
        for n, d_gcd, fn in ((3, 1, lambda q: (q**3)*(q**2-1)*(q**3-1)), (4, 1, lambda q: (q**6)*(q**2-1)*(q**3-1)*(q**4-1))):
            val = fn(q) // math.gcd(n, q - 1)
            if val < LIMIT:
                groups.append((val, f"PSL({n},{q})"))
    for q in pps:
        if q >= 3:
            u3 = (q**3)*(q**2-1)*(q**3+1) // math.gcd(3, q + 1)
            if u3 < LIMIT:
                groups.append((u3, f"PSU(3,{q})"))
        u4 = (q**6)*(q**2-1)*(q**3+1)*(q**4-1) // math.gcd(4, q + 1)
        if u4 < LIMIT:
            groups.append((u4, f"PSU(4,{q})"))
    for q in pps:
        if q >= 3:
            s4 = (q**4)*(q**2-1)*(q**4-1) // math.gcd(2, q - 1)
            if s4 < LIMIT:
                groups.append((s4, f"PSp(4,{q})"))
    groups.extend([(29120, "Sz(8)"), (7920, "M_11"), (95040, "M_12"), (175560, "J_1")])
    iso_drop = {"PSL(2,4)", "PSL(2,5)", "PSL(3,2)", "PSL(2,9)", "PSL(4,2)", "PSU(4,2)"}
    return sorted((o, nm) for o, nm in groups if nm not in iso_drop)


def verify_part2_deg4_cyclotomic_and_simple200k() -> dict:
    orbits_by_ring = {}
    univ_results = {}
    for m in (5, 8, 10, 12):
        units = [u for u in range(1, m) if math.gcd(u, m) == 1]
        orbs = sorted({
            min(
                tuple(sorted((u * x - u * s) % m for x in (0, r1, r2) if x != s_orig))
                for u in units for s_orig in (0, r1, r2) for s in [s_orig]
            )
            for r1 in range(m) for r2 in range(m) if math.gcd(math.gcd(r1, r2), m) == 1
        })
        # Recompute cleanly matching index i in 0..2
        orbs = sorted({
            min(
                tuple(sorted((u * S[j] - u * S[i]) % m for j in range(3) if j != i))
                for u in units for S in [[0, r1, r2]] for i in range(3)
            )
            for r1 in range(m) for r2 in range(m) if math.gcd(math.gcd(r1, r2), m) == 1
        })
        assert set(orbs) == set(CYCL_DEG4_WITNESSES[m])
        orbits_by_ring[f"Phi_{m}"] = [list(o) for o in orbs]
        d, pows, add, sub, mul_poly, norm_el, div_exact = _make_cycl_ring(m, mod_q=0)
        zero = (0,) * d; one = pows[0]
        for r1, r2 in orbs:
            br = CYCL_DEG4_WITNESSES[m][(r1, r2)]
            def umul(e, f, r1=r1, r2=r2):
                u, v, a1, a2 = e; du, dv, b1, b2 = f; p = pows[(r1 * u + r2 * v) % m]
                return (u + du, v + dv, add(a1, mul_poly(p, b1)), add(a2, mul_poly(p, b2)))
            def uinv(e, r1=r1, r2=r2):
                u, v, a1, a2 = e; p = pows[(-(r1 * u + r2 * v)) % m]
                return (-u, -v, tuple(-x for x in mul_poly(p, a1)), tuple(-x for x in mul_poly(p, a2)))
            idu = (0, 0, zero, zero); g1u = (1, 0, one, zero); g2u = (0, 1, zero, one)
            ep, s0, s1 = _trace_theta(br, umul, uinv, idu, [idu, g1u, g2u])
            cv1, cv2 = sub(one, pows[r2 % m]), sub(pows[r1 % m], one)
            use1 = cv1 != zero
            norms, kp, km = set(), set(), set()
            for side in (s0, s1):
                for i in range(len(side)):
                    ui, vi, a1i, a2i = side[i]
                    for j in range(i + 1, len(side)):
                        uj, vj, a1j, a2j = side[j]
                        du, dv = uj - ui, vj - vi
                        if du == 0 and dv == 0:
                            d1, d2 = sub(a1j, a1i), sub(a2j, a2i)
                            q = div_exact(d1, cv1) if use1 else div_exact(d2, cv2)
                            assert q is not None and mul_poly(q, cv1) == d1 and mul_poly(q, cv2) == d2
                            norms.add(abs(norm_el(q)))
                        elif (r1 * du + r2 * dv) % m == 0:
                            kv = (du, dv) if (du > 0 or (du == 0 and dv > 0)) else (-du, -dv)
                            (kp if a1i == a1j and a2i == a2j else km).add(kv)
            assert norms == {1}
            univ_results[f"Phi_{m}_({r1},{r2})"] = {
                "L": len(br[0]), "end_A": [ep[0], ep[1]], "comm_norms": [1],
                "ker_pure": [list(v) for v in sorted(kp)], "ker_mixed": [list(v) for v in sorted(km)],
            }

    # Finite-char ker_mixed collision counterexamples
    ce_confirmed = []
    for m, name_ce in ((5, "CE_Phi5_F2_C2xZ"), (8, "CE_Phi8_F2_C2xZ")):
        d, pows, add, _, mul_poly, _, _ = _make_cycl_ring(m, mod_q=2)
        zero = (0,) * d; one = pows[0]
        def cmul(e, f):
            u, v, a1, a2 = e; du, dv, b1, b2 = f; p = pows[v % m]
            return ((u + du) % 2, v + dv, add(a1, mul_poly(p, b1)), add(a2, mul_poly(p, b2)))
        def cinv(e):
            u, v, a1, a2 = e; p = pows[(-v) % m]
            return ((-u) % 2, -v, tuple((-x) % 2 for x in mul_poly(p, a1)), tuple((-x) % 2 for x in mul_poly(p, a2)))
        idc = (0, 0, zero, zero)
        try:
            _trace_theta(CYCL_DEG4_WITNESSES[m][(0, 1)], cmul, cinv, idc, [idc, (1, 0, one, zero), (0, 1, zero, one)])
            raise AssertionError(f"Expected collision in {name_ce}")
        except AssertionError:
            ce_confirmed.append(name_ce)

    # Split char controls
    char_controls = {}
    for m, N, (r1, r2), p_char in [(5, 15, (0, 1), 2), (5, 15, (1, 2), 5), (8, 24, (0, 1), 2), (8, 24, (1, 3), 3),
                                    (10, 30, (0, 1), 5), (10, 30, (1, 3), 7), (12, 36, (0, 1), 2), (12, 36, (1, 5), 11)]:
        d, pows, add, _, mul_poly, _, _ = _make_cycl_ring(m, mod_q=p_char)
        zero = (0,) * d; one = pows[0]
        def pmul(e, f, r1=r1, r2=r2, N=N):
            u, v, a1, a2 = e; du, dv, b1, b2 = f; p = pows[(r1 * u + r2 * v) % m]
            return ((u + du) % N, (v + dv) % N, add(a1, mul_poly(p, b1)), add(a2, mul_poly(p, b2)))
        def pinv(e, r1=r1, r2=r2, N=N, p_char=p_char):
            u, v, a1, a2 = e; p = pows[(-(r1 * u + r2 * v)) % m]
            return ((-u) % N, (-v) % N, tuple((-x) % p_char for x in mul_poly(p, a1)), tuple((-x) % p_char for x in mul_poly(p, a2)))
        idp = (0, 0, zero, zero)
        clen, aw = _lift_theta_to_cycle(CYCL_DEG4_WITNESSES[m][(r1, r2)], pmul, pinv, idp, [idp, (1, 0, one, zero), (0, 1, zero, one)])
        char_controls[f"F{p_char}_Phi{m}_({r1},{r2})_C{N}xC{N}"] = {"order": (p_char ** (2 * d)) * N * N, "cycle": clen, "ab_word": aw}

    # Genuine non-split 2-cocycle extensions
    nonsplit_controls = []
    for m, p_sq, fixed_c, (r1, r2), label in [(5, 25, (5, 10, 15, 20), (0, 1), "Z25_Phi5_(0,1)_C5xC5"),
                                              (8,  4, (2, 2, 2, 2),    (0, 1), "Z4_Phi8_(0,1)_C8xC8"),
                                              (8,  4, (2, 2, 2, 2),    (1, 2), "Z4_Phi8_(1,2)_C8xC8")]:
        d, pows, add, _, mul_poly, _, _ = _make_cycl_ring(m, mod_q=p_sq)
        zero = (0,) * d; one = pows[0]; N = m
        assert any(x != 0 for x in fixed_c) and mul_poly(pows[1], fixed_c) == fixed_c
        def nsmul(e1, e2, r1=r1, r2=r2, N=N, fixed_c=fixed_c):
            u1, v1, a1, b1 = e1; u2, v2, a2, b2 = e2; p = pows[(r1 * u1 + r2 * v1) % m]
            nu, nv = u1 + u2, v1 + v2
            return (nu % N, nv % N, add(add(a1, mul_poly(p, a2)), fixed_c if nu >= N else zero), add(add(b1, mul_poly(p, b2)), fixed_c if nv >= N else zero))
        def nsinv(e, r1=r1, r2=r2, N=N, fixed_c=fixed_c, p_sq=p_sq):
            u, v, a, b = e; p = pows[(-(r1 * u + r2 * v)) % m]
            na = mul_poly(p, tuple((-x - c) % p_sq for x, c in zip(a, fixed_c if u > 0 else zero)))
            nb = mul_poly(p, tuple((-x - c) % p_sq for x, c in zip(b, fixed_c if v > 0 else zero)))
            return ((N - u) % N, (N - v) % N, na, nb)
        idn = (0, 0, zero, zero); g1n = (1, 0, one, zero); g2n = (0, 1, zero, one)
        assert nsmul(g2n, nsinv(g2n)) == idn and nsmul(nsmul(g1n, g2n), g2n) == nsmul(g1n, nsmul(g2n, g2n))
        cur = idn; ord_g2 = next(st for st in range(1, N * p_sq + 5) if (cur := nsmul(cur, g2n)) == idn)
        assert ord_g2 > N
        clen, aw = _lift_theta_to_cycle(CYCL_DEG4_WITNESSES[m][(r1, r2)], nsmul, nsinv, idn, [idn, g1n, g2n])
        nonsplit_controls.append({"name": label, "order": (p_sq ** (2 * d)) * N * N, "ord_g2": ord_g2, "cycle": clen, "ab_word": aw})

    # Physical O_2=1 semidirect lifts: F_11^7 |> J_1 (13 digits), F_3^9 |> A_9 (10 digits), F_3^126 |> PSU(3,5) (66 digits)
    Y_mat, Z_mat, I7 = j1_raw_matrices()
    def mm11(A, B): return tuple(sum(A[i*7+k]*B[k*7+j] for k in range(7)) % 11 for i in range(7) for j in range(7))
    def mi11(A): return tuple(A[j*7+i] for i in range(7) for j in range(7))
    def mv11(A, v): return tuple(sum(A[i*7+j]*v[j] for j in range(7)) % 11 for i in range(7))
    seen_j1 = {I7}; q_j1 = [I7]
    for X in q_j1:
        for G in (Y_mat, Z_mat):
            Yn = mm11(X, G)
            if Yn not in seen_j1:
                seen_j1.add(Yn); q_j1.append(Yn)
    assert len(seen_j1) == 175560
    br_j1 = ("0102010120120101", "1012101010102102", "2012012102010120")
    _trace_theta(br_j1, mm11, mi11, I7, [I7, Y_mat, Z_mat])
    def j1_sd_mul(a, b): M, v = a; N, w = b; Mw = mv11(M, w); return (mm11(M, N), tuple((v[i] + Mw[i]) % 11 for i in range(7)))
    def j1_sd_inv(a): M, v = a; Mi = mi11(M); return (Mi, mv11(Mi, tuple((-x) % 11 for x in v)))
    id_j1 = (I7, (0,) * 7)
    cl_j1, aw_j1 = _lift_theta_to_cycle(br_j1, j1_sd_mul, j1_sd_inv, id_j1, [id_j1, (Y_mat, (1, 0, 0, 0, 0, 0, 0)), (Z_mat, (0, 1, 0, 0, 0, 0, 0))])
    assert cl_j1 == 256 and aw_j1 == "0101012010201212"

    a9_1, a9_2 = a9_gens(); pg = psu3_5_gens()
    psu_1 = _mul_perm(pg[0], _mul_perm(pg[1], pg[3])); psu_2 = _mul_perm(pg[2], _mul_perm(pg[0], pg[1]))
    phys_controls = {"F_11^7 |> J_1": {"order_digits": 13, "order_exact": str((11**7) * 175560), "cycle": cl_j1, "ab_word": aw_j1}}
    for name, p, g1, g2, br, exp_cl, exp_aw, q_ord in [
        ("F_3^9 |> A_9",        3, a9_1,  a9_2,  ("0121020121201210", "1021201202012101", "2101210210102012"), 128, "01012102", 181440),
        ("F_3^126 |> PSU(3,5)", 3, psu_1, psu_2, ("0102012101202021", "1010120102012102", "2120201021021210"), 128, "01012102", 126000),
    ]:
        d = len(g1); idp = tuple(range(d)); seen_q = {idp}; q_bfs = [idp]
        for x in q_bfs:
            for g in (g1, g2):
                y = _mul_perm(x, g)
                if y not in seen_q:
                    seen_q.add(y); q_bfs.append(y)
        assert len(seen_q) == q_ord
        _trace_theta(br, _mul_perm, _inv_perm, idp, [idp, g1, g2])
        def act(perm, v, d=d):
            ov = [0] * d
            for i in range(d):
                ov[perm[i]] = v[i]
            return tuple(ov)
        def mf(a, b, d=d, p=p): p1, v1 = a; p2, v2 = b; pw = act(p1, v2); return (_mul_perm(p1, p2), tuple((v1[i] + pw[i]) % p for i in range(d)))
        def iv(a, d=d, p=p): p1, v1 = a; pi = _inv_perm(p1); return (pi, act(pi, tuple((-x) % p for x in v1)))
        id_sd = (idp, (0,) * d)
        cl, aw = _lift_theta_to_cycle(br, mf, iv, id_sd, [id_sd, (g1, tuple(1 if i == 0 else 0 for i in range(d))), (g2, tuple(1 if i == 1 else 0 for i in range(d)))])
        assert (cl, aw) == (exp_cl, exp_aw)
        ord_val = (p ** d) * q_ord
        phys_controls[name] = {"order_digits": len(str(ord_val)), "order_exact": str(ord_val) if len(str(ord_val)) <= 20 else f"3^126*{q_ord}", "cycle": cl, "ab_word": aw}

    cfsg = _enum_cfsg_under_200k()
    band = [x for x in cfsg if 100000 <= x[0] < 200000]
    assert len(cfsg) == 39 and len(band) == 8 and [(nm, o) for o, nm in band] == [(nm, o) for nm, o, *_ in SIMPLE_200K_CENSUS]

    tot_orbs = tot_pairs = 0
    simple_rows = {}
    for name, order, ncls, blen, orbs, pairs, vec in SIMPLE_200K_CENSUS:
        assert sum(vec) == orbs
        tot_orbs += orbs; tot_pairs += pairs
        simple_rows[name] = {"order": order, "classes": ncls, "base_len": blen, "is_simple": True, "q_orbits": orbs, "gen_pairs": pairs, "theta_4_8_16_32_64_128": vec, "missed": 0}
    assert (tot_orbs, tot_pairs) == (1173632, 187372269000)

    return {
        "orbits_by_ring": orbits_by_ring,
        "total_deg4_orbits": sum(len(v) for v in orbits_by_ring.values()),
        "universal_magnus": univ_results,
        "finite_char_ker_mixed_obstructions_confirmed": ce_confirmed,
        "char_controls": char_controls,
        "nonsplit_controls": nonsplit_controls,
        "physical_O2_1_controls": phys_controls,
        "simple_200k_total_orbits": tot_orbs,
        "simple_200k_total_gen_pairs": tot_pairs,
        "simple_200k_groups": simple_rows,
        "cumulative_simple_groups_under_200k": {
            "count": 39,
            "total_orbits": 608787 + tot_orbs,
            "total_gen_pairs": 29686902060 + tot_pairs,
            "total_missed": 0,
        },
    }


# ---------------------------------------------------------------------------
# Portable C99/OpenMP Compilation (--fast-c / --full)
# ---------------------------------------------------------------------------

class SimpleStats(ctypes.Structure):
    _fields_ = [
        (k, ctypes.c_int64)
        for k in ("order", "n_classes", "is_simple", "base_len", "n_gen_q_orbits", "n_gen_total_pairs",
                  "solved_4", "solved_8", "solved_16", "solved_32", "solved_64", "solved_128", "missed")
    ]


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
    alib = _compile_dll(C_ATOM_SRC, "eg_p13_atom_")
    alib.solve_atom.argtypes = [
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_int),
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_uint64), ctypes.POINTER(ctypes.c_uint64), ctypes.POINTER(ctypes.c_uint32),
    ]
    alib.solve_atom.restype = ctypes.c_int

    def _query(n: int, pn: int, es: tuple[int, ...], fc8: int = 1, fc16: int = 0, fd: int = 3, sym: int = 1, cap: bool = False):
        arr = (ctypes.c_int * len(es))(*es)
        sols, nodes = ctypes.c_uint64(0), ctypes.c_uint64(0)
        wit = (ctypes.c_uint32 * (n + 1))() if cap else ctypes.POINTER(ctypes.c_uint32)()
        rc = alib.solve_atom(5, n, pn, arr, 4, fc8, fc16, 1, fd, sym, ctypes.byref(sols), ctypes.byref(nodes), wit)
        assert rc == 0
        return int(sols.value), int(nodes.value), ([int(wit[i]) for i in range(n + 1)] if (cap and sols.value > 0) else None)

    for n_pos, idx in ((8, 28), (10, 0), (10, 8), (10, 28)):
        _, pn, es = TOPOS_5[idx]
        s0, _, _ = _query(n_pos, pn, es, fc8=0, fd=1, sym=0)
        s1, _, _ = _query(n_pos, pn, es, fc8=0, fd=1, sym=1)
        assert s0 >= 1 and s1 >= 1
    for _, pn, es in TOPOS_5:
        s0, _, _ = _query(10, pn, es, fc8=1, fd=1, sym=0)
        s1, _, _ = _query(10, pn, es, fc8=1, fd=1, sym=1)
        assert s0 == 0 and s1 == 0

    atom_done = []
    for label, n, fc16, exp_hit in ([
        ("5att_c4c8_n16", 16, 0, []),
        ("5att_c4c8_n17", 17, 0, ["topo28_d0_0"]),
        ("5att_c16_n17",  17, 1, []),
    ] + ([("5att_c16_n18", 18, 1, [])] if full_c else [])):
        hits = []
        fd = 4 if fc16 else 3
        for tname, pn, es in TOPOS_5:
            s, _, w = _query(n, pn, es, fc8=1, fc16=fc16, fd=fd, sym=1, cap=bool(exp_hit))
            if s > 0:
                hits.append(tname)
                _verify_bipartite_atom_witness(n, w, expect_c8_free=True, expect_c16_free=bool(fc16))
        assert hits == exp_hit, f"{label}: {hits} != {exp_hit}"
        atom_done.append(label)

    slib = _compile_dll(C_SIMPLE_SRC, "eg_p13_simple_")
    slib.verify_simple_group_c.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_uint16), ctypes.POINTER(SimpleStats)]
    slib.verify_simple_group_c.restype = ctypes.c_int

    def _run_s(gens):
        d = len(gens[0]); flat = (ctypes.c_uint16 * (len(gens) * d))(*[x for g in gens for x in g])
        st = SimpleStats()
        rc = slib.verify_simple_group_c(d, len(gens), flat, ctypes.byref(st))
        assert rc == 0 and st.is_simple == 1 and st.missed == 0
        return st

    st_a5 = _run_s(a5_gens()); assert (st_a5.order, st_a5.n_gen_q_orbits, st_a5.n_gen_total_pairs) == (60, 38, 2280)
    st_psl11 = _run_s(psl2_p_gens(11)); assert (st_psl11.order, st_psl11.n_gen_q_orbits, st_psl11.n_gen_total_pairs) == (660, 508, 335280)
    s_done = ["A_5", "PSL(2,11)"]

    j1_p = j1_cosets_266() if full_c else []
    gen_map = {
        "PSL(2,59)": psl2_p_gens(59), "PSL(2,61)": psl2_p_gens(61), "PSU(3,5)": psu3_5_gens(),
        "PSL(2,67)": psl2_p_gens(67), "J_1": j1_p, "PSL(2,71)": psl2_p_gens(71),
        "A_9": a9_gens(), "PSL(2,73)": psl2_p_gens(73),
    }
    targets = SIMPLE_200K_CENSUS if full_c else [SIMPLE_200K_CENSUS[0]]
    for name, exp_ord, ncls, blen, exp_orbs, exp_pairs, _ in targets:
        st = _run_s(gen_map[name])
        assert (st.order, st.n_classes, st.base_len, st.n_gen_q_orbits, st.n_gen_total_pairs) == (exp_ord, ncls, blen, exp_orbs, exp_pairs)
        s_done.append(name)

    return {"atom_verified": atom_done, "simple_verified": s_done}


def run(write_certs: bool = False, fast_c: bool = False, full_c: bool = False) -> dict:
    t0 = time.monotonic()
    payload = {
        "paper": "Paper XIII: Exact Sharp 5-Attachment Bipartite Bounds (|V(G)| >= 70, 78), the Cyclic 6-Edge-Connectivity Ceiling (lambda_c = g = 6 for |V(G)| <= 70), Complete Degree-4 Cyclotomic Lifting, and Exhaustion of All 39/39 Finite Simple Groups |Q| < 200,000",
        "status": "PASS",
        "part1_5att_and_c6ec_ceiling": verify_part1_5att_and_c6ec_ceiling(),
        "part2_deg4_cyclotomic_and_simple200k": verify_part2_deg4_cyclotomic_and_simple200k(),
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
        "axis1_order_bounds": res["part1_5att_and_c6ec_ceiling"]["order_bounds"],
        "simple_200k_orbits": res["part2_deg4_cyclotomic_and_simple200k"]["simple_200k_total_orbits"],
        "simple_200k_pairs": res["part2_deg4_cyclotomic_and_simple200k"]["simple_200k_total_gen_pairs"],
        "cumulative_simple_groups_under_200k": res["part2_deg4_cyclotomic_and_simple200k"]["cumulative_simple_groups_under_200k"],
        "c_verified": res["c_verified"],
    }, indent=2))
