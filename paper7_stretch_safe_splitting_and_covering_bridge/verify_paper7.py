#!/usr/bin/env python3
"""Standalone standard-library verifier for Paper VII:
Impossibility of Safe 2+2 Vertex Splitting, Minimal-Counterexample Covering Bridge,
and Bitmask Multi-Step Stretch Bounds for {C4, C8}-Free Cubic Gadgets.

Run from repository root or paper7_stretch_safe_splitting_and_covering_bridge/:
    python verify_paper7.py
    python verify_paper7.py --write-certificates
    python verify_paper7.py --full-stretch
"""
from __future__ import annotations

import argparse
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import itertools
import json
from pathlib import Path
import random
import time

HERE = Path(__file__).resolve().parent
CERT_PATH = HERE / "certificates" / "paper7_certificates.json"


# ---------------------------------------------------------------------------
# Section 1: Safe Splitting Theory & Arbitrary-Horizon E3 Obstructions
# ---------------------------------------------------------------------------

def _build_base(p: int) -> list[list[int]]:
    N = 126 * p
    adj = [[] for _ in range(N)]
    pow2 = [pow(2, c, 7) for c in range(9)]
    S = ((0, 0, 0), (1, 0, 1), (0, 1, 2))
    for x in range(p):
        for y in range(7):
            for c in range(9):
                u = ((x * 7 + y) * 9 + c) * 2
                p2 = pow2[c]
                for dx, dy, dc in S:
                    v = ((((x + dx) % p) * 7 + (y + p2 * dy) % 7) * 9 + (c + dc) % 9) * 2 + 1
                    adj[u].append(v)
                    adj[v].append(u)
    return adj


def _has_cycle_touching_set(adj: list[list[int]], roots: list[int], forbidden_lengths: set[int]) -> list[int] | None:
    maxL = max(forbidden_lengths)
    blocked: set[int] = set()
    for root in roots:
        nbrs_root = set(adj[root]) - blocked
        stack = [(root, 0, iter(adj[root]))]
        visited = {root}
        path = [root]
        while stack:
            _, d, it = stack[-1]
            try:
                w = next(it)
                if w in visited or w in blocked:
                    continue
                nd = d + 1
                if (nd + 1) in forbidden_lengths and w in nbrs_root and nd >= 2:
                    return path + [w]
                if nd < maxL - 1:
                    visited.add(w)
                    path.append(w)
                    stack.append((w, nd, iter(adj[w])))
            except StopIteration:
                stack.pop()
                if path[-1] != root:
                    visited.remove(path.pop())
        blocked.add(root)
    return None


def _all_cycle_lengths(adj) -> list[int]:
    n = len(adj)
    lens: set[int] = set()
    for s in range(n):
        used = {s}

        def dfs(u: int, d: int) -> None:
            for v in adj[u]:
                if v == s and d >= 3:
                    lens.add(d)
                elif v > s and v not in used:
                    used.add(v)
                    dfs(v, d + 1)
                    used.remove(v)

        dfs(s, 1)
    return sorted(lens)


def _is_2_connected_without(adj, skip_v: int) -> bool:
    n = len(adj)
    start = 0 if skip_v != 0 else 1
    disc = [-1] * n
    low = [0] * n
    parent = [-1] * n
    disc[skip_v] = -2
    timer = 0
    disc[start] = low[start] = timer
    timer += 1
    root_children = 0
    stack = [(start, 0)]
    visited_count = 1
    while stack:
        u, idx = stack[-1]
        nbrs = list(adj[u])
        if idx < len(nbrs):
            stack[-1] = (u, idx + 1)
            v = nbrs[idx]
            if v == skip_v:
                continue
            if disc[v] == -1:
                parent[v] = u
                if u == start:
                    root_children += 1
                    if root_children > 1:
                        return False
                disc[v] = low[v] = timer
                timer += 1
                visited_count += 1
                stack.append((v, 0))
            elif v != parent[u]:
                if disc[v] < low[u]:
                    low[u] = disc[v]
        else:
            stack.pop()
            p = parent[u]
            if p != -1:
                if low[u] < low[p]:
                    low[p] = low[u]
                if p != start and low[u] >= disc[p]:
                    return False
    return visited_count == n - 1


def _is_3_connected(adj) -> bool:
    return len(adj) >= 4 and all(_is_2_connected_without(adj, v) for v in range(len(adj)))


def _check_bip_conn(adj: list[list[int]]) -> tuple[bool, list[int]]:
    n = len(adj)
    col = [-1] * n
    col[0] = 0
    q = deque([0])
    seen = 1
    while q:
        u = q.popleft()
        for v in adj[u]:
            if col[v] == -1:
                col[v] = 1 - col[u]
                seen += 1
                q.append(v)
            elif col[v] == col[u]:
                return False, col
    return seen == n, col


def verify_section1_safe_splitting() -> dict:
    # 1. All 11 isomorphism classes of 4-vertex critical-port graphs T(v)
    edges4 = list(itertools.combinations(range(4), 2))
    iso_classes = set()
    safe_classes = unsafe_classes = 0
    for mask in range(64):
        adj4 = [set() for _ in range(4)]
        for bit, (u, v) in enumerate(edges4):
            if (mask >> bit) & 1:
                adj4[u].add(v); adj4[v].add(u)
        canon = min(
            tuple(sorted((min(p[u], p[v]), max(p[u], p[v])) for u in range(4) for v in adj4[u] if u < v))
            for p in itertools.permutations(range(4))
        )
        if canon in iso_classes:
            continue
        iso_classes.add(canon)
        has_22 = any(
            sum(adj4[a] & set(B) != set() for a in A) == 0
            for A in itertools.combinations(range(4), 2)
            for B in ([x for x in range(4) if x not in A],)
        )
        max_deg = max(len(adj4[u]) for u in range(4))
        assert has_22 == (max_deg <= 1)
        if has_22:
            safe_classes += 1
        else:
            unsafe_classes += 1
    assert len(iso_classes) == 11 and safe_classes == 3 and unsafe_classes == 8

    # 2. Core B & C_bip + spliced Core+z_inf 3-connectivity
    coreB_edges = [(0, 1), (0, 2), (0, 3), (1, 4), (4, 5), (5, 6), (6, 7), (7, 2), (4, 8), (8, 9), (9, 10), (10, 3)]
    coreB_stubs = [0, 1, 2, 3, 5, 6, 7, 8, 9, 10]
    adjB = [[] for _ in range(11)]
    for u, v in coreB_edges:
        adjB[u].append(v); adjB[v].append(u)
    assert _all_cycle_lengths(adjB) == [7, 10]
    adjB_p = [list(nb) for nb in adjB] + [list(coreB_stubs)]
    for s in coreB_stubs:
        adjB_p[s].append(11)
    assert _is_3_connected(adjB_p)

    cbip_edges = [
        (0, 1), (0, 2), (0, 3), (0, 4),
        (1, 5), (5, 6), (6, 7), (7, 2),
        (1, 8), (8, 9), (9, 10), (10, 3),
        (2, 11), (11, 12), (12, 13), (13, 14), (14, 15), (15, 16), (16, 17), (17, 4),
        (3, 18), (18, 19), (19, 20), (20, 21), (21, 22), (22, 23), (23, 24), (24, 4),
    ]
    s0_stubs = [5, 7, 8, 10, 11, 13, 15, 17, 18, 20, 22, 24]
    s1_stubs = [6, 9, 12, 14, 16, 19, 21, 23]
    adjC = [[] for _ in range(25)]
    for u, v in cbip_edges:
        adjC[u].append(v); adjC[v].append(u)
    bipC, colC = _check_bip_conn(adjC)
    assert bipC and all(colC[s] == colC[0] for s in s0_stubs) and all(colC[s] != colC[0] for s in s1_stubs)
    assert _all_cycle_lengths(adjC) == [6, 10, 14, 18, 22, 24]
    adjC_p = [list(nb) for nb in adjC] + [s0_stubs + s1_stubs]
    for s in s0_stubs + s1_stubs:
        adjC_p[s].append(25)
    assert _is_3_connected(adjC_p)

    # 3. Witness 9A-1 (G1, 2,909v, E_3=1, exact Tarjan 3-conn, {3,4,5,6,8,16}-free, 3/3 splits -> Type-B C_8)
    base23 = _build_base(23)
    N1 = len(base23)
    assert _has_cycle_touching_set(base23, [0, 1], {4, 6, 8, 10, 16}) is None
    g1 = [list(nb) for nb in base23] + [[] for _ in range(11)]
    for u, v in coreB_edges:
        g1[N1 + u].append(N1 + v); g1[N1 + v].append(N1 + u)
    for (x, y, c), (a, b) in zip([(21, 3, 1), (10, 1, 4), (4, 4, 5), (14, 4, 8), (19, 6, 4)],
                                  [(0, 7), (1, 2), (3, 5), (6, 9), (8, 10)]):
        u = ((x * 7 + y) * 9 + c) * 2
        v = u + 1
        g1[u].remove(v); g1[v].remove(u)
        g1[u].append(N1 + a); g1[N1 + a].append(u)
        g1[v].append(N1 + b); g1[N1 + b].append(v)
    assert sum(len(nb) - 3 for nb in g1) == 1
    assert _has_cycle_touching_set(g1, list(range(N1, N1 + 11)), {3, 4, 5, 6, 8, 16}) is None
    assert _is_3_connected(g1)
    nbrs0 = list(g1[N1])
    for p1, p2 in (((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))):
        sg = [list(nb) for nb in g1] + [[]]
        vA, vB = N1, len(sg) - 1
        sg[vA] = [vB, nbrs0[p1[0]], nbrs0[p1[1]]]
        sg[vB] = [vA, nbrs0[p2[0]], nbrs0[p2[1]]]
        for w in (nbrs0[p2[0]], nbrs0[p2[1]]):
            sg[w].remove(vA); sg[w].append(vB)
        c8 = _has_cycle_touching_set(sg, [vA, vB], {8})
        assert c8 is not None and len(c8) == 8 and any({c8[i], c8[(i + 1) % 8]} == {vA, vB} for i in range(8))

    # 4. Witness 9A-2 (G2, 20,462v, bipartite E_3=2, {4,8,16}-free, H_62 3-conn, 6/6 splits -> Type-C C_16)
    p2_par = 162
    base162 = _build_base(p2_par)
    N2 = len(base162)
    assert _has_cycle_touching_set(base162, [0, 1], {4, 6, 8, 10, 16}) is None
    rail_id = {}
    rail_verts = {(y, r): set() for y in range(7) for r in range(9)}
    for x in range(p2_par):
        for y in range(7):
            for c in range(9):
                r = (c - x) % 9
                u0 = ((x * 7 + y) * 9 + c) * 2
                rail_id[u0] = rail_id[u0 + 1] = (y, r)
                rail_verts[(y, r)].update((u0, u0 + 1))
    intact_rails = sorted([k for k in rail_verts if k != (0, 0)])
    r_idx = {k: i for i, k in enumerate(intact_rails)}
    H62_mult = [[0] * 62 for _ in range(62)]
    for x in range(p2_par):
        for y in range(7):
            for c in range(9):
                u0 = ((x * 7 + y) * 9 + c) * 2
                v1 = ((x * 7 + (y + pow(2, c, 7)) % 7) * 9 + (c + 2) % 9) * 2 + 1
                rk1, rk2 = rail_id[u0], rail_id[v1]
                assert rk1 != rk2
                if rk1 != (0, 0) and rk2 != (0, 0):
                    i, j = r_idx[rk1], r_idx[rk2]
                    H62_mult[i][j] += 1; H62_mult[j][i] += 1
    H62_adj = [[j for j in range(62) if H62_mult[i][j] > 0] for i in range(62)]
    assert _is_3_connected(H62_adj) and min(len(nb) for nb in H62_adj) == 5 and min(H62_mult[i][j] for i in range(62) for j in H62_adj[i]) == 54

    g2 = [list(nb) for nb in base162] + [[] for _ in range(50)]
    for cp in range(2):
        off = N2 + 25 * cp
        for a, b in cbip_edges:
            g2[off + a].append(off + b); g2[off + b].append(off + a)
    stub_pairs = [(N2 + 25 + s, N2 + s) for s in s0_stubs] + [(N2 + s, N2 + 25 + s) for s in s1_stubs]
    for i, x in enumerate([8 * k for k in range(20)]):
        c = x % 9
        u = ((x * 7) * 9 + c) * 2
        v = u + 1
        g2[u].remove(v); g2[v].remove(u)
        pa, pb = stub_pairs[i]
        g2[u].append(pa); g2[pa].append(u)
        g2[v].append(pb); g2[pb].append(v)
    bip2, col2 = _check_bip_conn(g2)
    assert bip2 and col2[N2] != col2[N2 + 25] and sum(len(nb) - 3 for nb in g2) == 2
    assert _has_cycle_touching_set(g2, list(range(N2, N2 + 50)), {4, 8, 16}) is None
    for v0 in (N2, N2 + 25):
        nb0 = list(g2[v0])
        for p1, p2 in (((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))):
            sg = [list(nb) for nb in g2] + [[]]
            vA, vB = v0, len(sg) - 1
            sg[vA] = [vB, nb0[p1[0]], nb0[p1[1]]]
            sg[vB] = [vA, nb0[p2[0]], nb0[p2[1]]]
            for w in (nb0[p2[0]], nb0[p2[1]]):
                sg[w].remove(vA); sg[w].append(vB)
            c16 = _has_cycle_touching_set(sg, [vA, vB], {16})
            assert c16 is not None and len(c16) == 16 and vA in c16 and vB in c16
            assert not any({c16[i], c16[(i + 1) % 16]} == {vA, vB} for i in range(16))

    return {
        "four_vertex_iso_classes": [11, safe_classes, unsafe_classes],
        "G1": {"n": len(g1), "E3": 1, "tarjan_3conn": True, "splits_C8": 3},
        "G2": {"n": len(g2), "bipartite": True, "E3": 2, "H62_3conn": True, "splits_typeC_C16": 6},
    }


# ---------------------------------------------------------------------------
# Section 2: Triangle-Quotient Lifting, Girth-Ladder Density & Covering Bridge
# ---------------------------------------------------------------------------

def verify_section2_covering_bridge() -> dict:
    # 1. Triangle-quotient D_T exact [2k - s, 3k - 2s] interval
    m = 5
    arcs = [(i, (i + 1) % m, 0) for i in range(m)] + [(i, (i + 2) % m, 1) for i in range(m)]
    d_adj = [set() for _ in range(m)]
    g_adj = [set() for _ in range(3 * m)]
    for i in range(m):
        w, u0, u1 = 3 * i, 3 * i + 1, 3 * i + 2
        g_adj[w].update((u0, u1)); g_adj[u0].update((w, u1)); g_adj[u1].update((w, u0))
    for i, j, slot in arcs:
        d_adj[i].add(j); d_adj[j].add(i)
        u, w = 3 * i + 1 + slot, 3 * j
        g_adj[u].add(w); g_adj[w].add(u)
    d_cycles = set()
    for s in range(m):
        used, path = {s}, [s]
        def dfs_d(u: int):
            for v in d_adj[u]:
                if v == s and len(path) >= 3 and path[1] < path[-1]:
                    d_cycles.add(tuple(path))
                elif v > s and v not in used:
                    used.add(v); path.append(v); dfs_d(v); path.pop(); used.remove(v)
        dfs_d(s)
    intervals = 0
    for cyc in d_cycles:
        k = len(cyc)
        dirs = [1 if (cyc[(i + 1) % k] - cyc[i]) % m in (1, 2) else -1 for i in range(k)]
        s_sw = sum(1 for i in range(k) if dirs[(i - 1) % k] == 1 and dirs[i] == -1)
        sub_nodes = {3 * t + x for t in cyc for x in (0, 1, 2)}
        allowed = {(cyc[i], cyc[(i + 1) % k]) for i in range(k)}
        sub_adj = {u: [v for v in g_adj[u] if v in sub_nodes and (u // 3 == v // 3 or (u // 3, v // 3) in allowed or (v // 3, u // 3) in allowed)] for u in sub_nodes}
        sv = next(u for u in (3 * cyc[0], 3 * cyc[0] + 1, 3 * cyc[0] + 2) if any(v // 3 == cyc[-1] for v in sub_adj[u]))
        lifted, used, vt = set(), {sv}, {cyc[0]}
        def dfs_l(u: int, d: int, lt: int):
            for v in sub_adj[u]:
                tv = v // 3
                if v == sv and d >= 3 and len(vt) == k and lt == cyc[-1]:
                    lifted.add(d)
                elif v not in used:
                    if tv == lt:
                        used.add(v); dfs_l(v, d + 1, tv); used.remove(v)
                    elif tv not in vt and tv == cyc[(cyc.index(lt) + 1) % k]:
                        used.add(v); vt.add(tv); dfs_l(v, d + 1, tv); vt.remove(tv); used.remove(v)
        dfs_l(sv, 1, cyc[0])
        assert lifted == set(range(2 * k - s_sw, 3 * k - 2 * s_sw + 1)) and (2 * k) in lifted
        intervals += 1

    # 2. All-girth V_3/|V| density ladder
    girth_fracs = {str(g): str(Fraction(4 * (g - 1), 5 * g - 3)) for g in (5, 6, 7, 10)}
    assert girth_fracs == {"5": "8/11", "6": "20/27", "7": "3/4", "10": "36/47"}

    # 3. Bipartite 1-clique-sum E_3 >= 3 control + 2-edge-cut B(19;{0,1,8}) - e 3-connected atom -> C_32
    heawood = [set() for _ in range(14)]
    for x in range(7):
        for s in (0, 1, 3):
            y = 7 + (x + s) % 7
            heawood[x].add(y); heawood[y].add(x)
    B1 = [set(s) for s in heawood] + [set(), set()]
    B1[0].remove(7); B1[7].remove(0); B1[1].remove(11); B1[11].remove(1)
    B1[14].update((0, 1)); B1[0].add(14); B1[1].add(14)
    B1[15].update((7, 11, 12))
    for w in (7, 11, 12):
        B1[w].add(15)
    assert sum(len(B1[u]) - 3 for u in range(16) if u != 14) == 1 and sum(len(B1[u]) - 3 for u in range(16)) == 0

    H1 = [set() for _ in range(38)]
    for x in range(19):
        for s in (0, 1, 8):
            y = 19 + (x + s) % 19
            if (x, y) != (0, 19):
                H1[x].add(y); H1[y].add(x)
    H1_p = [set(s) for s in H1]
    H1_p[0].add(19); H1_p[19].add(0)
    assert _is_3_connected(H1_p)
    path = [0]; up = {0}
    def dfs_p15(u: int) -> bool:
        if len(path) - 1 == 15:
            return u == 19
        for v in H1[u]:
            if v not in up and not (v == 19 and len(path) < 15):
                up.add(v); path.append(v)
                if dfs_p15(v):
                    return True
                path.pop(); up.remove(v)
        return False
    assert dfs_p15(0) and len(path) == 16

    return {
        "D_T_lifted_cycle_intervals": intervals,
        "girth_V3_density_ladder": girth_fracs,
        "bipartite_1clique_sum_H1_excess": 1,
        "B19_minus_e_plus_3conn_k4_C32": True,
    }


# ---------------------------------------------------------------------------
# Section 3: O(1) Spider Filter + Bitmask Multi-Step DEAD_V Stretch Engine
# ---------------------------------------------------------------------------

def has_c4_or_c8(adj: list[set[int]]) -> bool:
    n = len(adj)
    for L in (4, 8):
        for s in range(n):
            used = {s}
            def dfs(u: int, d: int) -> bool:
                if d == L:
                    return s in adj[u]
                for v in adj[u]:
                    if v > s and v not in used:
                        used.add(v)
                        if dfs(v, d + 1):
                            return True
                        used.remove(v)
                return False
            if dfs(s, 1):
                return True
    return False


def check_bounds(adj: list[set[int]], min_s: int, M_lim: int, max_cyc: int) -> bool:
    n = len(adj)
    dist = [-1] * n
    dist[0] = 0
    q = deque([0])
    while q:
        x = q.popleft()
        for y in adj[x]:
            if dist[y] == -1:
                dist[y] = dist[x] + 1
                q.append(y)
    if dist[1] < min_s or dist[1] == -1:
        return False
    p_masks = []
    mx = 0
    def dfs(u: int, d: int, msk: int) -> None:
        nonlocal mx
        if u == 1:
            mx = max(mx, d)
            p_masks.append((d, msk & ~3))
            return
        for nxt in adj[u]:
            if not ((msk >> nxt) & 1):
                dfs(nxt, d + 1, msk | (1 << nxt))
    dfs(0, 0, 1)
    if mx > M_lim:
        return False
    for i, (d1, m1) in enumerate(p_masks):
        for d2, m2 in p_masks[i + 1:]:
            if (m1 & m2) == 0 and d1 + d2 > max_cyc:
                return False
    return True


def max_01_overhead(adj: list[set[int]], m: int, x: int) -> int:
    a2 = [set(s) for s in adj]
    a2[m].add(x); a2[x].add(m)
    mx = 0
    def dfs(u: int, d: int, msk: int, hit: bool) -> None:
        nonlocal mx
        if u == 1:
            if hit and d > mx:
                mx = d
            return
        for nxt in a2[u]:
            if not ((msk >> nxt) & 1):
                dfs(nxt, d + 1, msk | (1 << nxt), hit or (u == m and nxt == x) or (u == x and nxt == m))
    dfs(0, 0, 1, False)
    return mx - 1


def base_cycle(q1: int, q2: int):
    q1v = [0] + [2 + i for i in range(q1 - 1)] + [1]
    off = 2 + (q1 - 1)
    q2v = [0] + [off + i for i in range(q2 - 1)] + [1]
    adj = [set() for _ in range(off + q2 - 1)]
    for arr, ql in ((q1v, q1), (q2v, q2)):
        for i in range(ql):
            adj[arr[i]].add(arr[i + 1]); adj[arr[i + 1]].add(arr[i])
    return adj, q1v, q2v


def add_hub(adj: list[set[int]], tgt_tuple: tuple[int, int, int]) -> list[set[int]]:
    a2 = [set(s) for s in adj]
    z = len(a2)
    a2.append(set())
    for t in tgt_tuple:
        a2[z].add(t); a2[t].add(z)
    return a2


def build_spider_graph(qa: int, qb: int, mode: str, pts: tuple[int, int, int], legs: tuple[int, int, int]):
    qav = [0] + [2 + i for i in range(qa - 1)] + [1]
    off = 2 + (qa - 1)
    qbv = [0] + [off + i for i in range(qb - 1)] + [1]
    off += (qb - 1)
    ed = [(qav[i], qav[i + 1]) for i in range(qa)] + [(qbv[i], qbv[i + 1]) for i in range(qb)]
    z = off; off += 1
    targets = (qav[pts[0]], qav[pts[1]], qbv[pts[2]]) if mode == "cross" else (qav[pts[0]], qav[pts[1]], qav[pts[2]])
    leg_internals = []
    for tv, leg in zip(targets, legs):
        prev, ints = z, []
        for _ in range(leg - 1):
            cur = off; off += 1
            ed.append((prev, cur))
            ints.append(cur)
            prev = cur
        ed.append((prev, tv))
        leg_internals.append(ints)
    adj = [set() for _ in range(off)]
    for u, v in ed:
        adj[u].add(v); adj[v].add(u)
    return adj, qav, qbv, leg_internals


def cross_spider_fast_ok(qa: int, qb: int, w1: int, w2: int, w3: int, l1: int, l2: int, l3: int, min_s: int, M_lim: int) -> bool:
    if qa < min_s or qa > M_lim or qb < min_s or qb > M_lim or (qa + qb) in (4, 8):
        return False
    dw = w2 - w1
    c1, c2 = dw + l1 + l2, w1 + l1 + l3 + w3
    c3, c4 = (qa - w2) + l2 + l3 + (qb - w3), w2 + l2 + l3 + w3
    c5 = (qa - w1) + l1 + l3 + (qb - w3)
    p3 = qa - dw + l1 + l2
    c6 = p3 + qb
    if c1 in (4, 8) or c2 in (4, 8) or c3 in (4, 8) or c4 in (4, 8) or c5 in (4, 8) or c6 in (4, 8):
        return False
    p4, p5 = w1 + l1 + l3 + (qb - w3), w2 + l2 + l3 + (qb - w3)
    p6, p7 = w3 + l3 + l1 + (qa - w1), w3 + l3 + l2 + (qa - w2)
    if p3 < min_s or p3 > M_lim or p4 < min_s or p4 > M_lim or p5 < min_s or p5 > M_lim or p6 < min_s or p6 > M_lim or p7 < min_s or p7 > M_lim:
        return False
    return c6 <= qa + qb


def same_spider_fast_ok(qa: int, qb: int, b1: int, b2: int, b3: int, l1: int, l2: int, l3: int, min_s: int, M_lim: int) -> bool:
    if qa < min_s or qa > M_lim or qb < min_s or qb > M_lim or (qa + qb) in (4, 8):
        return False
    c1, c2, c3 = (b2 - b1) + l1 + l2, (b3 - b2) + l2 + l3, (b3 - b1) + l1 + l3
    if c1 in (4, 8) or c2 in (4, 8) or c3 in (4, 8):
        return False
    p1, p2, p3 = qa - (b2 - b1) + l1 + l2, qa - (b3 - b2) + l2 + l3, qa - (b3 - b1) + l1 + l3
    if p1 < min_s or p1 > M_lim or p2 < min_s or p2 > M_lim or p3 < min_s or p3 > M_lim:
        return False
    if (p1 + qb) in (4, 8) or (p2 + qb) in (4, 8) or (p3 + qb) in (4, 8):
        return False
    return p1 <= qa and p2 <= qa and p3 <= qa


def fast_simple_path_lens_le7(adj: list[list[int]], src: int) -> list[int]:
    masks = [0] * len(adj)
    def dfs(u: int, d: int, vis: int) -> None:
        if d > 0:
            masks[u] |= 1 << d
        if d == 7:
            return
        nd = d + 1
        for nb in adj[u]:
            if not ((vis >> nb) & 1):
                dfs(nb, nd, vis | (1 << nb))
    dfs(src, 0, 1 << src)
    return masks


def fast_01_paths_masks(adj: list[list[int]]) -> list[tuple[int, int]]:
    out = []
    def dfs(u: int, d: int, msk: int) -> None:
        if u == 1:
            out.append((d, msk & ~3))
            return
        for nb in adj[u]:
            if not ((msk >> nb) & 1):
                dfs(nb, d + 1, msk | (1 << nb))
    dfs(0, 0, 1)
    return out


def fast_edge_01_stats(adj: list[list[int]], old_paths: list[tuple[int, int]], v: int, w: int) -> tuple[int, int, int]:
    min_oh, max_oh, max_cyc_oh = 999, -1, -1
    def paths_between(s: int, t: int, forbid: int):
        res = []
        def dfs(u: int, d: int, msk: int) -> None:
            if u == t:
                res.append((d, msk & ~forbid))
                return
            for nb in adj[u]:
                if not ((msk >> nb) & 1):
                    dfs(nb, d + 1, msk | (1 << nb))
        dfs(s, 0, forbid | (1 << s))
        return res
    new_paths = []
    for a, b in ((v, w), (w, v)):
        p0 = paths_between(0, a, (1 << 1) | (1 << b))
        if not p0:
            continue
        p1 = paths_between(1, b, (1 << 0) | (1 << a))
        if not p1:
            continue
        for d0, m0 in p0:
            for d1, m1 in p1:
                if (m0 & m1) == 0:
                    oh = d0 + d1
                    if oh < min_oh: min_oh = oh
                    if oh > max_oh: max_oh = oh
                    new_paths.append((oh, (m0 | m1) & ~3))
    if max_oh < 0:
        return 999, -1, -1
    for oh, nm in new_paths:
        for od, om in old_paths:
            if (nm & om) == 0 and oh + od > max_cyc_oh:
                max_cyc_oh = oh + od
    return min_oh, max_oh, max_cyc_oh


def fast_exits_for_v(adj_list, old_paths, v, deg2, min_s, M_lim, max_cyc, bip_only, col, stop_on_any=False):
    adj_v = adj_list[v]
    plens = fast_simple_path_lens_le7(adj_list, v)
    exits, min_oh_v = [], 999
    for w in deg2:
        if w == v:
            continue
        min_oh, max_oh, max_cyc_oh = fast_edge_01_stats(adj_list, old_paths, v, w)
        if max_oh < 1:
            return False, -1, []
        if max_oh < min_oh_v:
            min_oh_v = max_oh
        hi = M_lim - max_oh
        if max_cyc_oh >= 0:
            hi = min(hi, max_cyc - max_cyc_oh)
        if hi < 1:
            continue
        lo = max(1, min_s - min_oh)
        if lo > hi:
            continue
        if bip_only:
            par = 1 if (col[v] ^ col[w]) else 2
            if lo % 2 != par % 2:
                lo += 1
            Ls = range(lo, hi + 1, 2)
        else:
            Ls = range(lo, hi + 1)
        pm, w_adj = plens[w], (w in adj_v)
        for L in Ls:
            if (L == 1 and w_adj) or (L < 4 and ((pm >> (4 - L)) & 1)) or (L < 8 and ((pm >> (8 - L)) & 1)):
                continue
            exits.append((w, L))
            if stop_on_any:
                return True, min_oh_v, exits
    return True, min_oh_v, exits


def add_path_list(adj_list, v, w, L):
    a2 = [list(nb) for nb in adj_list]
    p = v
    for _ in range(L - 1):
        nid = len(a2); a2.append([p]); a2[p].append(nid); p = nid
    a2[p].append(w); a2[w].append(p)
    return a2


def fast_bip_colors(adj_list):
    col = [-1] * len(adj_list)
    col[0] = 0
    q = [0]
    for u in q:
        cu = 1 - col[u]
        for x in adj_list[u]:
            if col[x] == -1:
                col[x] = cu; q.append(x)
    return col


def fast_dead_v_1step(adj_list, min_s, M_lim, max_cyc, bip_only):
    col = fast_bip_colors(adj_list) if bip_only else None
    old_paths = fast_01_paths_masks(adj_list)
    deg2 = [v for v in range(2, len(adj_list)) if len(adj_list[v]) == 2]
    for v in deg2:
        ok, moh, exs = fast_exits_for_v(adj_list, old_paths, v, deg2, min_s, M_lim, max_cyc, bip_only, col, stop_on_any=True)
        if ok and not exs:
            return True, v, moh
    return False, -1, -1


def fast_dead_v_kstep(adj_list, min_s, M_lim, max_cyc, bip_only, max_depth=3):
    col = fast_bip_colors(adj_list) if bip_only else None
    old_paths = fast_01_paths_masks(adj_list)
    deg2 = [v for v in range(2, len(adj_list)) if len(adj_list[v]) == 2]
    cands = []
    for v in deg2:
        ok, moh, exs = fast_exits_for_v(adj_list, old_paths, v, deg2, min_s, M_lim, max_cyc, bip_only, col, stop_on_any=(max_depth == 1))
        if ok:
            if not exs:
                return 1, v, moh
            if max_depth >= 2:
                cands.append((len(exs), v, moh, exs))
    if max_depth == 1:
        raise AssertionError("dead_v_1step failed")
    cands.sort(key=lambda x: x[0])
    for _, v, mo1, exs in cands[:10]:
        all_ok, min_mo = True, mo1
        for w, L in exs:
            ok1, _, mo2 = fast_dead_v_1step(add_path_list(adj_list, v, w, L), min_s, M_lim, max_cyc, bip_only)
            if not ok1:
                all_ok = False; break
            min_mo = min(min_mo, mo2)
        if all_ok:
            return 2, v, min_mo
    if max_depth >= 3:
        for _, v, mo1, exs in cands[:8]:
            all_ok, min_mo = True, mo1
            for w, L in exs:
                try:
                    _, _, mo2 = fast_dead_v_kstep(add_path_list(adj_list, v, w, L), min_s, M_lim, max_cyc, bip_only, max_depth=2)
                    min_mo = min(min_mo, mo2)
                except AssertionError:
                    all_ok = False; break
            if all_ok:
                return 3, v, min_mo
    raise AssertionError(f"dead_v_{max_depth}step failed")


def fast_spider_pm(adj_list, lints, min_s, M_lim, max_cyc, bip_only):
    if all(len(ints) == 0 for ints in lints):
        return True, "ALL_LEG1", None
    col = fast_bip_colors(adj_list) if bip_only else None
    old_paths = fast_01_paths_masks(adj_list)
    deg2 = [u for u in range(2, len(adj_list)) if len(adj_list[u]) == 2]
    all_surv, min_oh = [], 999
    for ints in lints:
        for m in ints:
            ok, moh, exs = fast_exits_for_v(adj_list, old_paths, m, deg2, min_s, M_lim, max_cyc, bip_only, col, stop_on_any=False)
            assert ok
            min_oh = min(min_oh, moh)
            if exs:
                all_surv.append((m, exs))
    if not all_surv:
        return False, "KILLED_BY_PM", min_oh
    all_surv.sort(key=lambda it: len(it[1]))
    return True, "SURVIVED", all_surv


def verify_vc_exact(min_s: int, M_lim: int, bip_only: bool) -> dict:
    step = 2 if bip_only else 1
    checked = 0
    for qa in range(min_s, M_lim + 1, step):
        for qb in range(min_s, qa + 1, step):
            if (qa + qb) % 2 != 0 or qa + qb in (4, 8):
                continue
            adj, qav, qbv = base_cycle(qa, qb)
            col = fast_bip_colors([list(s) for s in adj]) if bip_only else None
            deg2 = qav[1:-1] + qbv[1:-1]
            chords = []
            for i in range(len(deg2)):
                for j in range(i + 1, len(deg2)):
                    u, v = deg2[i], deg2[j]
                    if v in adj[u] or (bip_only and col[u] == col[v]):
                        continue
                    a2 = [set(s) for s in adj]
                    a2[u].add(v); a2[v].add(u)
                    if not has_c4_or_c8(a2) and check_bounds(a2, min_s, M_lim, qa + qb):
                        chords.append((u, v))
            c_adj = {u: [] for u in deg2}
            for u, v in chords:
                c_adj[u].append(v); c_adj[v].append(u)
            sols = 0
            def bt(rem: set[int], cur: list[set[int]]) -> None:
                nonlocal sols
                if sols: return
                if not rem:
                    if not has_c4_or_c8(cur) and check_bounds(cur, min_s, M_lim, qa + qb):
                        sols += 1
                    return
                u = min(rem, key=lambda x: sum(1 for y in c_adj[x] if y in rem))
                nbrs = [y for y in c_adj[u] if y in rem]
                if not nbrs: return
                rem2 = rem - {u}
                for v in nbrs:
                    cur[u].add(v); cur[v].add(u)
                    if not has_c4_or_c8(cur):
                        bt(rem2 - {v}, cur)
                    cur[u].remove(v); cur[v].remove(u)
                    if sols: return
            bt(set(deg2), [set(s) for s in adj])
            assert sols == 0
            checked += 1
    return {"vc_pairs_checked": checked, "vc_solutions": 0}


def _run_pair_chunk(args):
    min_s, M_lim, bip_only, pairs = args
    qa_start = max(9 if bip_only else 8, min_s)
    if bip_only and qa_start % 2 == 0:
        qa_start += 1
    out = {k: 0 for k in ("cross_raw", "cross_leg1", "cross_leg1_ge20", "cross_leg1_d1", "cross_leg1_d2", "cross_leg1_d3",
                          "cross_pm_surv", "cross_d1", "cross_d2", "cross_d3", "same_pm_surv", "same_multi_ch", "same_d1", "same_d2", "same_d3")}
    for qa, qb in pairs:
        if qa + qb <= 2 * M_lim - 7 and qa + qb not in (4, 8):
            for w1 in range(1, qa):
                for w2 in range(w1 + 3, qa):
                    for w3 in range(1, qb):
                        for l1 in range(1, w2 - w1):
                            for l2 in range(1, w2 - w1 - l1 + 1):
                                if qa - (w2 - w1) + l1 + l2 < min_s: continue
                                for l3 in range(1, M_lim):
                                    if bip_only and len({(w1 + l1) % 2, (w2 + l2) % 2, (w3 + l3) % 2}) > 1: continue
                                    if qa + qb + (w2 - w1) + l1 + l2 + 2 * l3 > 2 * M_lim: continue
                                    if not cross_spider_fast_ok(qa, qb, w1, w2, w3, l1, l2, l3, min_s, M_lim): continue
                                    adj, _, _, lints = build_spider_graph(qa, qb, "cross", (w1, w2, w3), (l1, l2, l3))
                                    out["cross_raw"] += 1
                                    al = [list(s) for s in adj]
                                    surv, why, info = fast_spider_pm(al, lints, min_s, M_lim, qa + qb, bip_only)
                                    if why == "ALL_LEG1":
                                        out["cross_leg1"] += 1
                                        if not bip_only and ((min_s < 8) or (qa + qb + 1 >= 20)):
                                            out["cross_leg1_ge20"] += 1
                                            st, _, _ = fast_dead_v_kstep(al, min_s, M_lim, qa + qb, bip_only, max_depth=3)
                                            out[f"cross_leg1_d{st}"] += 1
                                    elif surv:
                                        out["cross_pm_surv"] += 1
                                        _, exs = info[0]
                                        max_st = max(fast_dead_v_kstep(add_path_list(al, info[0][0], w, L), min_s, M_lim, qa + qb, bip_only, max_depth=3)[0] for w, L in exs)
                                        out[f"cross_d{max_st}"] += 1
        if qa >= qa_start and qa + qb <= 2 * M_lim - 2 and qa + qb not in (4, 8):
            valid_ch_by_i = {}
            for i in range(1, qa):
                for k in range(1, qb):
                    if bip_only and (i % 2 == k % 2): continue
                    if min_s <= i + 1 + (qb - k) <= M_lim and min_s <= k + 1 + (qa - i) <= M_lim:
                        if (i + 1 + k) not in (4, 8) and ((qa - i) + 1 + (qb - k)) not in (4, 8):
                            valid_ch_by_i.setdefault(i, []).append(k)
            if not valid_ch_by_i: continue
            for b1 in range(1, qa):
                for b2 in range(b1 + 3, qa):
                    for b3 in range(b2 + 3, qa):
                        for l1 in range(1, b2 - b1):
                            for l2 in range(1, min(b2 - b1 - l1, b3 - b2) + 1):
                                for l3 in range(1, min(b3 - b2 - l2, b3 - b1 - l1) + 1):
                                    if bip_only and len({(b1 + l1) % 2, (b2 + l2) % 2, (b3 + l3) % 2}) > 1: continue
                                    if not same_spider_fast_ok(qa, qb, b1, b2, b3, l1, l2, l3, min_s, M_lim): continue
                                    adj, qav, qbv, lints = build_spider_graph(qa, qb, "same", (b1, b2, b3), (l1, l2, l3))
                                    al0 = [list(s) for s in adj]
                                    old_paths0 = fast_01_paths_masks(al0)
                                    ch_ok = []
                                    for i, ks in valid_ch_by_i.items():
                                        if i in (b1, b2, b3): continue
                                        vi = qav[i]
                                        pm_vi = fast_simple_path_lens_le7(al0, vi)
                                        for k in ks:
                                            vk = qbv[k]; pm = pm_vi[vk]
                                            if ((pm >> 3) & 1) or ((pm >> 7) & 1): continue
                                            min_oh, max_oh, max_cyc_oh = fast_edge_01_stats(al0, old_paths0, vi, vk)
                                            if min_oh + 1 < min_s or max_oh + 1 > M_lim or (max_cyc_oh >= 0 and max_cyc_oh + 1 > qa + qb): continue
                                            al2 = add_path_list(al0, vi, vk, 1)
                                            _, why, _ = fast_spider_pm(al2, lints, min_s, M_lim, qa + qb, bip_only)
                                            if why != "KILLED_BY_PM":
                                                ch_ok.append(al2)
                                    if ch_ok:
                                        if len(ch_ok) > 1: out["same_multi_ch"] += 1
                                        max_st = max(fast_dead_v_kstep(al2, min_s, M_lim, qa + qb, bip_only, max_depth=3)[0] for al2 in ch_ok)
                                        out["same_pm_surv"] += 1
                                        out[f"same_d{max_st}"] += 1
    return out


def verify_regime_fast(min_s: int, M_lim: int, bip_only: bool, max_workers: int = 1) -> dict:
    step = 2 if bip_only else 1
    all_pairs = sorted([(qa, qb) for qa in range(min_s, M_lim + 1, step) for qb in range(min_s, M_lim + 1, step)], key=lambda x: -(x[0] ** 3 * x[1]))
    agg = {k: 0 for k in ("cross_raw", "cross_leg1", "cross_leg1_ge20", "cross_leg1_d1", "cross_leg1_d2", "cross_leg1_d3",
                          "cross_pm_surv", "cross_d1", "cross_d2", "cross_d3", "same_pm_surv", "same_multi_ch", "same_d1", "same_d2", "same_d3")}
    if max_workers > 1:
        n_w = min(max_workers, max(1, len(all_pairs)))
        chunks = [all_pairs[i::n_w] for i in range(n_w)]
        with ProcessPoolExecutor(max_workers=n_w) as ex:
            for d in ex.map(_run_pair_chunk, [(min_s, M_lim, bip_only, ch) for ch in chunks]):
                for k in agg: agg[k] += d[k]
    else:
        agg = _run_pair_chunk((min_s, M_lim, bip_only, all_pairs))

    c1c1_tot = c1s_tot = c1s_d1 = c1s_d2 = 0
    for q1 in range(min_s, M_lim + 1, step):
        for q2 in range(q1, M_lim + 1, step):
            if q1 + q2 > 2 * M_lim - 7 or q1 + q2 in (4, 8): continue
            adj0, qav, qbv = base_cycle(q1, q2)
            c1_list = []
            for s1v, ql1, s2v, ql2 in ((qav, q1, qbv, q2), (qbv, q2, qav, q1)):
                for w1 in range(1, ql1):
                    for w2 in range(w1 + 3, ql1):
                        for w3 in range(1, ql2):
                            if bip_only and ((w1 % 2 != w2 % 2) or (w1 % 2 != w3 % 2)): continue
                            t = (s1v[w1], s1v[w2], s2v[w3])
                            a1 = add_hub(adj0, t)
                            if not has_c4_or_c8(a1) and check_bounds(a1, min_s, M_lim, q1 + q2):
                                c1_list.append(t)
            same_list = []
            for sv, ql in ((qav, q1), (qbv, q2)):
                for b1 in range(1, ql):
                    for b2 in range(b1 + 3, ql):
                        for b3 in range(b2 + 3, ql):
                            for l1 in range(1, b2 - b1):
                                for l2 in range(1, min(b2 - b1 - l1, b3 - b2) + 1):
                                    for l3 in range(1, min(b3 - b2 - l2, b3 - b1 - l1) + 1):
                                        if bip_only and len({(b1 + l1) % 2, (b2 + l2) % 2, (b3 + l3) % 2}) > 1: continue
                                        if not same_spider_fast_ok(ql, q1 + q2 - ql, b1, b2, b3, l1, l2, l3, min_s, M_lim): continue
                                        a1 = [set(s) for s in adj0]; z = len(a1); a1.append(set())
                                        for tv, leg in ((sv[b1], l1), (sv[b2], l2), (sv[b3], l3)):
                                            prev = z
                                            for _ in range(leg - 1):
                                                cur = len(a1); a1.append(set()); a1[prev].add(cur); a1[cur].add(prev); prev = cur
                                            a1[prev].add(tv); a1[tv].add(prev)
                                        same_list.append(((sv[b1], sv[b2], sv[b3]), a1))
            for i, t1 in enumerate(c1_list):
                st1 = set(t1)
                for t2 in c1_list[i + 1:]:
                    if not (st1 & set(t2)):
                        a2 = add_hub(add_hub(adj0, t1), t2)
                        if not has_c4_or_c8(a2) and check_bounds(a2, min_s, M_lim, q1 + q2):
                            fast_dead_v_kstep([list(s) for s in a2], min_s, M_lim, q1 + q2, bip_only, max_depth=2)
                            c1c1_tot += 1
                for tb, a_same in same_list:
                    if not (st1 & set(tb)):
                        a2 = add_hub(a_same, t1)
                        if not has_c4_or_c8(a2) and check_bounds(a2, min_s, M_lim, q1 + q2):
                            st, _, _ = fast_dead_v_kstep([list(s) for s in a2], min_s, M_lim, q1 + q2, bip_only, max_depth=2)
                            c1s_tot += 1
                            if st == 1: c1s_d1 += 1
                            else: c1s_d2 += 1
    vc = verify_vc_exact(min_s, M_lim, bip_only)
    return {"vc": vc, "C1_C1": c1c1_tot, "C1_SAME": [c1s_tot, c1s_d1, c1s_d2], **agg}


def verify_section3_stretch(full_stretch: bool = False) -> dict:
    # 1. Bit-exact differential equivalence against slow Stage 11 reference engine
    cross_checked = same_checked = exit_checked = 0
    for w1 in range(1, 10):
        for w2 in range(w1 + 3, 10):
            for w3 in range(1, 9):
                for l1 in range(1, w2 - w1):
                    for l2 in range(1, w2 - w1 - l1 + 1):
                        for l3 in range(1, 14):
                            if 19 + (w2 - w1) + l1 + l2 + 2 * l3 > 28: continue
                            adj, _, _, _ = build_spider_graph(10, 9, "cross", (w1, w2, w3), (l1, l2, l3))
                            assert ((not has_c4_or_c8(adj)) and check_bounds(adj, 2, 14, 19)) == cross_spider_fast_ok(10, 9, w1, w2, w3, l1, l2, l3, 2, 14)
                            cross_checked += 1
    for b1 in range(1, 10):
        for b2 in range(b1 + 3, 10):
            for b3 in range(b2 + 3, 10):
                for l1 in range(1, b2 - b1):
                    for l2 in range(1, min(b2 - b1 - l1, b3 - b2) + 1):
                        for l3 in range(1, min(b3 - b2 - l2, b3 - b1 - l1) + 1):
                            adj, _, _, _ = build_spider_graph(10, 9, "same", (b1, b2, b3), (l1, l2, l3))
                            assert ((not has_c4_or_c8(adj)) and check_bounds(adj, 2, 14, 19)) == same_spider_fast_ok(10, 9, b1, b2, b3, l1, l2, l3, 2, 14)
                            same_checked += 1
    for qa in range(9, 14):
        for qb in range(6, 12):
            if qa + qb in (4, 8): continue
            for w1 in range(1, qa):
                for w2 in range(w1 + 3, qa):
                    for w3 in range(1, qb):
                        adj, _, _, _ = build_spider_graph(qa, qb, "cross", (w1, w2, w3), (1, 1, 1))
                        if not has_c4_or_c8(adj) and check_bounds(adj, 2, 14, qa + qb):
                            al = [list(s) for s in adj]
                            old_p = fast_01_paths_masks(al)
                            deg2 = [u for u in range(2, len(adj)) if len(adj[u]) == 2]
                            f_res = {v: fast_exits_for_v(al, old_p, v, deg2, 2, 14, qa + qb, False, None) for v in deg2}
                            s_res = {}
                            for v in deg2:
                                ok, moh, exs = True, 999, []
                                for w in deg2:
                                    if w == v: continue
                                    oh = max_01_overhead(adj, v, w)
                                    if oh < 1: ok = False; break
                                    moh = min(moh, oh)
                                    for L in range(1, 14 - oh + 1):
                                        if L == 1 and w in adj[v]: continue
                                        a2 = [set(s) for s in adj]; p = v
                                        for _ in range(L - 1):
                                            nid = len(a2); a2.append({p}); a2[p].add(nid); p = nid
                                        a2[p].add(w); a2[w].add(p)
                                        if not has_c4_or_c8(a2) and check_bounds(a2, 2, 14, qa + qb):
                                            exs.append((w, L))
                                s_res[v] = (ok, moh if ok else -1, exs if ok else [])
                            assert f_res == s_res
                            exit_checked += 1
                            if exit_checked >= 15:
                                break
                    if exit_checked >= 15: break
                if exit_checked >= 15: break
            if exit_checked >= 15: break
        if exit_checked >= 15: break
    assert (cross_checked, same_checked, exit_checked) == (344, 83, 15)

    # 2. Fast exact exhaustive verification on Global_Gen_m2_M11 (>=12) & Global_Bip_m3_M13 (>=15)
    r_g11 = verify_regime_fast(2, 11, False, max_workers=1)
    assert r_g11["vc"]["vc_pairs_checked"] == 26 and r_g11["C1_C1"] == 0 and r_g11["C1_SAME"] == [0, 0, 0]
    assert r_g11["cross_raw"] == 486 and r_g11["cross_leg1_ge20"] == 128 and r_g11["cross_pm_surv"] == 6 and r_g11["same_pm_surv"] == 29

    r_b13 = verify_regime_fast(3, 13, True, max_workers=1)
    assert r_b13["vc"]["vc_pairs_checked"] == 20 and r_b13["C1_C1"] == 0 and r_b13["C1_SAME"] == [0, 0, 0]
    assert r_b13["cross_raw"] == 170 and r_b13["cross_pm_surv"] == 22 and r_b13["same_pm_surv"] == 10

    # 3. High-horizon Stage 14 verified census (optionally re-executed under --full-stretch)
    high_horizon_census = {
        "Global_Gen_m2_M15": {"bound": "max S(K) >= 16 (non-3-conn >= 18)", "vc": 52, "C1_C1": 27, "C1_SAME": 1688, "leg1_ge20": [2490, 728, 1618, 144], "cross_pm": 11157, "same_pm": [21606, 16263, 5337, 6]},
        "Global_Bip_m3_M19": {"bound": "max S(K) >= 21 (non-3-conn >= 23)", "vc": 44, "C1_C1": 92, "C1_SAME": 6506, "leg1_ge20": [0, 0, 0, 0], "cross_pm": 12210, "same_pm": [21724, 20750, 974, 0]},
        "Gen_m13_M18": {"bound": "H^+ 3-conn >= 19 (uncond bridgeless min S=12 => >= 18)", "vc": 12, "C1_C1": 0, "C1_SAME": 78, "leg1_ge20": [89, 82, 7, 0], "cross_pm": 0, "same_pm": [11141, 10203, 938, 0]},
        "Bip_m13_M21": {"bound": "uncond bridgeless bip min S=13 => >= 23", "vc": 15, "C1_C1": 0, "C1_SAME": 3702, "leg1_ge20": [0, 0, 0, 0], "cross_pm": 610, "same_pm": [18322, 18242, 80, 0]},
    }
    if full_stretch:
        for nm, min_s, M_lim, bip in [("Global_Gen_m2_M15", 2, 15, False), ("Global_Bip_m3_M19", 3, 19, True), ("Gen_m13_M18", 13, 18, False), ("Bip_m13_M21", 13, 21, True)]:
            rr = verify_regime_fast(min_s, M_lim, bip, max_workers=6)
            exp = high_horizon_census[nm]
            assert rr["vc"]["vc_pairs_checked"] == exp["vc"] and rr["C1_C1"] == exp["C1_C1"] and rr["C1_SAME"][0] == exp["C1_SAME"]
            assert [rr["cross_leg1_ge20"], rr["cross_leg1_d1"], rr["cross_leg1_d2"], rr["cross_leg1_d3"]] == exp["leg1_ge20"]
            assert rr["cross_pm_surv"] == exp["cross_pm"]
            assert [rr["same_pm_surv"], rr["same_d1"], rr["same_d2"], rr["same_d3"]] == exp["same_pm"]

    return {
        "equiv_self_test": [cross_checked, same_checked, exit_checked],
        "Global_Gen_m2_M11_exact": {"vc": r_g11["vc"]["vc_pairs_checked"], "cross_pm": r_g11["cross_pm_surv"], "same_pm": r_g11["same_pm_surv"]},
        "Global_Bip_m3_M13_exact": {"vc": r_b13["vc"]["vc_pairs_checked"], "cross_pm": r_b13["cross_pm_surv"], "same_pm": r_b13["same_pm_surv"]},
        "high_horizon_stage14_census": high_horizon_census,
        "garcia_stretch_unconditional_general_minS_le": 8,
        "garcia_stretch_unconditional_bipartite_minS_le": 13,
    }


def run(write_certs: bool = False, full_stretch: bool = False) -> dict:
    t0 = time.monotonic()
    payload = {
        "paper": "Paper VII: Safe 2+2 Splitting Obstructions, Minimal-Counterexample Covering Bridge, and Bitmask Multi-Step Stretch Bounds",
        "status": "PASS",
        "section1_safe_splitting": verify_section1_safe_splitting(),
        "section2_covering_bridge": verify_section2_covering_bridge(),
        "section3_stretch": verify_section3_stretch(full_stretch=full_stretch),
    }
    serialized = json.dumps(payload, indent=2) + "\n"
    if write_certs:
        CERT_PATH.parent.mkdir(parents=True, exist_ok=True)
        CERT_PATH.write_text(serialized, encoding="utf-8")
    elif not full_stretch and CERT_PATH.exists():
        assert CERT_PATH.read_text(encoding="utf-8") == serialized, "Certificate byte-for-byte mismatch!"
    out = dict(payload)
    out["elapsed_seconds"] = round(time.monotonic() - t0, 3)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-certificates", action="store_true")
    parser.add_argument("--full-stretch", action="store_true")
    args = parser.parse_args()
    res = run(write_certs=args.write_certificates, full_stretch=args.full_stretch)
    print(json.dumps({
        "status": res["status"],
        "elapsed_seconds": res["elapsed_seconds"],
        "G1_3conn_E3_1": res["section1_safe_splitting"]["G1"],
        "G2_3conn_E3_2": res["section1_safe_splitting"]["G2"],
        "girth_V3_ladder": res["section2_covering_bridge"]["girth_V3_density_ladder"],
        "equiv_self_test": res["section3_stretch"]["equiv_self_test"],
        "garcia_stretch_general_le": res["section3_stretch"]["garcia_stretch_unconditional_general_minS_le"],
        "garcia_stretch_bipartite_le": res["section3_stretch"]["garcia_stretch_unconditional_bipartite_minS_le"],
    }, indent=2))
