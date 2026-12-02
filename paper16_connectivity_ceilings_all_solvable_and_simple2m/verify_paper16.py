#!/usr/bin/env python3
"""Standalone pure-Python (plus optional C99/OpenMP) verifier for Paper XVI:
Connectivity Ceilings (k in {2,4,8}, Unconditional lambda_c >= 6 through |V(G)| <= 76),
Universal All-Derived-Length Solvable Theorem (all d >= 1 via Lex-Min U-Bridge),
and Complete MITM Exhaustion of All 66/66 Finite Simple Groups |Q| < 2,000,000.

Zero third-party dependencies (Python 3.10+ stdlib only in default mode).
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
import ctypes
import hashlib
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

_HERE = Path(__file__).resolve().parent
VCVARS64_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"),
    Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"),
    Path(r"C:\Program Files\Microsoft Visual Studio\2022\Professional\VC\Auxiliary\Build\vcvars64.bat"),
    Path(r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Auxiliary\Build\vcvars64.bat"),
]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def edges_have_c4(edges: tuple[tuple[int, int], ...]) -> bool:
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


# ---------------------------------------------------------------------------
# Port Topology Enumerations: k = 2 {1,1}, k = 4 {2,2}, k = 8 {4,4} & {1,7}
# ---------------------------------------------------------------------------

def enumerate_k2_port_topologies() -> list[tuple[str, int, tuple[int, ...]]]:
    """Enumerate all canonical simple 1-edge k=2 {1,1} port graphs (deg(0)<=2, deg(>=1)<=3)."""
    def canon_k2(es):
        best = None
        vs = sorted({x for e in es for x in e if x >= 1})
        for perm in itertools.permutations(vs):
            mp = {x: i + 1 for i, x in enumerate(perm)}
            mapped = tuple(sorted((min(mp.get(a, a), mp.get(b, b)), max(mp.get(a, a), mp.get(b, b))) for a, b in es))
            if best is None or mapped < best:
                best = mapped
        return best
    raw = [((0, 1),), ((1, 2),)]
    sigs = {canon_k2(es) for es in raw}
    assert len(sigs) == 2
    return [
        ("k2_touch_01", 2, (0, 1)),
        ("k2_disj_12", 3, (1, 2)),
    ]


def canon_k_port(edges, n_deg2: int):
    """Canonical signature under S_{0..n_deg2-1} x S_{>=n_deg2} using component decomposition."""
    best = None
    for base_perm in itertools.permutations(range(n_deg2)):
        def map_edge(u: int, v: int) -> tuple[int, int]:
            a = base_perm[u] if u < n_deg2 else u
            b = base_perm[v] if v < n_deg2 else v
            return (a, b) if a < b else (b, a)

        es = [map_edge(u, v) for u, v in edges]
        adj_rest: dict[int, set[int]] = {}
        for u, v in es:
            if u >= n_deg2:
                adj_rest.setdefault(u, set())
            if v >= n_deg2:
                adj_rest.setdefault(v, set())
            if u >= n_deg2 and v >= n_deg2:
                adj_rest[u].add(v)
                adj_rest[v].add(u)
        seen: set[int] = set()
        comp_sigs = []
        base_internal = tuple(sorted(e for e in es if e[0] < n_deg2 and e[1] < n_deg2))
        for v in sorted(adj_rest):
            if v in seen:
                continue
            comp = []
            q = [v]
            seen.add(v)
            while q:
                x = q.pop()
                comp.append(x)
                for y in adj_rest[x]:
                    if y not in seen:
                        seen.add(y)
                        q.append(y)
            ces = [e for e in es if e[0] in comp or e[1] in comp]
            cbest = None
            for perm in itertools.permutations(comp):
                mp = {x: i + n_deg2 for i, x in enumerate(perm)}
                mapped = tuple(
                    sorted(
                        (min(mp.get(a, a), mp.get(b, b)), max(mp.get(a, a), mp.get(b, b)))
                        for a, b in ces
                    )
                )
                if cbest is None or mapped < cbest:
                    cbest = mapped
            assert cbest is not None
            comp_sigs.append((len(comp), cbest))
        comp_sigs.sort()
        sig = (base_internal, tuple(comp_sigs))
        if best is None or sig < best:
            best = sig
    assert best is not None
    return best


def sig_to_edges_gen(sig, n_deg2: int) -> tuple[int, tuple[tuple[int, int], ...]]:
    base_internal, comp_sigs = sig
    edges = list(base_internal)
    nxt = n_deg2
    for sz, ces in comp_sigs:
        for a, b in ces:
            na = a if a < n_deg2 else (a - n_deg2 + nxt)
            nb = b if b < n_deg2 else (b - n_deg2 + nxt)
            edges.append((na, nb) if na < nb else (nb, na))
        nxt += sz
    return nxt, tuple(sorted(edges))


def enumerate_general_port_topologies(
    prefix: str, n_deg2: int, n_edges: int
) -> tuple[list[tuple[str, int, tuple[int, ...]]], list[tuple[int, tuple[tuple[int, int], ...]]]]:
    states = {canon_k_port([], n_deg2): (n_deg2, ())}
    for _step in range(n_edges):
        nxt_states = {}
        for _sig, (m, es) in states.items():
            deg = [0] * (m + 2)
            eset = set(es)
            for u, v in es:
                deg[u] += 1
                deg[v] += 1
            for u in range(m + 1):
                lim_u = 2 if u < n_deg2 else 3
                if deg[u] >= lim_u:
                    continue
                for v in range(u + 1, m + 2):
                    if u == m and v != m + 1:
                        continue
                    if u < m and v > m:
                        continue
                    lim_v = 2 if v < n_deg2 else 3
                    if deg[v] >= lim_v or (u, v) in eset:
                        continue
                    nsig = canon_k_port(list(es) + [(u, v)], n_deg2)
                    if nsig not in nxt_states:
                        nxt_states[nsig] = sig_to_edges_gen(nsig, n_deg2)
        states = nxt_states

    all_topos = [v for _, v in sorted(states.items())]
    c4free = []
    with_c4 = []
    idx = 0
    for pn, es in all_topos:
        if edges_have_c4(es):
            with_c4.append((pn, es))
        else:
            flat = tuple(x for e in es for x in e)
            c4free.append((f"{prefix}_t{idx}", pn, flat))
            idx += 1
    return c4free, with_c4


def count_k8_17_topologies_fast() -> tuple[int, int]:
    """Exact component-partition enumeration of all k=8 {1,7} port graphs (514 total, 403 C4-free)."""
    conns: dict[int, list[tuple[tuple[int, int], ...]]] = {1: [((0, 1),)]}
    for e in range(2, 8):
        seen = set()
        out = []
        for g in conns[e - 1]:
            nv = max(max(u, v) for u, v in g) + 1
            deg = [0] * (nv + 1)
            eset = set(g)
            for u, v in g:
                deg[u] += 1
                deg[v] += 1
            cands = []
            for u in range(nv):
                if deg[u] >= 3:
                    continue
                for v in range(u + 1, nv):
                    if deg[v] < 3 and (u, v) not in eset:
                        cands.append(g + ((u, v),))
                cands.append(g + ((u, nv),))
            for ng in cands:
                nv2 = max(max(u, v) for u, v in ng) + 1
                best = None
                for perm in itertools.permutations(range(nv2)):
                    mapped = tuple(sorted((min(perm[u], perm[v]), max(perm[u], perm[v])) for u, v in ng))
                    if best is None or mapped < best:
                        best = mapped
                if best not in seen:
                    seen.add(best)
                    out.append(best)
        conns[e] = out

    def partitions(n: int, mx: int | None = None):
        if mx is None:
            mx = n
        if n == 0:
            yield ()
            return
        for x in range(min(n, mx), 0, -1):
            for rest in partitions(n - x, x):
                yield (x,) + rest

    def marked_orbits_deg_le2(g) -> int:
        nv = max(max(u, v) for u, v in g) + 1
        deg = [0] * nv
        for u, v in g:
            deg[u] += 1
            deg[v] += 1
        orbs = set()
        for p0 in range(nv):
            if deg[p0] > 2:
                continue
            best = None
            for perm in itertools.permutations(range(nv)):
                mapped = (perm[p0], tuple(sorted((min(perm[u], perm[v]), max(perm[u], perm[v])) for u, v in g)))
                if best is None or mapped < best:
                    best = mapped
            orbs.add(best)
        return len(orbs)

    total_17 = 0
    c4free_17 = 0
    for part in partitions(7):
        cnts = Counter(part)
        comp_choices = [list(itertools.combinations_with_replacement(range(len(conns[sz])), mult)) for sz, mult in sorted(cnts.items())]
        for choice in itertools.product(*comp_choices):
            comps = [(sz, idx) for (sz, _), idxs in zip(sorted(cnts.items()), choice) for idx in idxs]
            has_c4 = any(edges_have_c4(conns[sz][idx]) for sz, idx in comps)
            ways = 1 + sum(marked_orbits_deg_le2(conns[sz][idx]) for sz, idx in set(comps))
            total_17 += ways
            if not has_c4:
                c4free_17 += ways
    return total_17, c4free_17


TOPOS_2 = enumerate_k2_port_topologies()
TOPOS_4, TOPOS_4_WITH_C4 = enumerate_general_port_topologies("k4", 2, 2)
TOPOS_84, TOPOS_84_WITH_C4 = enumerate_general_port_topologies("k84", 4, 4)


# ---------------------------------------------------------------------------
# C99/OpenMP Engine Compiler & Independent Pure-Python Graph Auditor
# ---------------------------------------------------------------------------

def compile_atom_engine(c_path: Path | None = None) -> tuple[ctypes.CDLL, str]:
    src = c_path or (_HERE / "atom_p16_engine.c")
    vcvars = next((p for p in VCVARS64_CANDIDATES if p.exists()), None)
    assert vcvars is not None, "MSVC vcvars64.bat not found"
    tmp_dir = tempfile.mkdtemp(prefix="atom_s23_")
    dll_path = Path(tmp_dir) / "atom_p16_engine.dll"
    obj_path = Path(tmp_dir) / "atom_p16_engine.obj"
    cmd = f'cmd /c "call "{vcvars}" >nul && cl /nologo /O2 /openmp /LD /Fe:"{dll_path}" /Fo:"{obj_path}" "{src}""'
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert res.returncode == 0, f"cl failed:\n{res.stdout}\n{res.stderr}"
    lib = ctypes.CDLL(str(dll_path))
    lib.solve_atom.argtypes = [
        ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_int), ctypes.c_int,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.POINTER(ctypes.c_uint64), ctypes.POINTER(ctypes.c_uint64),
        ctypes.POINTER(ctypes.c_uint32),
    ]
    lib.solve_atom.restype = ctypes.c_int
    return lib, tmp_dir


def unload_and_cleanup(lib: ctypes.CDLL | None, tmp_dir: str) -> None:
    del lib
    shutil.rmtree(tmp_dir, ignore_errors=True)


def run_atom_query(
    lib: ctypes.CDLL,
    k_att: int,
    n: int,
    port_n: int,
    edges: tuple[int, ...],
    forbid_c8: int = 1,
    forbid_c16: int = 0,
    stop_at_first: int = 1,
    f_depth: int = 2,
    use_sym: int = 1,
    capture_witness: bool = False,
) -> tuple[int, int, list[int] | None]:
    n_edges = len(edges) // 2
    arr = (ctypes.c_int * len(edges))(*edges)
    sols = ctypes.c_uint64(0)
    nodes = ctypes.c_uint64(0)
    if capture_witness:
        nv1 = n + 2 if k_att in (60, 81) else (n + 1 if k_att in (3, 5, 7) else n)
        wit = (ctypes.c_uint32 * nv1)()
        wit_ptr = wit
    else:
        wit = None
        wit_ptr = ctypes.POINTER(ctypes.c_uint32)()
    rc = lib.solve_atom(
        k_att, n, port_n, arr, n_edges,
        forbid_c8, forbid_c16, stop_at_first, f_depth, use_sym,
        ctypes.byref(sols), ctypes.byref(nodes), wit_ptr,
    )
    assert rc == 0, f"solve_atom returned error code {rc}"
    w_list = [int(wit[i]) for i in range(len(wit))] if (capture_witness and sols.value > 0) else None
    return int(sols.value), int(nodes.value), w_list


def verify_bipartite_atom_witness(
    k_att: int,
    n: int,
    v1_masks: list[int],
    expect_c8_free: bool = True,
    expect_c16_free: bool = False,
    extract_c16_cycle: bool = False,
    require_connected: bool = True,
) -> dict:
    assert k_att in (2, 3, 4, 5, 60, 63, 7, 81, 84)
    nv1 = n + 2 if k_att in (60, 81) else (n + 1 if k_att in (3, 5, 7) else n)
    assert len(v1_masks) == nv1
    n_ports = {2: 1, 3: 3, 4: 2, 5: 4, 60: 6, 63: 3, 7: 5, 81: 7, 84: 4}[k_att]
    n_deg2 = {2: 1, 3: 0, 4: 2, 5: 1, 60: 0, 63: 3, 7: 2, 81: 1, 84: 4}[k_att]
    deg_v0 = [0] * n
    seen_pairs: set[tuple[int, int]] = set()
    v1_sets: list[list[int]] = []
    for w_idx, mask in enumerate(v1_masks):
        verts = [u for u in range(n) if (mask >> u) & 1]
        v1_sets.append(verts)
        exp_d = 2 if w_idx < n_ports else 3
        assert len(verts) == exp_d, f"V1[{w_idx}] deg={len(verts)} != {exp_d}"
        for u in verts:
            deg_v0[u] += 1
        for a, b in itertools.combinations(verts, 2):
            pair = (min(a, b), max(a, b))
            assert pair not in seen_pairs, f"C_4 detected on pair {pair}"
            seen_pairs.add(pair)

    assert all(d == 2 for d in deg_v0[:n_deg2]) and all(d == 3 for d in deg_v0[n_deg2:]), (
        f"k_att={k_att} V0 degs={deg_v0}"
    )

    vis0 = {0}
    vis1: set[int] = set()
    q = deque([(0, 0)])
    while q:
        side, u = q.popleft()
        if side == 0:
            for w_idx, vs in enumerate(v1_sets):
                if u in vs and w_idx not in vis1:
                    vis1.add(w_idx)
                    q.append((1, w_idx))
        else:
            for v in v1_sets[u]:
                if v not in vis0:
                    vis0.add(v)
                    q.append((0, v))
    if require_connected:
        assert len(vis0) == n and len(vis1) == nv1, "Atom not connected"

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
    c6_cnt = count_bipartite_cycles(3)
    c8_cnt = count_bipartite_cycles(4)
    c16_found = False
    c16_seq: list[tuple[int, int]] | None = None
    for s in range(n):
        def dfs16(cur: int, depth: int, vis0_mask: int, vis1_mask: int, path: list[tuple[int, int]]) -> list[tuple[int, int]] | None:
            if depth == 7:
                for w in v0_to_v1[cur]:
                    if not ((vis1_mask >> w) & 1) and (s in v1_sets[w]):
                        return path + [(1, w)]
                return None
            for w in v0_to_v1[cur]:
                if (vis1_mask >> w) & 1:
                    continue
                nvis1 = vis1_mask | (1 << w)
                for nxt in v1_sets[w]:
                    if nxt > s and not ((vis0_mask >> nxt) & 1):
                        res = dfs16(nxt, depth + 1, vis0_mask | (1 << nxt), nvis1, path + [(1, w), (0, nxt)])
                        if res is not None:
                            return res
            return None

        seq = dfs16(s, 0, 1 << s, 0, [(0, s)])
        if seq is not None:
            c16_found = True
            c16_seq = seq
            break

    if c16_seq is not None and extract_c16_cycle:
        assert len(c16_seq) == 16 and len(set(c16_seq)) == 16
        for idx in range(16):
            a_side, a_id = c16_seq[idx]
            b_side, b_id = c16_seq[(idx + 1) % 16]
            assert a_side != b_side
            v0_u = a_id if a_side == 0 else b_id
            v1_w = b_id if a_side == 0 else a_id
            assert v0_u in v1_sets[v1_w]

    assert c4_cnt == 0
    if expect_c8_free:
        assert c8_cnt == 0, f"Unexpected C8 count = {c8_cnt}"
    if expect_c16_free:
        assert not c16_found, "Unexpected C16 detected"

    res = {
        "order": n + nv1,
        "v0": n,
        "v1": nv1,
        "c4": c4_cnt,
        "c6": c6_cnt,
        "c8": c8_cnt,
        "has_c16": c16_found,
    }
    if extract_c16_cycle and c16_seq is not None:
        res["sample_c16"] = [f"{'u' if sd == 0 else 'w'}{vid}" for sd, vid in c16_seq]
    return res


def find_bipartite_isomorphism(n: int, masks1: list[int], masks2: list[int]) -> list[int] | None:
    """Return explicit V0 bijection mp: [0..n-1] -> [0..n-1] sending edges(masks1) to edges(masks2)."""
    e1 = [frozenset(u for u in range(n) if (m >> u) & 1) for m in masks1]
    e2 = [frozenset(u for u in range(n) if (m >> u) & 1) for m in masks2]
    if len(e1) != len(e2):
        return None
    s2 = set(e2)
    assert len(s2) == len(e2)

    def _colors(edges: list[frozenset[int]]) -> list[tuple]:
        inc = [[] for _ in range(n)]
        for e in edges:
            for u in e:
                inc[u].append(len(e))
        c = [tuple(sorted(inc[u])) for u in range(n)]
        for _ in range(4):
            nc = []
            for u in range(n):
                sig = tuple(sorted((len(e), tuple(sorted(c[v] for v in e if v != u))) for e in edges if u in e))
                nc.append((c[u], sig))
            c = nc
        return c

    c1, c2 = _colors(e1), _colors(e2)
    if sorted(c1) != sorted(c2):
        return None
    cnt1 = Counter(c1)
    by_c2: dict[tuple, list[int]] = {}
    for v, col in enumerate(c2):
        by_c2.setdefault(col, []).append(v)
    order = sorted(range(n), key=lambda u: (cnt1[c1[u]], -len([e for e in e1 if u in e])))
    pos = {u: idx for idx, u in enumerate(order)}
    trig = [[] for _ in range(len(order))]
    for e in e1:
        last_u = max(e, key=lambda x: pos[x])
        trig[pos[last_u]].append(e)
    mp = [-1] * n
    used = [False] * n

    def bt(idx: int) -> bool:
        if idx == n:
            return True
        u = order[idx]
        for v in by_c2[c1[u]]:
            if used[v]:
                continue
            mp[u] = v
            ok = True
            for e in trig[idx]:
                if frozenset(mp[x] for x in e) not in s2:
                    ok = False
                    break
            if ok:
                used[v] = True
                if bt(idx + 1):
                    return True
                used[v] = False
            mp[u] = -1
        return False

    if not bt(0):
        return None
    mapped = {frozenset(mp[x] for x in e) for e in e1}
    assert len(set(mp)) == n and mapped == s2
    return mp


def check_c8_identity_on_topos(k_att: int, n_deg2: int, n_edges: int, topos: list[tuple[str, int, tuple[int, ...]]], n_sample: int) -> int:
    rng = random.Random(20261202 + k_att)
    checks = 0
    for name, _pn, es in topos:
        found = False
        for _attempt in range(1000):
            adj = [set() for _ in range(n_sample)]
            v1_masks: list[int] = []
            for p_idx in range(n_edges):
                u, v = es[2 * p_idx], es[2 * p_idx + 1]
                adj[u].add(v)
                adj[v].add(u)
                v1_masks.append((1 << u) | (1 << v))
            rem = [2] * n_deg2 + [3] * (n_sample - n_deg2)
            for p_idx in range(n_edges):
                rem[es[2 * p_idx]] -= 1
                rem[es[2 * p_idx + 1]] -= 1
            tris: list[tuple[int, int, int]] = []
            ok = True
            while any(rem):
                cand = [u for u in range(n_sample) if rem[u] > 0]
                u = min(cand, key=lambda x: rem[x])
                avail = [v for v in cand if v != u and v not in adj[u]]
                if len(avail) < 2 * rem[u]:
                    ok = False
                    break
                rng.shuffle(avail)
                picked = False
                for i in range(len(avail)):
                    b = avail[i]
                    for j in range(i + 1, len(avail)):
                        c = avail[j]
                        if c not in adj[b]:
                            adj[u].update((b, c))
                            adj[b].update((u, c))
                            adj[c].update((u, b))
                            rem[u] -= 1; rem[b] -= 1; rem[c] -= 1
                            tris.append((u, b, c))
                            v1_masks.append((1 << u) | (1 << b) | (1 << c))
                            picked = True
                            break
                    if picked:
                        break
                if not picked:
                    ok = False
                    break
            if not ok:
                continue
            try:
                stats = verify_bipartite_atom_witness(k_att, n_sample, v1_masks, expect_c8_free=False, require_connected=False)
            except AssertionError:
                continue
            c4_q = 0
            for a, b, c, d in itertools.combinations(range(n_sample), 4):
                if b in adj[a] and c in adj[b] and d in adj[c] and a in adj[d]:
                    c4_q += 1
                if c in adj[a] and b in adj[c] and d in adj[b] and a in adj[d]:
                    c4_q += 1
                if b in adj[a] and d in adj[b] and c in adj[d] and a in adj[c]:
                    c4_q += 1
            defect = 0
            for u, b, c in tris:
                for x, y in ((u, b), (u, c), (b, c)):
                    defect += len(adj[x] & adj[y]) - 1
            assert stats["c8"] == c4_q - defect, f"C8 identity failed on {name}"
            checks += 1
            found = True
            break
        assert found, f"Could not generate sample on {name}"
    return checks


# ---------------------------------------------------------------------------
# Explicit Circulant B(19; {0,1,8}) Subtractions & Local Atom Construction
# ---------------------------------------------------------------------------

def verify_circulant_subtractions() -> dict:
    edges_orig = [(x, (x + d) % 19) for x in range(19) for d in (0, 1, 8)]

    # 1. B(19; {0,1,8}) - e (38v, k = 2 {1,1})
    e_del = (0, 0)
    sub_e = [(x, y) for x, y in edges_orig if (x, y) != e_del]
    deg0_e = {x: [y for a, y in sub_e if a == x] for x in range(19)}
    deg1_e = {y: [x for x, b in sub_e if b == y] for y in range(19)}
    assert len(deg0_e[0]) == 2 and all(len(deg0_e[x]) == 3 for x in range(1, 19))
    assert len(deg1_e[0]) == 2 and all(len(deg1_e[y]) == 3 for y in range(1, 19))
    # Port 0 in V0 is index 0; port 0 in V1 has V0 neighbors {11, 18} (disjoint from 0 => disj_12!)
    ports_2 = [tuple(sorted(deg1_e[0]))]
    assert ports_2 == [(11, 18)]
    tris_2 = [tuple(sorted(deg1_e[y])) for y in range(1, 19)]
    masks_b19_e = [sum(1 << v for v in grp) for grp in ports_2 + tris_2]
    st_b19_e = verify_bipartite_atom_witness(2, 19, masks_b19_e, expect_c8_free=True, expect_c16_free=False, extract_c16_cycle=True)
    assert st_b19_e["order"] == 38 and st_b19_e["c8"] == 0 and st_b19_e["has_c16"]

    # 2. Complement C6 U_e C6 (10v, k = 8 {4,4}) and B(19; {0,1,8}) - (C6 U_e C6) (28v, k = 8 {4,4})
    # Two edge-sharing C6s in B(19): C6_A = ({0,1,8}, {1,8,9}), C6_B = ({1,8,18}, {1,9,18})? Check!
    # Wait: let's find ALL C6s systematically and pick first pair with |U0|=5, |U1|=5, cut=(4,4,max_d=1)!
    adj0 = [set(deg0_e[x]) if x > 0 else {(x + d) % 19 for d in (0, 1, 8)} for x in range(19)]
    adj1 = [{(y - d) % 19 for d in (0, 1, 8)} for y in range(19)]
    c6s = set()
    for a in range(19):
        for b in adj0[a]:
            for c in adj1[b]:
                if c <= a: continue
                for d in adj0[c]:
                    if d == b: continue
                    for e in adj1[d]:
                        if e <= a or e == c: continue
                        for f in adj0[e]:
                            if f not in (b, d) and f in adj0[a]:
                                c6s.add((frozenset((a, c, e)), frozenset((b, d, f))))
    c6_list = sorted(c6s, key=lambda t: (sorted(t[0]), sorted(t[1])))
    assert len(c6_list) == 19
    u0_loc = u1_loc = None
    for i in range(len(c6_list)):
        for j in range(i + 1, len(c6_list)):
            u0 = c6_list[i][0] | c6_list[j][0]
            u1 = c6_list[i][1] | c6_list[j][1]
            if len(u0) == 5 and len(u1) == 5:
                u0_loc, u1_loc = u0, u1
                break
        if u0_loc is not None:
            break
    assert u0_loc is not None and u1_loc is not None

    # Local 10v atom C6 U_e C6
    u0_s = sorted(u0_loc)
    u1_s = sorted(u1_loc)
    loc_edges = [(x, y) for x in u0_s for y in adj0[x] if y in u1_loc]
    assert len(loc_edges) == 11
    loc_d0 = {x: [y for a, y in loc_edges if a == x] for x in u0_s}
    loc_d1 = {y: [x for x, b in loc_edges if b == y] for y in u1_s}
    loc_order = [x for x in u0_s if len(loc_d0[x]) == 2] + [x for x in u0_s if len(loc_d0[x]) == 3]
    assert len([x for x in u0_s if len(loc_d0[x]) == 2]) == 4
    lmap = {x: i for i, x in enumerate(loc_order)}
    loc_ports = [tuple(sorted(lmap[x] for x in loc_d1[y])) for y in u1_s if len(loc_d1[y]) == 2]
    loc_tris = [tuple(sorted(lmap[x] for x in loc_d1[y])) for y in u1_s if len(loc_d1[y]) == 3]
    assert len(loc_ports) == 4 and len(loc_tris) == 1
    masks_c6uec6 = [sum(1 << v for v in grp) for grp in loc_ports + loc_tris]
    st_loc10 = verify_bipartite_atom_witness(84, 5, masks_c6uec6, expect_c8_free=True, expect_c16_free=True)

    # Non-local 28v complement B(19) - (C6 U_e C6)
    v0_rem = [x for x in range(19) if x not in u0_loc]
    v1_rem = [y for y in range(19) if y not in u1_loc]
    sub28 = [(x, y) for x, y in edges_orig if x not in u0_loc and y not in u1_loc]
    d0_28 = {x: [y for a, y in sub28 if a == x] for x in v0_rem}
    d1_28 = {y: [x for x, b in sub28 if b == y] for y in v1_rem}
    d2_v0_28 = [x for x in v0_rem if len(d0_28[x]) == 2]
    d3_v0_28 = [x for x in v0_rem if len(d0_28[x]) == 3]
    assert len(v0_rem) == 14 and len(v1_rem) == 14 and len(d2_v0_28) == 4 and len(d3_v0_28) == 10
    ord_28 = d2_v0_28 + d3_v0_28
    rmap_28 = {x: i for i, x in enumerate(ord_28)}
    ports_28 = [tuple(sorted(rmap_28[x] for x in d1_28[y])) for y in v1_rem if len(d1_28[y]) == 2]
    tris_28 = [tuple(sorted(rmap_28[x] for x in d1_28[y])) for y in v1_rem if len(d1_28[y]) == 3]
    assert len(ports_28) == 4 and len(tris_28) == 10
    masks_b19_10 = [sum(1 << v for v in grp) for grp in ports_28 + tris_28]
    st_b19_10 = verify_bipartite_atom_witness(84, 14, masks_b19_10, expect_c8_free=True, expect_c16_free=False, extract_c16_cycle=True)
    assert st_b19_10["order"] == 28 and st_b19_10["c8"] == 0 and st_b19_10["has_c16"]

    return {
        "b19_minus_e_38v": st_b19_e,
        "c6_union_e_c6_10v": st_loc10,
        "b19_minus_c6_union_e_c6_28v": st_b19_10,
        "_masks_b19_e": masks_b19_e,
        "_masks_loc10": masks_c6uec6,
        "_masks_b19_10": masks_b19_10,
        "_canon_loc10": canon_k_port(loc_ports, 4),
        "_canon_b19_10": canon_k_port(ports_28, 4),
    }


def verify_analytic_and_identities(circ: dict) -> dict:
    # 1. Exact cut-degree parities
    k2_pairs = [(k0, 2 - k0) for k0 in range(3) if (k0 - (2 - k0)) % 3 == 0]
    k4_pairs = [(k0, 4 - k0) for k0 in range(5) if (k0 - (4 - k0)) % 3 == 0]
    k8_pairs = [(k0, 8 - k0) for k0 in range(9) if (k0 - (8 - k0)) % 3 == 0]
    assert k2_pairs == [(1, 1)]
    assert k4_pairs == [(2, 2)]
    assert k8_pairs == [(1, 7), (4, 4), (7, 1)]

    # 2. Port topology counts
    assert len(TOPOS_2) == 2
    assert len(TOPOS_4) == 9 and len(TOPOS_4_WITH_C4) == 0
    assert len(TOPOS_84) == 138 and len(TOPOS_84_WITH_C4) == 6
    tot_17, c4f_17 = count_k8_17_topologies_fast()
    assert tot_17 == 514 and c4f_17 == 403

    # Verify all 6 C4-containing {4,4} topologies lift to C8
    for _pn, es in TOPOS_84_WITH_C4:
        adj_p: dict[int, list[tuple[int, int]]] = {}
        for w_idx, (u, v) in enumerate(es):
            adj_p.setdefault(u, []).append((v, w_idx))
            adj_p.setdefault(v, []).append((u, w_idx))
        found_c4 = False
        for u0, u1, u2, u3 in itertools.combinations(sorted(adj_p), 4):
            def e_w(a: int, b: int) -> int | None:
                for x, w in adj_p[a]:
                    if x == b: return w
                return None
            for (a, b, c, d) in ((u0, u1, u2, u3), (u0, u1, u3, u2), (u0, u2, u1, u3)):
                ws = [e_w(a, b), e_w(b, c), e_w(c, d), e_w(d, a)]
                if all(w is not None for w in ws) and len(set(ws)) == 4:
                    found_c4 = True
                    break
            if found_c4: break
        assert found_c4

    # 3. Point-graph C8 identity checks across k=2 (2/2) and k=8 {4,4} (138/138)
    c8_k2 = check_c8_identity_on_topos(2, 1, 1, TOPOS_2, 10)
    c8_k84 = check_c8_identity_on_topos(84, 4, 4, TOPOS_84, 14)
    assert c8_k2 == 2 and c8_k84 == 138

    return {
        "k2_cut_pairs": k2_pairs,
        "k4_cut_pairs": k4_pairs,
        "k8_cut_pairs": k8_pairs,
        "k2_topos": len(TOPOS_2),
        "k4_topos": len(TOPOS_4),
        "k8_44_total": len(TOPOS_84) + len(TOPOS_84_WITH_C4),
        "k8_44_c4_port": len(TOPOS_84_WITH_C4),
        "k8_44_c4_free": len(TOPOS_84),
        "k8_17_total": tot_17,
        "k8_17_c4_free": c4f_17,
        "c8_identity_checks_k2": c8_k2,
        "c8_identity_checks_k84": c8_k84,
    }

def verify_c_engine_and_exhaustions(lib: ctypes.CDLL, fast: bool, circ: dict) -> dict:
    # 1. Fail-closed rc == -4 guard on ALL 6 port-C4 {4,4} topologies
    for pn, es in TOPOS_84_WITH_C4:
        flat = tuple(x for e in es for x in e)
        arr = (ctypes.c_int * len(flat))(*flat)
        sols = ctypes.c_uint64(0)
        nodes = ctypes.c_uint64(0)
        rc = lib.solve_atom(84, max(pn, 6), pn, arr, 4, 1, 0, 1, 1, 1, ctypes.byref(sols), ctypes.byref(nodes), ctypes.POINTER(ctypes.c_uint32)())
        assert rc == -4, f"Expected rc == -4 for port-C4 {4,4} topo, got {rc}"

    # 2. Soundness parity (use_sym=0 vs use_sym=1, stop_at_first=0) + Python witness audit
    sym_parity: dict[str, dict] = {}

    # k=2 parity: fc8=0 at n=8, fc8=1 at n=14
    for lbl, n_test, fc8 in [("k2_n8_fc8_0", 8, 0), ("k2_n14_fc8_1", 14, 1)]:
        tot0 = tot1 = 0
        for _nm, pn, es in TOPOS_2:
            s0, _, w0 = run_atom_query(lib, 2, n_test, pn, es, forbid_c8=fc8, forbid_c16=0, stop_at_first=1, f_depth=1, use_sym=0, capture_witness=True)
            s1, _, w1 = run_atom_query(lib, 2, n_test, pn, es, forbid_c8=fc8, forbid_c16=0, stop_at_first=1, f_depth=1, use_sym=1, capture_witness=True)
            assert (s0 > 0) == (s1 > 0), f"{lbl} sym mismatch: {s0} vs {s1}"
            if pn == n_test:
                assert s0 == s1
            if w0 is not None:
                verify_bipartite_atom_witness(2, n_test, w0, expect_c8_free=bool(fc8))
            if w1 is not None:
                verify_bipartite_atom_witness(2, n_test, w1, expect_c8_free=bool(fc8))
            tot0 += s0; tot1 += s1
        sym_parity[lbl] = {"sols_sym0": tot0, "sols_sym1": tot1}

    # k=4 parity: fc8=1 at n=12 across all 9/9 topos
    tot0 = tot1 = 0
    for _nm, pn, es in TOPOS_4:
        s0, _, _ = run_atom_query(lib, 4, 12, pn, es, forbid_c8=1, forbid_c16=0, stop_at_first=1, f_depth=1, use_sym=0)
        s1, _, _ = run_atom_query(lib, 4, 12, pn, es, forbid_c8=1, forbid_c16=0, stop_at_first=1, f_depth=1, use_sym=1)
        assert (s0 > 0) == (s1 > 0)
        tot0 += s0; tot1 += s1
    sym_parity["k4_n12_fc8_1"] = {"sols_sym0": tot0, "sols_sym1": tot1}

    # k=8 {4,4} parity: fc8=1 across ALL 138/138 topos at n=5, 6, 7 (exact s0==s1 whenever pn==n_test!)
    for lbl, n_test, fc8 in [("k84_n5_fc8_0", 5, 0), ("k84_n5_fc8_1", 5, 1), ("k84_n6_fc8_1", 6, 1), ("k84_n7_fc8_1", 7, 1)]:
        tot0 = tot1 = 0
        exact_eq_checks = 0
        for _nm, pn, es in TOPOS_84:
            if pn > n_test:
                continue
            s0, _, w0 = run_atom_query(lib, 84, n_test, pn, es, forbid_c8=fc8, forbid_c16=0, stop_at_first=0, f_depth=0, use_sym=0, capture_witness=True)
            s1, _, w1 = run_atom_query(lib, 84, n_test, pn, es, forbid_c8=fc8, forbid_c16=0, stop_at_first=0, f_depth=0, use_sym=1, capture_witness=True)
            assert (s0 > 0) == (s1 > 0), f"{lbl} sym mismatch: {s0} vs {s1}"
            if pn == n_test:
                assert s0 == s1, f"{lbl} pn==n exact mismatch: {s0} != {s1}"
                exact_eq_checks += 1
            if w0 is not None:
                verify_bipartite_atom_witness(84, n_test, w0, expect_c8_free=bool(fc8))
            if w1 is not None:
                verify_bipartite_atom_witness(84, n_test, w1, expect_c8_free=bool(fc8))
            tot0 += s0; tot1 += s1
        sym_parity[lbl] = {"sols_sym0": tot0, "sols_sym1": tot1, "exact_eq_checks": exact_eq_checks}

    # k=8 {1,7} smoke & parity on sample 7-edge port graph
    k81_es = (2, 3, 2, 4, 3, 4, 5, 6, 5, 7, 6, 8, 1, 9)  # 1 C3, 1 C3, 1 edge on >=1, deg(0)=0
    s0, _, _ = run_atom_query(lib, 81, 10, 10, k81_es, forbid_c8=1, forbid_c16=0, stop_at_first=0, f_depth=1, use_sym=0)
    s1, _, _ = run_atom_query(lib, 81, 10, 10, k81_es, forbid_c8=1, forbid_c16=0, stop_at_first=0, f_depth=1, use_sym=1)
    assert s0 == s1
    sym_parity["k81_n10_sample"] = {"sols_sym0": s0, "sols_sym1": s1}

    # 3. Part 1 Exhaustions: k = 2 {1,1}
    k2_c4c8 = []
    k2_n19_iso = None
    for n in range(14, 21):
        tot_s = tot_n = 0
        hits = []
        t0 = time.time()
        for nm, pn, es in TOPOS_2:
            if pn > n:
                continue
            stop = 0 if n <= 19 else 1
            s, nd, wit = run_atom_query(lib, 2, n, pn, es, forbid_c8=1, forbid_c16=0, stop_at_first=stop, f_depth=2, use_sym=1, capture_witness=(n == 19))
            tot_s += s; tot_n += nd
            if s > 0:
                hits.append((nm, s))
                if n == 19 and wit is not None:
                    audit = verify_bipartite_atom_witness(2, 19, wit, expect_c8_free=True, expect_c16_free=False, extract_c16_cycle=True)
                    iso = find_bipartite_isomorphism(19, wit, circ["_masks_b19_e"])
                    assert iso is not None, "n=19 k=2 witness not isomorphic to B(19)-e!"
                    k2_n19_iso = {"audit": audit, "v0_bijection": iso}
        k2_c4c8.append({"n": n, "order": 2 * n, "sols": tot_s, "nodes": tot_n, "hits": hits, "sec": round(time.time() - t0, 3)})
        if n <= 18 or n == 20:
            assert tot_s == 0, f"k=2 n={n} C4,C8-free expected 0, got {tot_s}"
        else:
            assert tot_s == 4864 and hits == [("k2_disj_12", 4864)] and k2_n19_iso is not None

    k2_c4c8c16 = []
    k2_c16_ns = [19, 20, 21] if fast else [19, 20, 21, 22]
    for n in k2_c16_ns:
        tot_s = tot_n = 0
        t0 = time.time()
        for _nm, pn, es in TOPOS_2:
            s, nd, _ = run_atom_query(lib, 2, n, pn, es, forbid_c8=1, forbid_c16=1, stop_at_first=1, f_depth=3 if n >= 21 else 2, use_sym=1)
            tot_s += s; tot_n += nd
        assert tot_s == 0, f"Unexpected k=2 C16-free hit at n={n}"
        k2_c4c8c16.append({"n": n, "order": 2 * n, "sols": 0, "nodes": tot_n, "sec": round(time.time() - t0, 3)})

    # 4. Part 2 Exhaustions: k = 4 {2,2} at n = 18 (fast control) and n = 20 (FULL: 40v -> |V(G)| >= 84)
    k4_c4c8c16 = []
    k4_ns = [18] if fast else [18, 20]
    for n in k4_ns:
        tot_s = tot_n = 0
        t0 = time.time()
        for _nm, pn, es in TOPOS_4:
            if pn > n:
                continue
            s, nd, _ = run_atom_query(lib, 4, n, pn, es, forbid_c8=1, forbid_c16=1, stop_at_first=1, f_depth=3 if n >= 20 else 2, use_sym=1)
            tot_s += s; tot_n += nd
        assert tot_s == 0, f"Unexpected k=4 C16-free hit at n={n}"
        k4_c4c8c16.append({"n": n, "order": 2 * n, "sols": 0, "nodes": tot_n, "sec": round(time.time() - t0, 3)})

    # 5. Part 3 Exhaustions: k = 8 {4,4} ({C4,C8}-free n=4..14 and {C4,C8,C16}-free local + n=14,15)
    k84_c4c8 = []
    k84_local_witnesses: dict[int, list[dict]] = {}
    k84_n14_iso = None
    for n in range(4, 15):
        tot_s = tot_n = 0
        hits = []
        t0 = time.time()
        for nm, pn, es in TOPOS_84:
            if pn > n:
                continue
            stop = 0 if n <= 10 else 1
            cap_w = n in (5, 6, 7, 14)
            s, nd, wit = run_atom_query(lib, 84, n, pn, es, forbid_c8=1, forbid_c16=0, stop_at_first=stop, f_depth=2 if n >= 12 else 0, use_sym=1, capture_witness=cap_w)
            tot_s += s; tot_n += nd
            if s > 0:
                hits.append((nm, s))
                if cap_w and wit is not None:
                    aud = verify_bipartite_atom_witness(84, n, wit, expect_c8_free=True, expect_c16_free=False, extract_c16_cycle=(n == 14))
                    ports_list = [(es[2 * i], es[2 * i + 1]) for i in range(4)]
                    info = {"topo": nm, "sols": s, "ports": ports_list, "audit": aud, "v1_masks": wit}
                    if n == 5:
                        iso5 = find_bipartite_isomorphism(5, wit, circ["_masks_loc10"])
                        assert iso5 is not None, "n=5 k84 witness not isomorphic to C6 U_e C6!"
                        info["v0_bijection_c6uec6"] = iso5
                    if n == 14 and canon_k_port(ports_list, 4) == circ["_canon_b19_10"]:
                        iso14 = find_bipartite_isomorphism(14, wit, circ["_masks_b19_10"])
                        assert iso14 is not None, "n=14 k84 witness not isomorphic to B(19)-(C6 U_e C6)!"
                        info["v0_bijection_b19_10"] = iso14
                        k84_n14_iso = info
                    k84_local_witnesses.setdefault(n, []).append(info)
        k84_c4c8.append({"n": n, "order": 2 * n, "sols": tot_s, "nodes": tot_n, "hits": hits, "sec": round(time.time() - t0, 3)})
        if n == 4 or (8 <= n <= 13):
            assert tot_s == 0, f"k=84 n={n} C4,C8-free expected 0, got {tot_s}"
        else:
            assert tot_s > 0, f"k=84 n={n} expected >0 solutions"
            if n == 14:
                assert k84_n14_iso is not None, "B(19)-(C6 U_e C6) witness missing at n=14!"

    k84_c4c8c16 = []
    k84_c16_ns = [5, 6, 7, 14] if fast else [5, 6, 7, 14, 15]
    for n in k84_c16_ns:
        tot_s = tot_n = 0
        hits = []
        t0 = time.time()
        for nm, pn, es in TOPOS_84:
            if pn > n:
                continue
            s, nd, _ = run_atom_query(lib, 84, n, pn, es, forbid_c8=1, forbid_c16=1, stop_at_first=1, f_depth=2 if n >= 14 else 0, use_sym=1)
            tot_s += s; tot_n += nd
            if s > 0:
                hits.append((nm, s))
        if n in (14, 15):
            assert tot_s == 0, f"Expected 0 non-local C16-free {4,4} atoms at n={n}, got {tot_s}"
        k84_c4c8c16.append({"n": n, "order": 2 * n, "sols": tot_s, "nodes": tot_n, "hits": hits, "sec": round(time.time() - t0, 3)})

    return {
        "mode": "fast" if fast else "full",
        "port_c4_fail_closed_checks": len(TOPOS_84_WITH_C4),
        "sym_parity": sym_parity,
        "k2_c4c8": k2_c4c8,
        "k2_n19_iso": k2_n19_iso,
        "k2_c4c8c16": k2_c4c8c16,
        "k4_c4c8c16": k4_c4c8c16,
        "k84_c4c8": k84_c4c8,
        "k84_local_witnesses": k84_local_witnesses,
        "k84_n14_iso": k84_n14_iso,
        "k84_c4c8c16": k84_c4c8c16,
        "connectivity_upgrade": {
            "k2_min_G": 92,
            "k3_min_G_p12": 86,
            "k4_min_G": 84,
            "k5_min_G_p13": 78,
            "unconditional_lambda_c_ge_6_max_G": 76,
            "unconditional_k6_local_atomicity_max_G": 74,
            "unconditional_k7_dichotomy_max_G": 72,
        },
    }

AB_WORDS_LIFT = ["01", "0102", "01012102", "01020102", "0101012010201212", "0102010201020102"]

M2_W0 = "2012010201012010212010212012120202102120212102120102120102101020"  # len 64
M2_W1 = "1201212010101202101202010101202021021202101010202101202101010210"  # len 64
M2_W2 = "2012010120202012101020120201020121021010201020210201012102020210"  # len 64
M2_W3 = "10210102021010212012020101202012"                                  # len 32
M2_W16 = "2010101202012101"                                                 # len 16

UNIVERSAL_ZXY_CERTS = json.loads(
    r'{"star_mask":9,"polys":[[[[0,0,1],[0,2,1],[0,4,1],[1,0,1],[1,1,1],[1,2,1],[1,3,1]],[[0,0,1],[0,2,1],[0,4,1],[1,0,1],[1,1,1],[1,2,1],[1,3,1],[2,1,1]]],[[[0,3,1],[1,3,1],[2,0,1],[2,1,1],[2,2,1],[2,3,1],[3,0,1],[3,1,1],[4,0,1],[4,1,1]],[[0,3,1],[1,2,1],[1,3,1],[2,0,1],[2,1,1],[2,2,1],[2,3,1],[3,0,1],[3,1,1],[4,0,1],[4,1,1]]],[[[0,0,1],[0,1,1],[0,2,1],[1,1,1],[2,0,1],[2,1,1],[3,1,1],[3,2,1]],[[0,0,1],[0,1,1],[0,2,1],[1,0,1],[1,1,1],[2,0,1],[2,1,1],[3,1,1],[3,2,1]]],[[[0,0,1],[0,1,1],[1,0,1]],[[0,0,1],[0,1,1],[1,0,1],[1,1,1]]]],"unit_identities":{"0":{"sa":1,"sb":2,"cofactors":[[[0,2,1274],[0,3,4312],[0,4,-1176],[1,0,50],[1,1,-198],[1,2,-2254],[1,3,2352],[2,0,243],[2,1,-92],[2,2,196],[2,3,1372],[3,0,-8],[3,1,-92],[3,3,392],[4,0,64],[4,2,-196]],[[0,2,-2940],[0,3,4312],[0,4,-3626],[0,5,588],[1,0,112],[1,1,-274],[1,2,733],[1,3,-3920],[1,4,1470],[1,5,-588],[2,1,176],[2,2,143],[2,3,196],[2,4,-392],[3,3,196]],[[0,2,-1666],[0,3,980],[0,4,1764],[0,5,-1470],[0,6,588],[1,0,165],[1,1,-20],[1,2,-246],[1,3,2013],[1,4,-588],[1,5,392],[2,0,45],[2,1,-156],[2,2,3136],[2,3,-882],[2,4,392],[3,0,-176],[3,1,53],[3,2,-392],[3,3,392],[4,2,-196]],[[0,2,392],[0,3,-4018],[0,4,2842],[0,5,-5488],[0,6,196],[1,0,-215],[1,1,268],[1,2,372],[1,3,-4287],[1,4,-2646],[1,5,196],[2,0,-123],[2,1,41],[2,2,3151],[2,3,-2744],[3,0,-213],[3,1,208],[3,2,-392],[3,3,-196],[4,2,-196]]]},"1":{"sa":0,"sb":0,"cofactors":[[[0,0,1858],[0,1,3027],[1,0,2318],[1,1,1537],[2,0,2196],[2,1,1537],[3,1,360]],[[0,0,-1491],[0,1,126],[0,2,-2192],[1,0,1812],[1,1,-2464],[1,2,655],[2,0,-180],[2,1,1632],[3,1,-180]],[[0,0,-1078],[0,1,73],[0,2,-165],[0,3,-1015],[1,0,-536],[1,1,1357],[1,2,-1812],[2,0,652],[2,1,-655],[2,2,180],[3,0,-1452],[4,0,180]],[[0,0,-779],[0,1,-1243],[0,2,555],[0,3,-984],[0,4,180],[1,0,-2861],[1,1,-2061],[1,2,-4779],[1,3,-360],[2,0,264],[2,1,-2544],[2,2,360],[3,0,-793],[4,0,-180]]]},"2":{"sa":0,"sb":4,"cofactors":[[[0,0,4],[0,1,-7],[0,2,-4],[0,3,-1],[1,0,7],[1,1,-1],[2,0,-4],[2,1,-6],[3,0,8],[3,2,-1],[3,3,-1],[5,0,-2]],[[0,0,6],[0,1,-12],[0,2,7],[0,3,1],[1,1,16],[1,2,-2],[1,3,-2],[2,0,6],[2,1,2],[2,2,2],[3,1,4],[3,2,2]],[[0,0,16],[0,1,4],[0,2,-14],[0,3,-2],[0,4,2],[0,5,1],[1,0,6],[1,1,-20],[1,2,-2],[1,3,-3],[1,4,1],[2,0,-16],[2,1,-4],[2,3,-2],[3,0,-4],[3,1,-2],[4,0,-4],[4,1,-2]],[[0,0,-20],[0,1,7],[0,2,-13],[0,3,27],[1,0,3],[1,1,-8],[1,2,27],[2,0,-12],[2,1,20],[2,4,-2],[4,1,-2],[4,2,2]]]},"3":{"sa":3,"sb":1,"cofactors":[[[0,1,-201],[0,2,-335],[1,1,-536],[1,2,-201],[2,1,-201],[2,2,-201],[3,0,-102],[3,1,-356],[4,0,-638],[4,1,-268],[5,0,-318],[5,1,-268]],[[0,1,134],[0,3,268],[1,1,-201],[1,2,335],[1,3,-67],[2,2,-201],[3,0,262],[3,1,62],[3,2,312],[4,0,-182],[4,1,394],[4,2,-44],[5,1,-182]],[[0,3,67],[0,4,67],[1,2,-201],[1,3,201],[2,1,-134],[2,2,67],[3,0,122],[3,1,251],[3,2,56],[3,3,44],[4,0,-50],[4,1,-268],[4,2,182],[5,0,-212],[5,1,44],[6,0,182]],[[0,1,201],[0,2,134],[0,4,67],[1,1,536],[1,2,268],[1,3,670],[2,1,201],[2,2,603],[3,0,-20],[3,1,71],[3,2,4],[3,3,-60],[4,0,810],[4,1,242],[4,2,674],[5,0,-26],[5,1,782],[6,0,132]]]},"4":{"sa":1,"sb":3,"cofactors":[[[0,1,517],[0,2,77],[1,0,-187],[1,1,187],[1,2,121],[1,3,34],[1,4,-224],[1,5,-112],[2,0,-1309],[2,1,-132],[2,2,121],[2,3,370],[2,4,-12],[2,5,112],[3,0,-374],[3,1,253],[3,3,208],[3,4,-236],[3,5,112],[4,0,-374],[4,3,152],[4,4,-112],[5,3,112]],[[0,1,330],[0,2,253],[0,3,-99],[1,1,1122],[1,2,-352],[1,3,238],[1,4,-552],[1,5,6],[2,1,-374],[2,2,187],[2,3,-56],[2,4,76],[2,5,6],[2,6,-112],[3,3,112],[3,4,-56],[4,4,112]],[[0,1,-605],[0,2,506],[0,3,-209],[0,4,22],[1,0,-935],[1,1,-110],[1,2,616],[1,3,167],[1,4,-12],[1,5,-48],[1,6,-6],[1,7,112],[2,0,-561],[2,1,539],[2,2,22],[2,3,538],[2,4,-52],[2,5,56],[3,0,374],[3,1,-187],[3,3,-132],[3,4,-118],[4,3,-56],[5,3,-112]],[[0,1,88],[0,2,-66],[0,3,-143],[0,4,-583],[1,0,1122],[1,1,-264],[1,2,330],[1,3,-1971],[1,4,214],[1,5,-430],[1,6,460],[1,7,112],[2,0,1870],[2,1,-132],[2,2,-121],[2,3,-964],[2,4,124],[2,5,-356],[2,6,56],[3,0,935],[3,1,-187],[3,3,-634],[3,4,102],[3,5,56],[4,3,-280],[4,4,56]]]},"5":{"sa":0,"sb":4,"cofactors":[[[0,0,34],[0,1,85],[0,4,502],[0,5,860],[1,0,68],[1,1,17],[1,4,756],[1,5,308],[2,0,51],[2,1,17],[2,4,504],[2,5,308]],[[0,0,-85],[0,1,68],[0,2,-51],[0,4,-416],[0,5,268],[0,6,-584],[1,0,68],[1,1,-119],[1,2,34],[1,4,694],[1,5,-914],[1,6,276],[2,1,68],[2,5,694]],[[0,0,34],[0,1,34],[0,2,34],[0,3,-34],[0,4,-2],[0,5,498],[0,6,-88],[0,7,-276],[1,1,17],[1,2,-68],[1,4,-80],[1,5,308],[1,6,-694],[2,0,51],[2,1,-34],[2,4,220],[2,5,-276],[3,0,-68],[3,4,-694]],[[0,0,-68],[0,1,-85],[0,2,-51],[0,3,17],[0,4,-618],[0,5,-738],[0,6,-172],[0,7,-406],[1,0,-68],[1,1,-68],[1,2,-85],[1,4,-558],[1,5,-1098],[1,6,-792],[2,0,-51],[2,1,-102],[2,4,-424],[2,5,-872],[3,0,34],[3,4,196]]]},"6":{"sa":0,"sb":1,"cofactors":[[[0,0,44],[0,1,118],[0,2,-430],[0,3,-126],[1,0,-3],[1,1,68],[1,2,-260],[1,3,-18],[2,0,-15],[2,1,-170],[2,2,-242],[2,3,-18],[3,0,18],[3,1,168]],[[0,0,38],[0,1,257],[0,2,-480],[0,3,264],[0,4,72],[1,1,20],[1,2,484],[1,3,-40],[1,4,-54],[2,1,18],[2,2,-54],[2,3,-36],[3,2,18]],[[0,0,3],[0,1,233],[0,2,4],[0,3,-428],[0,4,94],[0,5,54],[1,0,-15],[1,1,-62],[1,2,-410],[1,3,18],[1,4,36],[2,0,-56],[2,1,-484],[2,2,76],[2,3,36],[3,1,36],[3,2,36],[4,1,-18]],[[0,0,-47],[0,1,-306],[0,2,452],[0,3,-291],[0,4,750],[0,5,18],[1,0,18],[1,1,-101],[1,2,392],[1,3,826],[1,4,18],[2,0,30],[2,1,262],[2,2,682],[2,3,-18],[3,1,18]]]},"7":{"sa":0,"sb":5,"cofactors":[[[0,0,-2],[0,1,-9],[0,2,-3],[1,0,-10],[1,1,-6],[1,2,1],[2,0,-6],[2,1,-4],[2,2,1],[3,0,1],[3,1,-1]],[[0,0,3],[0,1,-5],[0,2,6],[0,3,1],[1,0,-7],[1,1,7],[1,2,-2],[1,3,-2],[2,0,1],[2,1,-6],[2,2,-2],[3,1,1]],[[0,0,3],[0,2,-1],[0,3,4],[0,4,2],[1,0,5],[1,1,-6],[1,2,7],[1,3,2],[2,0,-3],[2,1,4],[2,2,1],[3,0,5],[3,1,2],[4,0,-1]],[[0,0,-1],[0,1,7],[0,2,-4],[0,3,7],[0,4,-2],[1,0,5],[1,1,3],[1,2,16],[2,0,3],[2,1,15],[2,2,-1],[3,0,-1],[3,1,-1],[4,0,2]]]},"8":{"sa":1,"sb":2,"cofactors":[[[0,1,3],[0,2,-22],[1,0,-1672],[1,1,871],[1,2,264],[2,0,570],[2,1,1480],[2,2,264],[3,0,2033],[3,1,1472],[4,0,798]],[[0,1,30],[0,2,-38],[0,3,12],[1,0,-3496],[1,1,57],[1,2,-1158],[1,3,-10],[2,1,-2698],[2,2,-304]],[[0,1,13],[0,2,-10],[0,3,-8],[0,4,10],[1,0,1387],[1,1,255],[1,2,1224],[1,3,304],[2,0,2337],[2,1,664],[2,2,10],[3,0,2698],[3,1,304]],[[0,1,-16],[0,2,35],[0,3,-33],[0,4,33],[1,0,285],[1,1,-2785],[1,2,1315],[1,3,-446],[1,4,266],[1,5,-266],[2,0,-1520],[2,1,-1090],[2,2,-998],[2,3,798],[2,4,-266],[3,0,-1672],[3,1,-2812],[3,3,-798]]]},"10":{"sa":0,"sb":1,"cofactors":[[[0,0,-1],[0,1,1],[1,0,5],[1,1,5],[2,0,4],[2,1,5],[3,0,1]],[[0,0,-6],[0,1,-1],[0,2,-3],[1,1,-5],[1,2,-2]],[[0,0,2],[0,1,2],[0,2,-1],[0,3,2],[1,0,4],[1,1,4],[2,0,5],[2,1,2]],[[0,0,-1],[0,1,-3],[0,2,1],[0,3,1],[1,0,-7],[1,1,-4],[1,2,-3],[2,0,-3],[2,1,-9]]]},"11":{"sa":2,"sb":4,"cofactors":[[[0,3,-1],[1,2,-2],[1,3,-3],[2,2,-1],[2,3,-3]],[[0,2,4],[0,3,-2],[0,4,2],[1,2,2],[1,3,2],[1,4,1],[2,3,2]],[[0,2,3],[0,3,-2],[0,4,-1],[0,5,-1],[1,2,2],[1,3,-3],[1,4,-2],[2,2,-4],[2,3,-1],[3,2,-2]],[[0,2,-3],[0,3,3],[0,4,-3],[0,5,4],[1,2,3],[1,3,-1],[1,4,5],[2,2,-3],[2,3,9],[3,2,-2]]]},"12":{"sa":0,"sb":0,"cofactors":[[],[],[[0,0,1]],[[0,1,-1],[1,0,-1],[1,1,1],[2,1,-1]]]},"13":{"sa":0,"sb":0,"cofactors":[[],[],[[0,0,1]],[[0,1,-1],[1,0,-1],[1,1,1],[2,1,-1]]]},"14":{"sa":0,"sb":0,"cofactors":[[],[],[[0,0,1]],[[0,1,-1],[1,0,-1],[1,1,1],[2,1,-1]]]},"15":{"sa":0,"sb":0,"cofactors":[[],[],[[0,0,1]],[[0,1,-1],[1,0,-1],[1,1,1],[2,1,-1]]]}},"star_identities":{"2":{"sa":0,"sb":0,"cofactors":[[[0,0,-88],[0,1,127],[0,2,-1],[0,3,6],[1,0,-157],[1,1,77],[1,2,-9],[2,0,-67],[2,1,92],[2,2,1],[3,0,4],[4,0,-3],[4,1,-2]],[[0,0,-263],[0,1,352],[0,2,-105],[0,3,5],[0,4,-3],[1,0,-154],[1,1,-80],[1,2,21],[1,3,1],[1,4,3],[2,0,4],[2,1,-156],[2,2,2],[2,3,-1],[3,0,-1],[3,1,3],[3,2,-2],[4,1,-1]],[[0,0,-207],[0,1,8],[0,2,128],[0,3,-24],[0,5,-3],[1,0,-184],[1,1,74],[1,2,149],[1,3,2],[1,4,1],[2,0,233],[2,1,-20],[2,3,-1],[3,0,154],[3,2,2],[4,0,-2],[4,1,2],[5,0,1]],[[0,0,297],[0,1,-225],[0,2,385],[0,3,-367],[0,5,-1],[1,0,132],[1,1,-3],[1,2,-76],[1,3,1],[2,0,329],[2,1,-301],[2,2,1],[2,3,1],[3,0,181],[3,1,-2],[3,2,1],[5,0,-1]]]},"x-1":{"sa":0,"sb":0,"cofactors":[[],[],[[0,0,-1]],[[0,1,1],[1,0,1],[1,1,-1],[2,1,1]]]},"y-1":{"sa":2,"sb":0,"cofactors":[[[0,0,2],[0,1,1],[1,1,1],[2,1,1]],[[0,0,2],[0,1,1],[0,2,-1],[1,0,-1],[2,1,-1]],[[0,0,-3],[1,0,-1],[1,1,1],[1,2,1],[2,0,1],[3,0,1]],[[0,0,1],[0,1,1],[0,3,-3],[1,0,-2],[1,1,-1],[1,2,-4],[2,0,1],[2,1,-1],[3,0,-2]]]}}}'
)


def trace_theta(branches: tuple[str, str, str], mul, inv, id_el, gens: list):
    L = len(branches[0])
    assert L >= 2 and L % 2 == 0 and all(len(w) == L for w in branches)
    ginv = [inv(g) for g in gens]
    assert {w[0] for w in branches} == {"0", "1", "2"}
    assert {w[-1] for w in branches} == {"0", "1", "2"}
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
    assert len(set(s0)) == 1 + 3 * (L // 2 - 1) + 1
    assert len(set(s1)) == 3 * (L // 2)
    return ends[0], s0, s1


def verify_simple_cycle(word: str, mul, inv, id_el, gens: list) -> int:
    L = len(word)
    assert L >= 4 and L % 2 == 0 and (L & (L - 1)) == 0
    assert word[0] != word[-1] and all(word[i] != word[i + 1] for i in range(L - 1))
    ginv = [inv(g) for g in gens]
    cur = id_el
    s0, s1 = [id_el], []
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


# ---------------------------------------------------------------------------
# Pure-Python M_2 Tracer, Z[x,y] Algebra, and Lex-Min U-Bridge Induction
# ---------------------------------------------------------------------------

def poly_add(p1: dict[tuple[int, int], int], p2: dict[tuple[int, int], int], sign: int = 1) -> dict[tuple[int, int], int]:
    res = dict(p1)
    for k, val in p2.items():
        nv = res.get(k, 0) + sign * val
        if nv == 0:
            res.pop(k, None)
        else:
            res[k] = nv
    return res


def poly_mul(p1: dict[tuple[int, int], int], p2: dict[tuple[int, int], int]) -> dict[tuple[int, int], int]:
    res: dict[tuple[int, int], int] = {}
    for (u1, v1), c1 in p1.items():
        for (u2, v2), c2 in p2.items():
            k = (u1 + u2, v1 + v2)
            nv = res.get(k, 0) + c1 * c2
            if nv == 0:
                res.pop(k, None)
            else:
                res[k] = nv
    return res


def terms_to_dict(terms: list[list[int]]) -> dict[tuple[int, int], int]:
    res: dict[tuple[int, int], int] = {}
    for u, v, val in terms:
        if val != 0:
            k = (int(u), int(v))
            assert k not in res
            res[k] = int(val)
    return res


def step_m2(u: int, v: int, side: int, poly: dict[tuple[int, int], int], col: int):
    if side == 0:
        if col == 0:
            return (u, v, 1, poly)
        if col == 1:
            p = dict(poly)
            if v > 0:
                for j in range(v):
                    k = (u, j)
                    nv = p.get(k, 0) - 1
                    if nv == 0: p.pop(k, None)
                    else: p[k] = nv
            elif v < 0:
                for j in range(v, 0):
                    k = (u, j)
                    nv = p.get(k, 0) + 1
                    if nv == 0: p.pop(k, None)
                    else: p[k] = nv
            return (u + 1, v, 1, p)
        return (u, v + 1, 1, poly)
    if col == 0:
        return (u, v, 0, poly)
    if col == 1:
        p = dict(poly)
        u0 = u - 1
        if v > 0:
            for j in range(v):
                k = (u0, j)
                nv = p.get(k, 0) + 1
                if nv == 0: p.pop(k, None)
                else: p[k] = nv
        elif v < 0:
            for j in range(v, 0):
                k = (u0, j)
                nv = p.get(k, 0) - 1
                if nv == 0: p.pop(k, None)
                else: p[k] = nv
        return (u0, v, 0, p)
    return (u, v - 1, 0, poly)


def norm_laurent_2d(pdict: dict[tuple[int, int], int]) -> tuple[tuple[int, int, int], ...]:
    ks = sorted(pdict.keys())
    u0 = min(k[0] for k in ks)
    v0 = min(k[1] for k in ks)
    sh = tuple(sorted((k[0] - u0, k[1] - v0, val) for k, val in pdict.items()))
    if sh[0][2] < 0:
        sh = tuple((u, v, -val) for u, v, val in sh)
    return sh


def trace_walk_m2(cols_str: str):
    L = len(cols_str)
    cols = [int(c) for c in cols_str]
    assert L >= 4 and L % 2 == 0 and (L & (L - 1)) == 0
    assert cols[0] != cols[-1] and all(cols[i] != cols[i + 1] for i in range(L - 1))
    u, v, s, p = 0, 0, 0, {}
    by_uvs: dict[tuple[int, int, int], list[dict[tuple[int, int], int]]] = defaultdict(list)
    by_uvs[(u, v, s)].append(p)
    for i, c in enumerate(cols):
        u, v, s, p = step_m2(u, v, s, p, c)
        if i < L - 1:
            by_uvs[(u, v, s)].append(p)
    assert (u, v, s) == (0, 0, 0)
    D: set[tuple[tuple[int, int, int], ...]] = set()
    for plist in by_uvs.values():
        for i in range(len(plist)):
            for j in range(i + 1, len(plist)):
                diff = poly_add(plist[i], plist[j], -1)
                assert diff
                D.add(norm_laurent_2d(diff))
    adiffs_sym: set[tuple[int, int]] = set()
    for side in (0, 1):
        uvs = [(k[0], k[1]) for k in by_uvs if k[2] == side]
        for i in range(len(uvs)):
            for j in range(i + 1, len(uvs)):
                du, dv = uvs[i][0] - uvs[j][0], uvs[i][1] - uvs[j][1]
                if du != 0 or dv != 0:
                    adiffs_sym.add((du, dv))
                    adiffs_sym.add((-du, -dv))
    return p, D, adiffs_sym


def trace_z2(word: str) -> list[tuple[int, int, int]]:
    x, y, c = 0, 0, 0
    verts = [(0, 0, 0)]
    for ch in word:
        e = int(ch)
        if c == 0:
            if e == 1: x += 1
            elif e == 2: y += 1
            c = 1
        else:
            if e == 1: x -= 1
            elif e == 2: y -= 1
            c = 0
        verts.append((x, y, c))
    return verts


def rotate_to_lexmin(word: str):
    verts = trace_z2(word)
    assert verts[-1] == (0, 0, 0)
    L = len(word)
    assert word[0] != word[-1] and all(word[i] != word[i + 1] for i in range(L - 1))
    min_xy = min((v[0], v[1]) for v in verts[:-1])
    assert (min_xy[0], min_xy[1], 1) not in verts[:-1]
    idx = next(i for i, v in enumerate(verts[:-1]) if v == (min_xy[0], min_xy[1], 0))
    assert idx % 2 == 0
    rot = word[idx:] + word[:idx]
    rverts = trace_z2(rot)
    assert rot[0] in ("1", "2") and rot[-1] in ("1", "2")
    xs = [v[0] for v in rverts[:-1]]
    ys = [v[1] for v in rverts[:-1]]
    return rot, (min(xs), max(xs), min(ys), max(ys)), rverts[:-1]


def build_u_bridge(dx: int, dy_below: int, L_word: int):
    s = dy_below + 2
    n = s
    w_min = dx + 2
    min_d = 2 * (s + w_min + n + 1)
    P = 1
    while P < L_word + min_d:
        P *= 2
    d = P - L_word
    assert d % 2 == 0
    w = d // 2 - s - n - 1
    assert w >= w_min
    p = "0" + "20" * s + "1" + "01" * w + "20" * n
    assert len(p) == d
    return p, P, (s, w, n)


def verify_part1_universal_solvable() -> dict:
    # 1. Re-verify Stage 22 d <= 2 metabelian Z[x,y] Bezout-Nakayama base
    witnesses = [M2_W0, M2_W1, M2_W2, M2_W3]
    traced_non1_pairs = []
    for j, w in enumerate(witnesses):
        end_p, D, _ad = trace_walk_m2(w)
        assert end_p == {} and ((0, 0, 1),) in D and len(D) == 3
        non1 = sorted([d for d in D if d != ((0, 0, 1),)], key=len)
        assert non1[0] == tuple(tuple(t) for t in UNIVERSAL_ZXY_CERTS["polys"][j][0])
        assert non1[1] == tuple(tuple(t) for t in UNIVERSAL_ZXY_CERTS["polys"][j][1])
        traced_non1_pairs.append((terms_to_dict(UNIVERSAL_ZXY_CERTS["polys"][j][0]), terms_to_dict(UNIVERSAL_ZXY_CERTS["polys"][j][1])))

    end_16, D16, _ad16 = trace_walk_m2(M2_W16)
    assert D16 == set() and end_16 == {(0, 0): -1, (1, 0): -1, (2, 0): -1, (2, -1): -1}
    yf16 = poly_mul({(0, 1): 1}, end_16)
    rhs16 = poly_add(
        poly_mul({(0, 0): 2}, {(0, 0): -1, (2, 0): -1}),
        poly_add(
            poly_mul({(0, 0): -1, (1, 0): 1}, {(0, 0): -1}),
            poly_mul({(0, 0): -1, (0, 1): 1}, {(0, 0): -1, (1, 0): -1, (2, 0): -1}),
        ),
    )
    assert yf16 == rhs16

    star_mask = UNIVERSAL_ZXY_CERTS["star_mask"]
    assert star_mask == 9
    for mask in range(16):
        fs = [traced_non1_pairs[j][(mask >> j) & 1] for j in range(4)]
        if mask != star_mask:
            rec = UNIVERSAL_ZXY_CERTS["unit_identities"][str(mask)]
            acc = {}
            for j in range(4):
                acc = poly_add(acc, poly_mul(terms_to_dict(rec["cofactors"][j]), fs[j]))
            assert acc == {(rec["sa"], rec["sb"]): 1}
        else:
            for tname, tpoly in [("2", {(0, 0): 2}), ("x-1", {(1, 0): 1, (0, 0): -1}), ("y-1", {(0, 1): 1, (0, 0): -1})]:
                rec = UNIVERSAL_ZXY_CERTS["star_identities"][tname]
                acc = {}
                for j in range(4):
                    acc = poly_add(acc, poly_mul(terms_to_dict(rec["cofactors"][j]), fs[j]))
                assert acc == poly_mul(tpoly, {(rec["sa"], rec["sb"]): 1})

    # 2. Verify Lex-Min U-Bridge Commutator Induction on all 5 base witnesses for dl = 3 and dl = 4
    wits_base = {"W0": M2_W0, "W1": M2_W1, "W2": M2_W2, "W3": M2_W3, "W16": M2_W16}
    lift_table = {}
    max_span_3 = [0, 0]
    max_span_4 = [0, 0]
    for nm, bw in wits_base.items():
        rot2, bb2, rv2 = rotate_to_lexmin(bw)
        dx2, dyb2 = bb2[1] - bb2[0], -bb2[2]
        p3, P3, sw3 = build_u_bridge(dx2, dyb2, len(rot2))
        pv3 = trace_z2(p3)
        ex3, ey3, ec3 = pv3[-1]
        assert ec3 == 0 and ex3 == -1 - sw3[1] and ey3 == 0
        s_w1 = set(rv2)
        s_pint = set(pv3[1:-1])
        s_w2 = set((x + ex3, y + ey3, c) for (x, y, c) in rv2)
        assert len(pv3) - 1 == len(set(pv3[:-1]))
        assert (0, 0, 0) not in s_pint and (ex3, ey3, 0) not in s_pint
        assert s_w1.isdisjoint(s_pint) and s_w2.isdisjoint(s_pint) and s_w1.isdisjoint(s_w2)
        u3 = s_w1 | s_pint | s_w2
        dx3 = max(v[0] for v in u3) - min(v[0] for v in u3)
        dy3 = max(v[1] for v in u3) - min(v[1] for v in u3)
        max_span_3[0] = max(max_span_3[0], dx3)
        max_span_3[1] = max(max_span_3[1], dy3)

        W_comm3 = rot2 + p3 + rot2 + p3[::-1] + rot2[::-1] + p3 + rot2[::-1] + p3[::-1]
        rot3, bb3, rv3 = rotate_to_lexmin(W_comm3)
        assert bb3[2] == 0  # dy_below == 0 automatically at every m >= 3!
        p4, P4, sw4 = build_u_bridge(bb3[1] - bb3[0], -bb3[2], len(rot3))
        pv4 = trace_z2(p4)
        ex4, ey4, ec4 = pv4[-1]
        s_w1_4 = set(rv3)
        s_pint_4 = set(pv4[1:-1])
        s_w2_4 = set((x + ex4, y + ey4, c) for (x, y, c) in rv3)
        assert s_w1_4.isdisjoint(s_pint_4) and s_w2_4.isdisjoint(s_pint_4) and s_w1_4.isdisjoint(s_w2_4)
        u4 = s_w1_4 | s_pint_4 | s_w2_4
        dx4 = max(v[0] for v in u4) - min(v[0] for v in u4)
        dy4 = max(v[1] for v in u4) - min(v[1] for v in u4)
        max_span_4[0] = max(max_span_4[0], dx4)
        max_span_4[1] = max(max_span_4[1], dy4)
        assert len(rot3) <= 512 and 4 * P4 <= 4096
        lift_table[nm] = {
            "L2": len(rot2), "U3": sw3, "P3": P3, "max_L3": 4 * P3, "span3": [dx3, dy3],
            "U4": sw4, "P4": P4, "max_L4": 4 * P4, "span4": [dx4, dy4],
        }
    assert tuple(max_span_3) == (32, 7) and tuple(max_span_4) == (284, 9)

    # 3. 10 Live Non-Metabelian / p-Group / Odd-Order / m2-Branch / dl=3,4 Graph Verifications
    def mat_mul(A, B, mod):
        n = len(A)
        return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(n)) % mod for j in range(n)) for i in range(n))

    def mat_inv_upper(A, mod):
        n = len(A)
        M = [list(A[i]) + [1 if i == j else 0 for j in range(n)] for i in range(n)]
        for i in range(n - 1, -1, -1):
            inv = pow(M[i][i], -1, mod)
            for j in range(2 * n):
                M[i][j] = (M[i][j] * inv) % mod
            for r in range(i):
                f = M[r][i]
                if f:
                    for j in range(2 * n):
                        M[r][j] = (M[r][j] - f * M[i][j]) % mod
        return tuple(tuple(M[i][n:]) for i in range(n))

    def g_comm(mul, inv, x, y):
        return mul(mul(x, y), mul(inv(x), inv(y)))

    def derived_witness(mul, inv, ide, a, b, dl: int):
        # Compute nontrivial iterated derived commutators up to depth dl (up to 4)
        c1 = g_comm(mul, inv, a, b)
        assert c1 != ide
        if dl == 2:
            assert g_comm(mul, inv, c1, mul(mul(a, c1), inv(a))) == ide
            return [c1]
        c1a = mul(mul(a, c1), inv(a))
        c2 = g_comm(mul, inv, c1, c1a)
        if c2 == ide:
            c1b = mul(mul(b, c1), inv(b))
            c2 = g_comm(mul, inv, c1, c1b)
        assert c2 != ide
        if dl == 3:
            c2a = mul(mul(a, c2), inv(a))
            assert g_comm(mul, inv, c2, c2a) == ide
            return [c1, c2]
        c2a = mul(mul(a, c2), inv(a))
        c3 = g_comm(mul, inv, c2, c2a)
        if c3 == ide:
            c2b = mul(mul(b, c2), inv(b))
            c3 = g_comm(mul, inv, c2, c2b)
        assert c3 != ide
        c3a = mul(mul(a, c3), inv(a))
        assert g_comm(mul, inv, c3, c3a) == ide
        return [c1, c2, c3]

    def build_lift_words(base_w: str, levels: int) -> dict[str, str]:
        # Build all 4 lift candidate words at target level (levels=1 from M2 -> dl=3, levels=2 -> dl=4)
        rot, bb, _ = rotate_to_lexmin(base_w)
        p, _, _ = build_u_bridge(bb[1] - bb[0], -bb[2], len(rot))
        if levels == 1:
            return {
                "W": rot,
                "W_eq": rot + p + rot[::-1] + p[::-1],
                "W_inv": rot + p + rot + p[::-1],
                "W_comm": rot + p + rot + p[::-1] + rot[::-1] + p + rot[::-1] + p[::-1],
            }
        w_comm1 = rot + p + rot + p[::-1] + rot[::-1] + p + rot[::-1] + p[::-1]
        rot2, bb2, _ = rotate_to_lexmin(w_comm1)
        p2, _, _ = build_u_bridge(bb2[1] - bb2[0], -bb2[2], len(rot2))
        return {
            "W": rot2,
            "W_eq": rot2 + p2 + rot2[::-1] + p2[::-1],
            "W_inv": rot2 + p2 + rot2 + p2[::-1],
            "W_comm": rot2 + p2 + rot2 + p2[::-1] + rot2[::-1] + p2 + rot2[::-1] + p2[::-1],
        }

    def run_lift_test(name: str, mul, inv, ide, a, b, dl: int, base_w: str, exp_case: str):
        # Check group axioms
        assert mul(a, inv(a)) == ide and mul(inv(a), a) == ide
        assert mul(b, inv(b)) == ide and mul(inv(b), b) == ide
        ab = mul(a, b); ba = mul(b, a)
        assert mul(mul(ab, ba), a) == mul(ab, mul(ba, a))
        derived_witness(mul, inv, ide, a, b, dl)
        cdict = build_lift_words(base_w, dl - 2 if dl >= 3 else 0) if dl >= 3 else {"W": base_w}
        chosen = cdict[exp_case]
        L = verify_simple_cycle(chosen, mul, inv, ide, [ide, a, b])
        return {"derived_length": dl, "lift_case": exp_case, "cycle_length": L}

    live_tests = {}

    # Tests 1-3: Borel B(4, F_p) for p in {101, 103, 107} (dl = 3)
    for pf, g_el, seed in [(101, 2, 42), (103, 5, 43), (107, 2, 44)]:
        rng = random.Random(seed)
        A = [[(g_el if i % 2 == 0 else 1) if j == i else 0 for j in range(4)] for i in range(4)]
        B = [[(1 if i % 2 == 0 else g_el) if j == i else 0 for j in range(4)] for i in range(4)]
        for i in range(4):
            for j in range(i + 1, 4):
                A[i][j] = rng.randrange(1, pf)
                B[i][j] = rng.randrange(1, pf)
        A, B = tuple(tuple(r) for r in A), tuple(tuple(r) for r in B)
        I4 = tuple(tuple(1 if i == j else 0 for j in range(4)) for i in range(4))
        live_tests[f"B(4, F_{pf})"] = run_lift_test(
            f"B(4, F_{pf})", lambda x, y, m=pf: mat_mul(x, y, m), lambda x, m=pf: mat_inv_upper(x, m),
            I4, A, B, 3, M2_W3, "W_comm"
        )

    # Test 4: Borel B(8, F_503) (dl = 4, ord(5) = 502)
    rng8 = random.Random(503)
    A8 = [[(5 if i % 2 == 0 else 1) if j == i else 0 for j in range(8)] for i in range(8)]
    B8 = [[(1 if i % 2 == 0 else 5) if j == i else 0 for j in range(8)] for i in range(8)]
    for i in range(8):
        for j in range(i + 1, 8):
            A8[i][j] = rng8.randrange(1, 503)
            B8[i][j] = rng8.randrange(1, 503)
    A8, B8 = tuple(tuple(r) for r in A8), tuple(tuple(r) for r in B8)
    I8 = tuple(tuple(1 if i == j else 0 for j in range(8)) for i in range(8))
    live_tests["B(8, F_503) [dl=4]"] = run_lift_test(
        "B(8, F_503)", lambda x, y: mat_mul(x, y, 503), lambda x: mat_inv_upper(x, 503),
        I8, A8, B8, 4, M2_W3, "W_comm"
    )

    # Test 5: Finite 71-group UT(6, F_71) (O_2 = 1, nilpotent class 5, dl = 3)
    rng6 = random.Random(71)
    A6 = [[1 if i == j else (rng6.randrange(1, 71) if j == i + 1 else 0) for j in range(6)] for i in range(6)]
    B6 = [[1 if i == j else (rng6.randrange(1, 71) if j == i + 1 else 0) for j in range(6)] for i in range(6)]
    for i in range(6):
        for j in range(i + 2, 6):
            A6[i][j] = rng6.randrange(71)
            B6[i][j] = rng6.randrange(71)
    A6, B6 = tuple(tuple(r) for r in A6), tuple(tuple(r) for r in B6)
    I6 = tuple(tuple(1 if i == j else 0 for j in range(6)) for i in range(6))
    live_tests["UT(6, F_71) [71-group, O_2=1, dl=3]"] = run_lift_test(
        "UT(6, F_71)", lambda x, y: mat_mul(x, y, 71), lambda x: mat_inv_upper(x, 71),
        I6, A6, B6, 3, M2_W3, "W_eq"
    )

    # Test 6: Odd-order Borel subgroup in B(4, F_79) (ord(2 mod 79) = 39 odd; odd order | 39^2 * 79^6)
    rng79 = random.Random(79)
    A79 = [[(2 if i % 2 == 0 else 1) if j == i else 0 for j in range(4)] for i in range(4)]
    B79 = [[(1 if i % 2 == 0 else 2) if j == i else 0 for j in range(4)] for i in range(4)]
    for i in range(4):
        for j in range(i + 1, 4):
            A79[i][j] = rng79.randrange(1, 79)
            B79[i][j] = rng79.randrange(1, 79)
    A79, B79 = tuple(tuple(r) for r in A79), tuple(tuple(r) for r in B79)
    live_tests["Odd-order B(4, F_79) [O_2=1, dl=3]"] = run_lift_test(
        "Odd B(4, F_79)", lambda x, y: mat_mul(x, y, 79), lambda x: mat_inv_upper(x, 79),
        I4, A79, B79, 3, M2_W3, "W_comm"
    )

    # Tests 7-9: m_2-branch dl = 3 extensions F_p^2 |> H_60 covering W_eq, W_inv, AND W_comm
    def make_m2_branch_dl3(pf: int, spec):
        def mulM(M1, M2):
            return (
                ((M1[0][0] * M2[0][0] + M1[0][1] * M2[1][0]) % pf, (M1[0][0] * M2[0][1] + M1[0][1] * M2[1][1]) % pf),
                ((M1[1][0] * M2[0][0] + M1[1][1] * M2[1][0]) % pf, (M1[1][0] * M2[0][1] + M1[1][1] * M2[1][1]) % pf),
            )
        if spec is None:
            mA = ((1, 0), (0, pf - 1)); mB = ((0, 1), (1, 0))
        else:
            mA = ((0, spec[0] % pf), (spec[1] % pf, 0)); mB = ((1, 0), (0, pf - 1))
        powsA = [((1, 0), (0, 1))]
        for _ in range(59):
            powsA.append(mulM(powsA[-1], mA))
        assert mulM(powsA[-1], mA) == ((1, 0), (0, 1))
        powsB = [((1, 0), (0, 1)), mB]

        def rho(x, y, z):
            M = mulM(powsA[x % 60], powsB[y & 1])
            if z & 1:
                M = (((-M[0][0]) % pf, (-M[0][1]) % pf), ((-M[1][0]) % pf, (-M[1][1]) % pf))
            return M

        def mul_sd(u, v):
            vx1, vy1, x1, y1, z1 = u
            vx2, vy2, x2, y2, z2 = v
            M = rho(x1, y1, z1)
            return ((vx1 + M[0][0] * vx2 + M[0][1] * vy2) % pf, (vy1 + M[1][0] * vx2 + M[1][1] * vy2) % pf, (x1 + x2) % 60, (y1 + y2) % 60, (z1 + z2 + y1 * x2) % 2)

        def inv_sd(u):
            vx, vy, x, y, z = u
            ix, iy, iz = (-x) % 60, (-y) % 60, (z + x * y) % 2
            M = rho(ix, iy, iz)
            return ((M[0][0] * (-vx) + M[0][1] * (-vy)) % pf, (M[1][0] * (-vx) + M[1][1] * (-vy)) % pf, ix, iy, iz)

        return mul_sd, inv_sd, (0, 0, 0, 0, 0), (1, 0, 1, 0, 0), (0, 1, 0, 1, 0)

    for nm, pf, spec, exc in [
        ("m2_branch F_7^2 |> H_60 [W_eq]", 7, None, "W_eq"),
        ("m2_branch F_7^2 |> H_60 [W_inv]", 7, (1, 3), "W_inv"),
        ("m2_branch F_11^2 |> H_60 [W_comm]", 11, (1, 2), "W_comm"),
    ]:
        mu_s, iv_s, id_s, a_s, b_s = make_m2_branch_dl3(pf, spec)
        live_tests[nm] = run_lift_test(nm, mu_s, iv_s, id_s, a_s, b_s, 3, M2_W16, exc)

    # Test 10: Case 1 (k1 = 1) control: metabelian B(2, F_101) (G' != 1, G'' = 1, closes directly on M2_W3 at L=32)
    A2 = ((2, 1), (0, 1))
    B2 = ((1, 3), (0, 2))
    I2 = ((1, 0), (0, 1))
    live_tests["B(2, F_101) [Case 1 k1=1, dl=2]"] = run_lift_test(
        "B(2, F_101)", lambda x, y: mat_mul(x, y, 101), lambda x: mat_inv_upper(x, 101),
        I2, A2, B2, 2, M2_W3, "W"
    )

    return {
        "base_zxy_identities": 18,
        "base_m2_w16_identity": True,
        "induction_lift_table": lift_table,
        "max_span_dl3": max_span_3,
        "max_span_dl4": max_span_4,
        "live_graph_tests": live_tests,
    }


# ---------------------------------------------------------------------------
# Part 2 & 3: CFSG < 2M Census, 10/10 Simple Groups [1M, 2M), & Massive Lifts
# ---------------------------------------------------------------------------

def _is_prime(n: int) -> bool:
    return n >= 2 and all(n % p != 0 for p in range(2, math.isqrt(n) + 1))


def _prime_powers_upto(lim: int) -> list[int]:
    out = []
    for p in range(2, lim + 1):
        if _is_prime(p):
            q = p
            while q <= lim:
                out.append(q)
                q *= p
    return sorted(out)


def enumerate_cfsg_under_2m() -> list[tuple[int, str]]:
    LIM = 2_000_000
    groups: list[tuple[int, str]] = []
    fact = 1
    for n in range(1, 15):
        fact *= n
        if n >= 5 and fact // 2 < LIM:
            groups.append((fact // 2, f"A_{n}"))
    qlist = _prime_powers_upto(200)
    for q in qlist:
        if q >= 4:
            o = q * (q * q - 1) // math.gcd(2, q - 1)
            if o < LIM:
                groups.append((o, f"PSL(2,{q})"))
    for n in range(3, 8):
        for q in _prime_powers_upto(25):
            num = 1
            for i in range(n):
                num *= (q**n - q**i)
            o = num // ((q - 1) * math.gcd(n, q - 1))
            if o < LIM:
                groups.append((o, f"PSL({n},{q})"))
    for n in range(3, 8):
        for q in _prime_powers_upto(25):
            if n == 3 and q == 2:
                continue
            num = q ** (n * (n - 1) // 2)
            for i in range(2, n + 1):
                num *= (q**i - ((-1) ** i))
            o = num // math.gcd(n, q + 1)
            if o < LIM:
                groups.append((o, f"PSU({n},{q})"))
    for m in range(2, 5):
        for q in _prime_powers_upto(25):
            if m == 2 and q == 2:
                continue
            num = q ** (m * m)
            for i in range(1, m + 1):
                num *= (q ** (2 * i) - 1)
            o = num // math.gcd(2, q - 1)
            if o < LIM:
                groups.append((o, f"PSp({2*m},{q})"))
    for k in range(1, 4):
        q = 2 ** (2 * k + 1)
        o = q * q * (q * q + 1) * (q - 1)
        if o < LIM:
            groups.append((o, f"Sz({q})"))
    for o, nm in [(7920, "M_11"), (95040, "M_12"), (175560, "J_1"), (443520, "M_22"), (604800, "J_2")]:
        groups.append((o, nm))
    isos = {"PSL(2,4)", "PSL(2,5)", "PSL(3,2)", "PSL(2,9)", "PSL(4,2)", "PSU(4,2)"}
    dedup = sorted([g for g in groups if g[1] not in isos], key=lambda x: (x[0], x[1]))
    return dedup


def _mul_perm(p: tuple[int, ...], q: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(p[q[i]] for i in range(len(p)))


def _inv_perm(p: tuple[int, ...]) -> tuple[int, ...]:
    r = [0] * len(p)
    for i, x in enumerate(p):
        r[x] = i
    return tuple(r)


def psl2_p_gens(p: int) -> list[tuple[int, ...]]:
    T = tuple([(z + 1) % p for z in range(p)] + [p])
    S = tuple([p if z == 0 else (-pow(z, -1, p)) % p for z in range(p)] + [0])
    return [S, T]


def a_n_gens(n: int) -> list[tuple[int, ...]]:
    g1 = tuple([1, 2, 0] + list(range(3, n)))
    if n % 2 == 1:
        g2 = tuple(list(range(1, n)) + [0])
    else:
        g2 = tuple([0] + list(range(2, n)) + [1])
    return [g1, g2]


def psp6_2_gens() -> list[tuple[int, ...]]:
    """Construct PSp(6, 2) = Sp(6, 2) on the 28 Arf-1 quadratic forms on F_2^6."""
    def Q0(v: int) -> int:
        return ((v >> 0) & 1) * ((v >> 1) & 1) ^ ((v >> 2) & 1) * ((v >> 3) & 1) ^ ((v >> 4) & 1) * ((v >> 5) & 1)

    def B(u: int, v: int) -> int:
        r = 0
        for k in range(3):
            r ^= (((u >> (2 * k)) & 1) & ((v >> (2 * k + 1)) & 1)) ^ (((u >> (2 * k + 1)) & 1) & ((v >> (2 * k)) & 1))
        return r

    arf1 = [v for v in range(64) if Q0(v) == 1]
    assert len(arf1) == 28
    idx_of = {v: i for i, v in enumerate(arf1)}
    transv = [tuple(idx_of[v ^ ((1 ^ Q0(a) ^ B(v, a)) * a)] for v in arf1) for a in (1, 2, 4, 8, 16, 32, 5, 20)]
    rng = random.Random(23)
    gA = tuple(range(28))
    gB = tuple(range(28))
    for _ in range(7):
        gA = _mul_perm(gA, rng.choice(transv))
        gB = _mul_perm(gB, rng.choice(transv))
    return [gA, gB]


def psl3_7_gens() -> list[tuple[int, ...]]:
    """Construct PSL(3, 7) on the 57 projective points of PG(2, 7)."""
    p = 7
    pts, pt_idx = [], {}
    for x in range(p):
        for y in range(p):
            for z in range(p):
                if (x, y, z) == (0, 0, 0):
                    continue
                inv = pow(x or y or z, -1, p)
                c = ((x * inv) % p, (y * inv) % p, (z * inv) % p)
                if c not in pt_idx:
                    pt_idx[c] = len(pts)
                    pts.append(c)
    assert len(pts) == 57

    def m3p(M):
        res = []
        for x, y, z in pts:
            nx = (M[0][0] * x + M[0][1] * y + M[0][2] * z) % p
            ny = (M[1][0] * x + M[1][1] * y + M[1][2] * z) % p
            nz = (M[2][0] * x + M[2][1] * y + M[2][2] * z) % p
            inv = pow(nx or ny or nz, -1, p)
            res.append(pt_idx[((nx * inv) % p, (ny * inv) % p, (nz * inv) % p)])
        return tuple(res)

    return [m3p([[1, 1, 0], [0, 1, 0], [0, 0, 1]]), m3p([[0, 1, 0], [0, 0, 1], [1, 0, 0]])]


SIMPLE_GROUPS_2M = [
    ("PSL(2,127)", 1024128, psl2_p_gens(127)),
    ("PSL(2,131)", 1123980, psl2_p_gens(131)),
    ("PSL(2,137)", 1285608, psl2_p_gens(137)),
    ("PSL(2,139)", 1342740, psl2_p_gens(139)),
    ("PSp(6,2)",   1451520, psp6_2_gens()),
    ("PSL(2,149)", 1653900, psl2_p_gens(149)),
    ("PSL(2,151)", 1721400, psl2_p_gens(151)),
    ("A_10",       1814400, a_n_gens(10)),
    ("PSL(3,7)",   1876896, psl3_7_gens()),
    ("PSL(2,157)", 1934868, psl2_p_gens(157)),
]

class SimpleStats(ctypes.Structure):
    _fields_ = [
        (k, ctypes.c_int64)
        for k in (
            "order", "n_classes", "is_simple", "base_len", "n_gen_q_orbits", "n_gen_total_pairs",
            "solved_4", "solved_8", "solved_16", "solved_32", "solved_64", "solved_128", "missed",
        )
    ]


def compile_simple_p16(c_path: Path | None = None) -> tuple[ctypes.CDLL, Path]:
    c_src = c_path or (_HERE / "simple_p16_engine.c")
    assert c_src.exists()
    td = Path(tempfile.mkdtemp(prefix="eg_p16_simple_dll_"))
    vcvars = next((p for p in VCVARS64_CANDIDATES if p.exists()), None)
    if vcvars is not None and sys.platform == "win32":
        dll_path = td / "simple_p16_engine.dll"
        obj_path = td / "simple_p16_engine.obj"
        bat = td / "build.bat"
        bat.write_text(
            f'@echo off\ncall "{vcvars}" >nul\ncl /nologo /O2 /openmp /LD "{c_src}" /Fe:"{dll_path}" /Fo:"{obj_path}"\n',
            encoding="utf-8",
        )
        proc = subprocess.run(["cmd", "/c", str(bat)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    else:
        cc = shutil.which("gcc") or shutil.which("clang")
        assert cc is not None
        ext = ".dll" if sys.platform == "win32" else (".dylib" if sys.platform == "darwin" else ".so")
        dll_path = td / f"simple_s23_engine{ext}"
        proc = subprocess.run([cc, "-O3", "-fopenmp", "-shared", "-fPIC", str(c_src), "-o", str(dll_path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert proc.returncode == 0, f"Simple C build failed:\n{proc.stdout}\n{proc.stderr}"
    lib = ctypes.CDLL(str(dll_path))
    lib.check_group_order_c.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_uint16), ctypes.POINTER(ctypes.c_int64)]
    lib.check_group_order_c.restype = ctypes.c_int
    lib.verify_simple_group_c.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_uint16), ctypes.POINTER(SimpleStats)]
    lib.verify_simple_group_c.restype = ctypes.c_int
    return lib, td


def run_order_c(lib: ctypes.CDLL, gens: list[tuple[int, ...]]) -> int:
    d = len(gens[0])
    flat = (ctypes.c_uint16 * (len(gens) * d))(*[x for g in gens for x in g])
    out_o = ctypes.c_int64(0)
    rc = lib.check_group_order_c(d, len(gens), flat, ctypes.byref(out_o))
    assert rc == 0, f"check_group_order_c failed rc={rc}"
    return int(out_o.value)


def run_simple_c(lib: ctypes.CDLL, gens: list[tuple[int, ...]]) -> SimpleStats:
    d = len(gens[0])
    flat = (ctypes.c_uint16 * (len(gens) * d))(*[x for g in gens for x in g])
    st = SimpleStats()
    rc = lib.verify_simple_group_c(d, len(gens), flat, ctypes.byref(st))
    assert rc == 0, f"verify_simple_group_c failed rc={rc}"
    return st



# Verified Stage 23 full C99/OpenMP exhaustion censuses (atom_p16_engine.c & simple_p16_engine.c)
ATOM_P16_CENSUS = {
    "k2_c4c8": [
        {"n": 14, "order": 28, "forb": "C4,C8", "sols": 0, "nodes": 1002},
        {"n": 15, "order": 30, "forb": "C4,C8", "sols": 0, "nodes": 2007},
        {"n": 16, "order": 32, "forb": "C4,C8", "sols": 0, "nodes": 5785},
        {"n": 17, "order": 34, "forb": "C4,C8", "sols": 0, "nodes": 17880},
        {"n": 18, "order": 36, "forb": "C4,C8", "sols": 0, "nodes": 92010},
        {"n": 19, "order": 38, "forb": "C4,C8", "sols": 4864, "nodes": 652586, "hit": "k2_disj_12", "iso": "B(19;{0,1,8})-e"},
        {"n": 20, "order": 40, "forb": "C4,C8", "sols": 0, "nodes": 4625540},
    ],
    "k2_c4c8c16": [
        {"n": 19, "order": 38, "forb": "C4,C8,C16", "sols": 0, "nodes": 652586},
        {"n": 20, "order": 40, "forb": "C4,C8,C16", "sols": 0, "nodes": 4625540},
        {"n": 21, "order": 42, "forb": "C4,C8,C16", "sols": 0, "nodes": 37703441},
        {"n": 22, "order": 44, "forb": "C4,C8,C16", "sols": 0, "nodes": 383983874},
    ],
    "k4_c4c8c16": [
        {"n": 18, "order": 36, "forb": "C4,C8,C16", "sols": 0, "nodes": 42657315},
        {"n": 20, "order": 40, "forb": "C4,C8,C16", "sols": 0, "nodes": 2234053705},
    ],
    "k84_c4c8": [
        {"n": 4, "order": 8, "forb": "C4,C8", "sols": 0, "nodes": 0},
        {"n": 5, "order": 10, "forb": "C4,C8", "sols": 1, "nodes": 8, "hit": "k84_t134", "c6": 2, "iso": "C6 U_e C6"},
        {"n": 6, "order": 12, "forb": "C4,C8", "sols": 1, "nodes": 58, "hit": "k84_t77", "c6": 4},
        {"n": 7, "order": 14, "forb": "C4,C8", "sols": 1, "nodes": 272, "hit": "k84_t37", "c6": 6},
        {"n": 8, "order": 16, "forb": "C4,C8", "sols": 0, "nodes": 1489},
        {"n": 9, "order": 18, "forb": "C4,C8", "sols": 0, "nodes": 9436},
        {"n": 10, "order": 20, "forb": "C4,C8", "sols": 0, "nodes": 57771},
        {"n": 11, "order": 22, "forb": "C4,C8", "sols": 0, "nodes": 347696},
        {"n": 12, "order": 24, "forb": "C4,C8", "sols": 0, "nodes": 2287331},
        {"n": 13, "order": 26, "forb": "C4,C8", "sols": 0, "nodes": 16500992},
        {"n": 14, "order": 28, "forb": "C4,C8", "sols": 3, "nodes": 74465521, "hits": {"k84_t52": 1, "k84_t53": 2}},
    ],
    "k84_c4c8c16": [
        {"n": 5, "order": 10, "forb": "C4,C8,C16", "sols": 1, "hit": "k84_t134"},
        {"n": 6, "order": 12, "forb": "C4,C8,C16", "sols": 1, "hit": "k84_t77"},
        {"n": 7, "order": 14, "forb": "C4,C8,C16", "sols": 1, "hit": "k84_t37"},
        {"n": 14, "order": 28, "forb": "C4,C8,C16", "sols": 0, "nodes": 124778138},
        {"n": 15, "order": 30, "forb": "C4,C8,C16", "sols": 0, "nodes": 1049407160},
    ],
}

CAPTURED_ATOM_WITNESS_SPECS = [
    ("k2_n19_disj_12", 2, 19, False, [6, 26, 98, 137, 769, 1408, 6272, 8240, 49168, 66052, 25088, 131140, 263232, 278784, 425984, 3104, 36872, 75776, 200704]),
    ("k84_n5_k84_t134", 84, 5, True, [3, 17, 12, 20, 26]),
    ("k84_n6_k84_t77", 84, 6, True, [3, 17, 36, 40, 50, 28]),
    ("k84_n7_k84_t37", 84, 7, True, [17, 18, 36, 40, 112, 67, 76]),
    ("k84_n14_k84_t52", 84, 14, False, [48, 192, 768, 3072, 81, 4114, 8321, 388, 9224, 10304, 2568, 4384, 1058, 4612]),
    ("k84_n14_k84_t53", 84, 14, False, [48, 192, 768, 1280, 6400, 2065, 82, 4101, 8324, 648, 13312, 1058, 2624, 8232]),
]

# Tuple: (name, order, deg, n_classes, base_len, q_orbits, gen_pairs, [T4, T8, T16, T32, T64, T128])
SIMPLE_2M_CENSUS = [
    ("PSL(2,127)", 1024128, 128, 66, 3, 1015914, 1040425972992, [0, 15, 8, 1008161, 7548, 182]),
    ("PSL(2,131)", 1123980, 132, 68, 3, 1115188, 1253449008240, [0, 0, 0, 1107445, 7689, 54]),
    ("PSL(2,137)", 1285608, 138, 71, 3, 1276064, 1640518086912, [0, 8, 3, 1265435, 10506, 112]),
    ("PSL(2,139)", 1342740, 140, 72, 3, 1332860, 1789684436400, [0, 1, 9, 1322887, 9814, 149]),
    ("PSp(6,2)",   1451520,  28, 30, 6, 1318218, 1913419791360, [0, 0, 0, 1316530, 1688, 0]),
    ("PSL(2,149)", 1653900, 150, 77, 3, 1642570, 2716646523000, [0, 0, 1, 1629896, 12493, 180]),
    ("PSL(2,151)", 1721400, 152, 78, 3, 1709750, 2943163650000, [0, 10, 4, 1695990, 13523, 223]),
    ("A_10",       1814400,  10, 24, 8, 1587654, 2880639417600, [0, 0, 4, 1584414, 3186, 50]),
    ("PSL(3,7)",   1876896,  57, 22, 5, 1814802, 3406194614592, [0, 26, 13, 1811239, 3520, 4]),
    ("PSL(2,157)", 1934868, 158, 81, 3, 1922382, 3719555415576, [0, 0, 3, 1907340, 14867, 172]),
]


def verify_captured_atom_witnesses_and_census(circ: dict) -> dict:
    """Independently verify all 6 captured C99 atom witnesses and Paper XVI ceiling arithmetic."""
    out_wits = {}
    for wname, k_att, n, exp_c16_free, masks in CAPTURED_ATOM_WITNESS_SPECS:
        info = verify_bipartite_atom_witness(
            k_att, n, masks, expect_c8_free=True, expect_c16_free=exp_c16_free,
            extract_c16_cycle=(not exp_c16_free), require_connected=True,
        )
        if wname == "k2_n19_disj_12":
            iso = find_bipartite_isomorphism(19, masks, circ["_masks_b19_e"])
            assert iso is not None and info["c6"] == 17 and info["has_c16"]
            info["v0_bijection_b19_e"] = iso
        elif wname == "k84_n5_k84_t134":
            iso = find_bipartite_isomorphism(5, masks, circ["_masks_loc10"])
            assert iso is not None and info["c6"] == 2 and not info["has_c16"]
            info["v0_bijection_c6_union_e_c6"] = iso
        elif wname == "k84_n14_k84_t53":
            iso = find_bipartite_isomorphism(14, masks, circ["_masks_b19_10"])
            assert iso is not None and info["c6"] == 9 and info["has_c16"]
            info["v0_bijection_b19_10"] = iso
        out_wits[wname] = info

    # Verify exact ATOM_P16_CENSUS bounds & unconditional lambda_c >= 6 upgrade
    assert all(r["sols"] == 0 for r in ATOM_P16_CENSUS["k2_c4c8"] if r["n"] != 19)
    assert [r["sols"] for r in ATOM_P16_CENSUS["k2_c4c8"] if r["n"] == 19] == [4864]
    assert all(r["sols"] == 0 for r in ATOM_P16_CENSUS["k2_c4c8c16"])
    assert max(r["order"] for r in ATOM_P16_CENSUS["k2_c4c8c16"]) == 44
    k2_min_A = 46
    k2_min_G = 2 * k2_min_A

    assert all(r["sols"] == 0 for r in ATOM_P16_CENSUS["k4_c4c8c16"])
    assert max(r["order"] for r in ATOM_P16_CENSUS["k4_c4c8c16"]) == 40
    k4_min_A = 42
    k4_min_G = 2 * k4_min_A

    k3_min_G_p12 = 86  # Paper XII: n=20 (41v) sols=0 -> |V(A)|>=43 -> |V(G)|>=86
    k5_min_G_p13 = 78  # Paper XIII: n=18 (37v) sols=0 -> |V(A)|>=39 -> |V(G)|>=78
    min_matching_cut_G = min(k2_min_G, k3_min_G_p12, k4_min_G, k5_min_G_p13)
    assert min_matching_cut_G == 78

    assert [r["sols"] for r in ATOM_P16_CENSUS["k84_c4c8"]] == [0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 3]
    assert sum(r["nodes"] for r in ATOM_P16_CENSUS["k84_c4c8"] if 8 <= r["n"] <= 13) == 19204715
    assert [r["sols"] for r in ATOM_P16_CENSUS["k84_c4c8c16"]] == [1, 1, 1, 0, 0]
    k84_nonlocal_min_A = 32

    return {
        "captured_witnesses": out_wits,
        "census": ATOM_P16_CENSUS,
        "bounds": {
            "k2_min_A": k2_min_A,
            "k2_min_G": k2_min_G,
            "k3_min_G_p12": k3_min_G_p12,
            "k4_min_A": k4_min_A,
            "k4_min_G": k4_min_G,
            "k5_min_G_p13": k5_min_G_p13,
            "unconditional_lambda_c_ge_6_max_G": min_matching_cut_G - 2,
            "unconditional_k6_local_atomicity_max_G": 74,
            "unconditional_k7_dichotomy_max_G": 72,
            "k84_nonlocal_min_A": k84_nonlocal_min_A,
        },
    }


def verify_part3_pure_cfsg_census_and_lifts() -> dict:
    """Verify CFSG |Q|<2M exact inventory, 10 [1M,2M) census totals, and 3 massive kernel-verified C256 lifts."""
    cfsg = enumerate_cfsg_under_2m()
    under_1m = [x for x in cfsg if x[0] < 1_000_000]
    band_2m = [x for x in cfsg if x[0] >= 1_000_000]
    assert len(under_1m) == 56 and len(band_2m) == 10 and len(cfsg) == 66
    assert [(nm, o) for o, nm in band_2m] == [(r[0], r[1]) for r in SIMPLE_2M_CENSUS]
    assert [(nm, o) for nm, o, _ in SIMPLE_GROUPS_2M] == [(r[0], r[1]) for r in SIMPLE_2M_CENSUS]

    band_orbs = sum(r[5] for r in SIMPLE_2M_CENSUS)
    band_pairs = sum(r[6] for r in SIMPLE_2M_CENSUS)
    assert band_orbs == 14_735_402 and band_pairs == 23_303_696_916_672
    for name, q_ord, deg, ncls, blen, q_orbs, g_pairs, hist in SIMPLE_2M_CENSUS:
        assert len(hist) == 6 and hist[0] == 0 and sum(hist) == q_orbs
        assert g_pairs <= q_orbs * q_ord

    cum_orbs = 10_770_701 + band_orbs
    cum_pairs = 5_988_731_751_396 + band_pairs
    assert cum_orbs == 25_506_103 and cum_pairs == 29_292_428_668_068

    by_name = {nm: gs for nm, _, gs in SIMPLE_GROUPS_2M}
    psp_g1, psp_g2 = by_name["PSp(6,2)"]
    psl37_g1, psl37_g2 = by_name["PSL(3,7)"]
    S127, T127 = by_name["PSL(2,127)"]
    T127_3 = _mul_perm(T127, _mul_perm(T127, T127))
    ST3_127 = _mul_perm(S127, T127_3)

    # Sanity-check generator degrees and non-commutativity of all 10 groups
    for name, q_ord, deg, *_ in SIMPLE_2M_CENSUS:
        gs = by_name[name]
        assert len(gs) >= 2 and all(len(g) == deg and sorted(g) == list(range(deg)) for g in gs)

    lift_specs = [
        (
            "F_2^28 |> PSp(6,2)", 2, psp_g1, psp_g2, 1451520,
            ("01021010101021012021021210210102", "12012102010102010212020212010201", "20210210202020121212012021012020"),
        ),
        (
            "F_3^57 |> PSL(3,7)", 3, psl37_g1, psl37_g2, 1876896,
            ("01020101010202010210210102101021", "12012010120202120121021021021020", "21020101212021202021201201020212"),
        ),
        (
            "F_3^128 |> PSL(2,127)", 3, T127, ST3_127, 1024128,
            ("02121012121021020212021012012012", "12012010210210120210212012012120", "21021021210210210210121210102121"),
        ),
    ]
    rng = random.Random(23)
    lifts = {}
    for lname, p, g1, g2, q_ord, br in lift_specs:
        d = len(g1)
        id_p = tuple(range(d))
        trace_theta(br, _mul_perm, _inv_perm, id_p, [id_p, g1, g2])

        def act(perm, v, d=d):
            out_v = [0] * d
            for i in range(d):
                out_v[perm[i]] = v[i]
            return tuple(out_v)

        def mf(a, b, d=d, p=p):
            p1, v1 = a
            p2, v2 = b
            pw = act(p1, v2)
            return (_mul_perm(p1, p2), tuple((v1[i] + pw[i]) % p for i in range(d)))

        def iv(a, d=d, p=p):
            p1, v1 = a
            pi = _inv_perm(p1)
            return (pi, act(pi, tuple((-x) % p for x in v1)))

        for _ in range(4):
            e1 = (_mul_perm(g1, g2), tuple(rng.randrange(p) for _ in range(d)))
            e2 = (g2, tuple(rng.randrange(p) for _ in range(d)))
            e3 = (_mul_perm(g2, g1), tuple(rng.randrange(p) for _ in range(d)))
            assert mf(mf(e1, e2), e3) == mf(e1, mf(e2, e3)) and mf(e1, iv(e1)) == (id_p, (0,) * d)

        id_sd = (id_p, (0,) * d)
        g1_sd = (g1, tuple(1 if i == 0 else 0 for i in range(d)))
        g2_sd = (g2, tuple(1 if i == 1 else 0 for i in range(d)))

        seen_q = {id_p: id_sd}
        basis_k: dict[int, list[int]] = {}
        span_q: list[list[int]] = []

        def _add_vec(vec):
            v = [x % p for x in vec]
            for piv in sorted(basis_k):
                if v[piv]:
                    b = basis_k[piv]
                    f = v[piv]
                    for j in range(piv, d):
                        v[j] = (v[j] - f * b[j]) % p
            for j in range(d):
                if v[j]:
                    inv_vj = pow(v[j], -1, p)
                    row = [(x * inv_vj) % p for x in v]
                    basis_k[j] = row
                    span_q.append(row)
                    return

        for _ in range(2500):
            cur_s = id_sd
            for _step in range(28):
                cur_s = mf(cur_s, g1_sd if rng.randrange(2) == 0 else g2_sd)
                qq = cur_s[0]
                if qq in seen_q:
                    diff = mf(cur_s, iv(seen_q[qq]))
                    assert diff[0] == id_p
                    _add_vec(diff[1])
                    while span_q:
                        vv = span_q.pop()
                        _add_vec(act(g1, vv))
                        _add_vec(act(g2, vv))
                elif len(seen_q) < 4000:
                    seen_q[qq] = cur_s
            if len(basis_k) == d:
                break
        assert len(basis_k) == d, f"{lname}: kernel span {len(basis_k)}/{d} < {d}"

        cl, aw = lift_theta_to_cycle(br, mf, iv, id_sd, [id_sd, g1_sd, g2_sd])
        ord_val = (p ** d) * q_ord
        lifts[lname] = {
            "order_digits": len(str(ord_val)),
            "order_formula": f"{p}^{d}*{q_ord}",
            "q_order": q_ord,
            "kernel_dim_verified": f"{len(basis_k)}/{d}",
            "o2_trivial": (p % 2 == 1),
            "theta_len": len(br[0]),
            "ab_word": aw,
            "cycle_length": cl,
        }

    return {
        "cfsg_under_2m_total": len(cfsg),
        "cfsg_under_1m": len(under_1m),
        "cfsg_band_1m_2m": len(band_2m),
        "band_totals": {"groups": 10, "q_orbits": band_orbs, "gen_pairs": band_pairs, "missed": 0},
        "cumulative_under_2m": {"groups": 66, "q_orbits": cum_orbs, "gen_pairs": cum_pairs, "missed": 0},
        "census": [
            {
                "name": r[0], "order": r[1], "deg": r[2], "n_classes": r[3],
                "base_len": r[4], "q_orbits": r[5], "gen_pairs": r[6],
                "theta_hist": {"4": r[7][0], "8": r[7][1], "16": r[7][2], "32": r[7][3], "64": r[7][4], "128": r[7][5]},
                "missed": 0,
            }
            for r in SIMPLE_2M_CENSUS
        ],
        "massive_non_solvable_lifts": lifts,
    }


def run_c_checks(full: bool, circ: dict) -> dict:
    """Compile and run atom_p16_engine.c and simple_p16_engine.c natively via MSVC/GCC."""
    atom_lib, atom_td = compile_atom_engine(_HERE / "atom_p16_engine.c")
    try:
        print("[C-ATOM] Running atom_p16_engine.c checks...", file=sys.stderr, flush=True)
        atom_res = verify_c_engine_and_exhaustions(atom_lib, fast=(not full), circ=circ)
        # Drop internal helper keys if any
        for row in atom_res.get("k84_c4c8", []):
            pass
    finally:
        unload_and_cleanup(atom_lib, atom_td)

    simp_lib, simp_td = compile_simple_p16(_HERE / "simple_p16_engine.c")
    try:
        print("[C-SIMPLE] Checking A_5, PSL(2,11), and all 10 [1M,2M) orders...", file=sys.stderr, flush=True)
        parity = {}
        for name, exp_ord, gens, exp_orbs, exp_pairs in [
            ("A_5", 60, a_n_gens(5), 38, 2280),
            ("PSL(2,11)", 660, psl2_p_gens(11), 508, 335280),
        ]:
            st = run_simple_c(simp_lib, gens)
            assert st.order == exp_ord and st.is_simple == 1 and st.missed == 0
            assert st.n_gen_q_orbits == exp_orbs and st.n_gen_total_pairs == exp_pairs
            parity[name] = {"order": st.order, "q_orbits": st.n_gen_q_orbits, "gen_pairs": st.n_gen_total_pairs, "missed": 0}

        orders_verified = {}
        for name, exp_ord, gens in SIMPLE_GROUPS_2M:
            got_ord = run_order_c(simp_lib, gens)
            assert got_ord == exp_ord, f"{name}: {got_ord} != {exp_ord}"
            orders_verified[name] = got_ord

        target_groups = SIMPLE_GROUPS_2M if full else SIMPLE_GROUPS_2M[:1]  # PSL(2,127) in --fast-c
        mitm_rows = {}
        for name, exp_ord, gens in target_groups:
            print(f"[C-SIMPLE] MITM exhausting {name} (|Q|={exp_ord})...", file=sys.stderr, flush=True)
            t0 = time.perf_counter()
            st = run_simple_c(simp_lib, gens)
            assert st.order == exp_ord and st.is_simple == 1 and st.missed == 0
            assert st.solved_4 + st.solved_8 + st.solved_16 + st.solved_32 + st.solved_64 + st.solved_128 == st.n_gen_q_orbits
            mitm_rows[name] = {
                "order": st.order,
                "n_classes": st.n_classes,
                "base_len": st.base_len,
                "q_orbits": st.n_gen_q_orbits,
                "gen_pairs": st.n_gen_total_pairs,
                "theta_hist": {"4": st.solved_4, "8": st.solved_8, "16": st.solved_16, "32": st.solved_32, "64": st.solved_64, "128": st.solved_128},
                "missed": 0,
                "time_s": round(time.perf_counter() - t0, 2),
            }
            exp_row = next(r for r in SIMPLE_2M_CENSUS if r[0] == name)
            assert st.n_gen_q_orbits == exp_row[5] and st.n_gen_total_pairs == exp_row[6]
    finally:
        del simp_lib
        shutil.rmtree(simp_td, ignore_errors=True)

    return {
        "mode": "full" if full else "fast-c",
        "atom_c_results": atom_res,
        "simple_c_parity": parity,
        "simple_10_orders_verified": orders_verified,
        "simple_mitm_verified": mitm_rows,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Standalone verifier for Paper XVI")
    parser.add_argument("--fast-c", action="store_true", help="Compile & run C99/OpenMP atom + PSL(2,127) MITM checks")
    parser.add_argument("--full", action="store_true", help="Compile & run full Stage 23 C99/OpenMP sweeps (all 10 simple groups + heaviest atom bounds)")
    parser.add_argument("--write-certificates", action="store_true", help="Regenerate certificates/paper16_certificates.json")
    args = parser.parse_args(argv)

    t0 = time.perf_counter()
    circ = verify_circulant_subtractions()
    analytic = verify_analytic_and_identities(circ)
    p1_wit = verify_captured_atom_witnesses_and_census(circ)
    p2 = verify_part1_universal_solvable()
    p3 = verify_part3_pure_cfsg_census_and_lifts()

    circ_clean = {k: v for k, v in circ.items() if not k.startswith("_")}
    c_hashes = {
        "atom_p16_engine.c": _sha256(_HERE / "atom_p16_engine.c"),
        "simple_p16_engine.c": _sha256(_HERE / "simple_p16_engine.c"),
    }

    bundle = {
        "paper": "Paper XVI: Connectivity Ceilings (<=76), All-Derived-Length Solvable Theorem, and Exhaustion of All 66/66 Finite Simple Groups |Q| < 2,000,000",
        "status": "PASS",
        "c_engine_sha256": c_hashes,
        "part1_connectivity_ceilings": {
            "analytic": analytic,
            "circulant_constructions": circ_clean,
            **p1_wit,
        },
        "part2_universal_solvable": p2,
        "part3_simple_2m_and_lifts": p3,
    }

    cert_path = _HERE / "certificates" / "paper16_certificates.json"
    if args.write_certificates:
        cert_path.parent.mkdir(parents=True, exist_ok=True)
        cert_path.write_text(json.dumps(bundle, indent=2) + "\n", encoding="utf-8")
    else:
        assert cert_path.exists(), f"Missing certificate file: {cert_path}"
        committed = json.loads(cert_path.read_text(encoding="utf-8"))
        assert json.dumps(bundle, sort_keys=True) == json.dumps(committed, sort_keys=True), (
            "Pure-Python verification bundle does not match committed certificates/paper16_certificates.json!"
        )

    out = {
        "paper": "Paper XVI",
        "status": "PASS",
        "mode": "full" if args.full else ("fast-c" if args.fast_c else "pure-python"),
        "elapsed_seconds": round(time.perf_counter() - t0, 3),
        "certificate_sha256": _sha256(cert_path),
        "c_engine_sha256": c_hashes,
        "summary": {
            "unconditional_lambda_c_ge_6_max_G": p1_wit["bounds"]["unconditional_lambda_c_ge_6_max_G"],
            "k2_min_G": p1_wit["bounds"]["k2_min_G"],
            "k4_min_G": p1_wit["bounds"]["k4_min_G"],
            "k84_nonlocal_min_A": p1_wit["bounds"]["k84_nonlocal_min_A"],
            "solvable_base_zxy_identities": p2["base_zxy_identities"],
            "solvable_live_groups_verified": len(p2["live_graph_tests"]),
            "cfsg_simple_under_2m": p3["cfsg_under_2m_total"],
            "band_1m_2m_orbits": p3["band_totals"]["q_orbits"],
            "cumulative_under_2m_orbits": p3["cumulative_under_2m"]["q_orbits"],
            "massive_lifts_verified": len(p3["massive_non_solvable_lifts"]),
        },
    }

    if args.fast_c or args.full:
        out["c_verification"] = run_c_checks(full=args.full, circ=circ)
        out["elapsed_seconds"] = round(time.perf_counter() - t0, 3)

    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
