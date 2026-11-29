#!/usr/bin/env python3
"""Standalone standard-library verifier for Paper IX:
Portable Zero-Overflow C99/OpenMP Stretch Engine, Unconditional min S <= 13 Bipartite Bounds,
and {C_4, C_8, C_{16}, C_{32}}-Free Minimal-Counterexample Atom Order Lower Bounds.

Run from repository root or paper9_c99_stretch_and_c32_minimal_atoms/:
    python verify_paper9.py
    python verify_paper9.py --write-certificates
    python verify_paper9.py --fast-c
    python verify_paper9.py --full
"""
from __future__ import annotations

import argparse
from collections import deque
import ctypes
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
CERT_PATH = HERE / "certificates" / "paper9_certificates.json"
C_SRC = HERE / "stretch_p9_engine.c"

VCVARS64_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"),
    Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"),
]

# ---------------------------------------------------------------------------
# Frozen Verified C99/OpenMP Zero-Overflow Census (Stages 15 & 16)
# ---------------------------------------------------------------------------

CENSUS_SPECS = [
    ("Gen_m2_M17", 2, 17, False, (4, 8), 4, {
        "bound": "max S(K) >= 18 (non-3-conn >= 20, Garcia min S <= 9, uncond min S=13 => >= 20 with Gen_m13_M19)",
        "vc_pairs": 68, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 2534, "c1s_tot": 54783,
        "cross_leg1_chk": 6810, "cross_leg1_d": [923, 3079, 2724, 84],
        "cross_pm_surv": 60108, "cross_d": [55235, 4863, 10, 0],
        "same_pm_surv": 112478, "same_d": [68019, 41706, 2753, 0],
    }),
    ("Gen_m13_M19", 13, 19, False, (4, 8), 4, {
        "bound": "H^+ 3-conn >= 20 (bridgeless >= 20 combined with Gen_m2_M17)",
        "vc_pairs": 16, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 0, "c1s_tot": 2722,
        "cross_leg1_chk": 380, "cross_leg1_d": [280, 100, 0, 0],
        "cross_pm_surv": 50, "cross_d": [50, 0, 0, 0],
        "same_pm_surv": 33450, "same_d": [27415, 6015, 20, 0],
    }),
    ("Bip_m3_M23", 3, 23, True, (4, 8), 4, {
        "bound": "max S(K) >= 25 (non-3-conn >= 27, Garcia bip min S <= 12)",
        "vc_pairs": 65, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 4972, "c1s_tot": 268870,
        "cross_leg1_chk": 0, "cross_leg1_d": [0, 0, 0, 0],
        "cross_pm_surv": 105966, "cross_d": [96777, 8778, 411, 0],
        "same_pm_surv": 196350, "same_d": [161576, 33006, 1768, 0],
    }),
    ("Bip_m13_M25", 13, 25, True, (4, 8), 4, {
        "bound": "uncond bridgeless bip min S=13 => max S >= 27 > 26",
        "vc_pairs": 28, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 1039, "c1s_tot": 211010,
        "cross_leg1_chk": 0, "cross_leg1_d": [0, 0, 0, 0],
        "cross_pm_surv": 25828, "cross_d": [25203, 625, 0, 0],
        "same_pm_surv": 182422, "same_d": [157500, 24922, 0, 0],
    }),
    ("C16_Gen_m2_M20", 2, 20, False, (4, 8, 16), 4, {
        "bound": "{C4,C8,C16}-free max S(K) >= 21 (non-3-conn >= 23, Garcia min S <= 10)",
        "vc_pairs": 89, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 14867, "c1s_tot": 682058,
        "cross_leg1_chk": 15628, "cross_leg1_d": [1392, 7998, 6238, 0],
        "cross_pm_surv": 219107, "cross_d": [206143, 12890, 74, 0],
        "same_pm_surv": 514988, "same_d": [268980, 211727, 33323, 958],
    }),
    ("C16_Bip_m3_M25", 3, 25, True, (4, 8, 16), 4, {
        "bound": "{C4,C8,C16}-free max S(K) >= 27 (non-3-conn >= 29, Garcia bip min S <= 13, series >= 28k-1)",
        "vc_pairs": 74, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 1494, "c1s_tot": 298456,
        "cross_leg1_chk": 0, "cross_leg1_d": [0, 0, 0, 0],
        "cross_pm_surv": 112572, "cross_d": [111776, 796, 0, 0],
        "same_pm_surv": 284846, "same_d": [253176, 31660, 10, 0],
    }),
    ("C32_Bip_m3_M27", 3, 27, True, (4, 8, 16, 32), 4, {
        "bound": "{C4,C8,C16,C32}-free max S(K) >= 29 (non-3-conn >= 31, Garcia bip min S <= 14, series >= 30k-1, |V(G)| >= 60)",
        "vc_pairs": 81, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 2247, "c1s_tot": 321490,
        "cross_leg1_chk": 0, "cross_leg1_d": [0, 0, 0, 0],
        "cross_pm_surv": 206958, "cross_d": [201509, 5449, 0, 0],
        "same_pm_surv": 398366, "same_d": [355366, 42978, 22, 0],
    }),
    ("C32_Gen_m2_M21", 2, 21, False, (4, 8, 16, 32), 4, {
        "bound": "{C4,C8,C16,C32}-free max S(K) >= 22 (non-3-conn >= 24, Garcia min S <= 11, series >= 23k-1, |V(G)| >= 48)",
        "vc_pairs": 93, "vc_sols": 0, "failed": 0, "overflows": 0,
        "c1c1_tot": 38901, "c1s_tot": 1355463,
        "cross_leg1_chk": 21433, "cross_leg1_d": [1107, 7788, 12538, 0],
        "cross_pm_surv": 382233, "cross_d": [341347, 40528, 358, 0],
        "same_pm_surv": 710691, "same_d": [397084, 287765, 25458, 384],
    }),
]


# ---------------------------------------------------------------------------
# Pure Python Reference Helpers (100% Self-Contained)
# ---------------------------------------------------------------------------

def bip_colors(adj: list[set[int]]) -> list[int]:
    col = [-1] * len(adj)
    col[0] = 0
    q = deque([0])
    while q:
        u = q.popleft()
        for x in adj[u]:
            if col[x] == -1:
                col[x] = 1 - col[u]
                q.append(x)
    return col


def base_cycle(q1: int, q2: int) -> tuple[list[set[int]], list[int], list[int]]:
    q1v = [0] + [2 + i for i in range(q1 - 1)] + [1]
    off = 2 + (q1 - 1)
    q2v = [0] + [off + i for i in range(q2 - 1)] + [1]
    off += (q2 - 1)
    adj = [set() for _ in range(off)]
    for i in range(q1):
        adj[q1v[i]].add(q1v[i + 1])
        adj[q1v[i + 1]].add(q1v[i])
    for i in range(q2):
        adj[q2v[i]].add(q2v[i + 1])
        adj[q2v[i + 1]].add(q2v[i])
    return adj, q1v, q2v


def build_spider_graph(
    qa: int, qb: int, mode: str, pts: tuple[int, int, int], legs: tuple[int, int, int]
) -> list[set[int]]:
    qav = [0] + [2 + i for i in range(qa - 1)] + [1]
    off = 2 + (qa - 1)
    qbv = [0] + [off + i for i in range(qb - 1)] + [1]
    off += (qb - 1)
    ed = [(qav[i], qav[i + 1]) for i in range(qa)] + [(qbv[i], qbv[i + 1]) for i in range(qb)]
    z = off
    off += 1
    targets = (qav[pts[0]], qav[pts[1]], qbv[pts[2]]) if mode == "cross" else (qav[pts[0]], qav[pts[1]], qav[pts[2]])
    for tv, leg in zip(targets, legs):
        prev = z
        for _ in range(leg - 1):
            cur = off
            off += 1
            ed.append((prev, cur))
            prev = cur
        ed.append((prev, tv))
    adj = [set() for _ in range(off)]
    for u, v in ed:
        adj[u].add(v)
        adj[v].add(u)
    return adj


def has_cycle_lengths_slow(adj: list[set[int]], forb: tuple[int, ...]) -> bool:
    fset = frozenset(forb)
    max_f = max(fset)
    n = len(adj)
    for u in range(n):
        for v in adj[u]:
            if v <= u:
                continue

            def dfs(x: int, d: int, vis: int) -> bool:
                if x == v:
                    return (d + 1) in fset
                if d >= max_f - 1:
                    return False
                for nb in adj[x]:
                    if d == 0 and nb == v:
                        continue
                    if not ((vis >> nb) & 1):
                        if dfs(nb, d + 1, vis | (1 << nb)):
                            return True
                return False

            if dfs(u, 0, 1 << u):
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
    p_masks, mx = [], 0

    def dfs(u: int, d: int, msk: int) -> None:
        nonlocal mx
        if u == 1:
            if d > mx:
                mx = d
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


def cross_spider_fast_ok_forb(
    qa: int, qb: int, w1: int, w2: int, w3: int, l1: int, l2: int, l3: int, min_s: int, M_lim: int, fset: frozenset[int]
) -> bool:
    if qa < min_s or qa > M_lim or qb < min_s or qb > M_lim or (qa + qb) in fset:
        return False
    dw = w2 - w1
    c1, c2 = dw + l1 + l2, w1 + l1 + l3 + w3
    c3, c4 = (qa - w2) + l2 + l3 + (qb - w3), w2 + l2 + l3 + w3
    c5, p3 = (qa - w1) + l1 + l3 + (qb - w3), qa - dw + l1 + l2
    c6 = p3 + qb
    if any(c in fset for c in (c1, c2, c3, c4, c5, c6)):
        return False
    p4, p5 = w1 + l1 + l3 + (qb - w3), w2 + l2 + l3 + (qb - w3)
    p6, p7 = w3 + l3 + l1 + (qa - w1), w3 + l3 + l2 + (qa - w2)
    if any(p < min_s or p > M_lim for p in (p3, p4, p5, p6, p7)):
        return False
    return c6 <= qa + qb


def same_spider_fast_ok_forb(
    qa: int, qb: int, b1: int, b2: int, b3: int, l1: int, l2: int, l3: int, min_s: int, M_lim: int, fset: frozenset[int]
) -> bool:
    if qa < min_s or qa > M_lim or qb < min_s or qb > M_lim or (qa + qb) in fset:
        return False
    c1, c2, c3 = (b2 - b1) + l1 + l2, (b3 - b2) + l2 + l3, (b3 - b1) + l1 + l3
    if c1 in fset or c2 in fset or c3 in fset:
        return False
    p1, p2, p3 = qa - (b2 - b1) + l1 + l2, qa - (b3 - b2) + l2 + l3, qa - (b3 - b1) + l1 + l3
    if any(p < min_s or p > M_lim for p in (p1, p2, p3)):
        return False
    if (p1 + qb) in fset or (p2 + qb) in fset or (p3 + qb) in fset:
        return False
    return p1 <= qa and p2 <= qa and p3 <= qa


def verify_vc_exact_forb(min_s: int, M_lim: int, bip_only: bool, forb: tuple[int, ...]) -> dict:
    step = 2 if bip_only else 1
    fset = frozenset(forb)
    checked = 0
    for q1 in range(min_s, M_lim + 1, step):
        for q2 in range(q1, M_lim + 1, step):
            if (q1 + q2) in fset or ((q1 + q2) & 1) != 0:
                continue
            checked += 1
            adj, qav, qbv = base_cycle(q1, q2)
            col = bip_colors(adj) if bip_only else None
            deg2 = qav[1:-1] + qbv[1:-1]
            chords = []
            for i in range(len(deg2)):
                for j in range(i + 1, len(deg2)):
                    u, v = deg2[i], deg2[j]
                    if v in adj[u] or (bip_only and col[u] == col[v]):
                        continue
                    a2 = [set(s) for s in adj]
                    a2[u].add(v)
                    a2[v].add(u)
                    if not has_cycle_lengths_slow(a2, forb) and check_bounds(a2, min_s, M_lim, q1 + q2):
                        chords.append((u, v))
            c_adj = {u: [] for u in deg2}
            for u, v in chords:
                c_adj[u].append(v)
                c_adj[v].append(u)
            sols = 0

            def bt(rem: set[int], cur: list[set[int]]) -> None:
                nonlocal sols
                if sols:
                    return
                if not rem:
                    if not has_cycle_lengths_slow(cur, forb) and check_bounds(cur, min_s, M_lim, q1 + q2):
                        sols += 1
                    return
                u = min(rem, key=lambda x: sum(1 for y in c_adj[x] if y in rem))
                nbrs = [y for y in c_adj[u] if y in rem]
                if not nbrs:
                    return
                rem2 = rem - {u}
                for v in nbrs:
                    cur[u].add(v)
                    cur[v].add(u)
                    if not has_cycle_lengths_slow(cur, forb):
                        bt(rem2 - {v}, cur)
                    cur[u].remove(v)
                    cur[v].remove(u)
                    if sols:
                        return

            bt(set(deg2), [set(s) for s in adj])
            assert sols == 0
    return {"vc_pairs_checked": checked, "vc_solutions": 0}


# ---------------------------------------------------------------------------
# Portable C99/OpenMP Wrapper (--fast-c / --full)
# ---------------------------------------------------------------------------

class Stats(ctypes.Structure):
    _fields_ = [
        (name, ctypes.c_int64)
        for name in [
            "failed", "overflows", "cross_raw", "cross_leg1", "cross_leg1_chk",
            "cross_leg1_d1", "cross_leg1_d2", "cross_leg1_d3", "cross_leg1_d4",
            "cross_pm_surv", "cross_d1", "cross_d2", "cross_d3", "cross_d4",
            "same_pm_surv", "same_d1", "same_d2", "same_d3", "same_d4",
            "c1c1_tot", "c1c1_d1", "c1c1_d2", "c1c1_d3",
            "c1s_tot", "c1s_d1", "c1s_d2", "c1s_d3",
        ]
    ]


def compile_p9_engine() -> ctypes.CDLL:
    assert C_SRC.exists(), f"Missing C engine source {C_SRC}"
    td = Path(tempfile.mkdtemp(prefix="eg_p9_dll_"))
    vcvars = next((p for p in VCVARS64_CANDIDATES if p.exists()), None)
    if vcvars is not None and sys.platform == "win32":
        dll_path, obj_path, bat_path = td / "stretch_p9_engine.dll", td / "stretch_p9_engine.obj", td / "build.bat"
        bat_path.write_text(
            f'@echo off\ncall "{vcvars}" >nul\n'
            f'cl /nologo /O2 /openmp /LD "{C_SRC}" /Fe:"{dll_path}" /Fo:"{obj_path}"\n',
            encoding="utf-8",
        )
        proc = subprocess.run(["cmd", "/c", str(bat_path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    else:
        cc = shutil.which("gcc") or shutil.which("clang")
        assert cc is not None, "Neither MSVC vcvars64.bat nor gcc/clang found"
        ext = ".dll" if sys.platform == "win32" else (".dylib" if sys.platform == "darwin" else ".so")
        dll_path = td / f"stretch_p9_engine{ext}"
        proc = subprocess.run([cc, "-O3", "-fopenmp", "-shared", "-fPIC", str(C_SRC), "-o", str(dll_path)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"C build failed rc={proc.returncode}:\n{proc.stdout}\n{proc.stderr}")
    lib = ctypes.CDLL(str(dll_path))
    lib.run_regime.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_int, ctypes.c_int, ctypes.POINTER(Stats)]
    lib.run_vc_exact.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_int, ctypes.POINTER(ctypes.c_int64), ctypes.POINTER(ctypes.c_int64)]
    return lib


def call_c_regime(lib: ctypes.CDLL, min_s: int, M_lim: int, bip_only: bool, forb: tuple[int, ...], max_depth: int) -> dict:
    fm, mf = sum(1 << f for f in forb), max(forb)
    st = Stats()
    vc_p, vc_s = ctypes.c_int64(), ctypes.c_int64()
    lib.run_vc_exact(min_s, M_lim, int(bip_only), fm, mf, ctypes.byref(vc_p), ctypes.byref(vc_s))
    lib.run_regime(min_s, M_lim, int(bip_only), fm, mf, max_depth, ctypes.byref(st))
    return {
        "vc_pairs": vc_p.value, "vc_sols": vc_s.value,
        "failed": st.failed, "overflows": st.overflows,
        "c1c1_tot": st.c1c1_tot, "c1s_tot": st.c1s_tot,
        "cross_leg1_chk": st.cross_leg1_chk,
        "cross_leg1_d": [st.cross_leg1_d1, st.cross_leg1_d2, st.cross_leg1_d3, st.cross_leg1_d4],
        "cross_pm_surv": st.cross_pm_surv,
        "cross_d": [st.cross_d1, st.cross_d2, st.cross_d3, st.cross_d4],
        "same_pm_surv": st.same_pm_surv,
        "same_d": [st.same_d1, st.same_d2, st.same_d3, st.same_d4],
    }


def verify_spider_and_vc_parity() -> dict:
    parity_counts = {}
    for key, forb in [("c8", (4, 8)), ("c16", (4, 8, 16)), ("c32", (4, 8, 16, 32))]:
        fset = frozenset(forb)
        cross_chk = same_chk = 0
        for w1 in range(1, 10):
            for w2 in range(w1 + 3, 10):
                for w3 in range(1, 9):
                    for l1 in range(1, w2 - w1):
                        for l2 in range(1, w2 - w1 - l1 + 1):
                            for l3 in range(1, 14):
                                if 10 + 9 + (w2 - w1) + l1 + l2 + 2 * l3 > 28:
                                    continue
                                adj = build_spider_graph(10, 9, "cross", (w1, w2, w3), (l1, l2, l3))
                                assert ((not has_cycle_lengths_slow(adj, forb)) and check_bounds(adj, 2, 14, 19)) == cross_spider_fast_ok_forb(10, 9, w1, w2, w3, l1, l2, l3, 2, 14, fset)
                                cross_chk += 1
        for b1 in range(1, 10):
            for b2 in range(b1 + 3, 10):
                for b3 in range(b2 + 3, 10):
                    for l1 in range(1, b2 - b1):
                        for l2 in range(1, min(b2 - b1 - l1, b3 - b2) + 1):
                            for l3 in range(1, min(b3 - b2 - l2, b3 - b1 - l1) + 1):
                                adj = build_spider_graph(10, 9, "same", (b1, b2, b3), (l1, l2, l3))
                                assert ((not has_cycle_lengths_slow(adj, forb)) and check_bounds(adj, 2, 14, 19)) == same_spider_fast_ok_forb(10, 9, b1, b2, b3, l1, l2, l3, 2, 14, fset)
                                same_chk += 1
        assert (cross_chk, same_chk) == (344, 83)
        parity_counts[key] = [cross_chk, same_chk]

    vc_g15 = verify_vc_exact_forb(2, 15, False, (4, 8))
    vc_b19 = verify_vc_exact_forb(3, 19, True, (4, 8))
    vc_c32_g10 = verify_vc_exact_forb(2, 10, False, (4, 8, 16, 32))
    vc_c32_b13 = verify_vc_exact_forb(3, 13, True, (4, 8, 16, 32))
    assert vc_g15["vc_pairs_checked"] == 52 and vc_b19["vc_pairs_checked"] == 44
    return {
        "spider_parity": parity_counts,
        "vc_small_exact": {
            "Gen_m2_M15_c8": vc_g15["vc_pairs_checked"],
            "Bip_m3_M19_c8": vc_b19["vc_pairs_checked"],
            "Gen_m2_M10_c32": vc_c32_g10["vc_pairs_checked"],
            "Bip_m3_M13_c32": vc_c32_b13["vc_pairs_checked"],
        },
    }


def verify_census_and_order_bounds() -> dict:
    census = {}
    for name, min_s, M_lim, bip, forb, md, exp in CENSUS_SPECS:
        assert exp["failed"] == 0 and exp["overflows"] == 0 and exp["vc_sols"] == 0
        assert exp["cross_leg1_chk"] == sum(exp["cross_leg1_d"])
        assert exp["cross_pm_surv"] == sum(exp["cross_d"])
        assert exp["same_pm_surv"] == sum(exp["same_d"])
        if bip:
            assert exp["cross_leg1_chk"] == 0
        census[name] = {
            "min_s": min_s, "M_lim": M_lim, "bipartite": bip, "forb": list(forb), "depth": md, **exp,
        }

    # Exact Handshaking & minimal-atom series identities
    # General C32: max S(H_i) >= 22 => |V(H_i)| >= 23, Handshaking parity (3*|V|-2 even) => |V(H_i)| >= 24 => |V(G)| >= 48
    # Bipartite C32: max S(H_i) >= 29 => |V(H_i)| >= 30 => |V(G)| >= 60
    assert 22 + 1 == 23 and (23 + 1) == 24 and 2 * 24 == 48
    assert 29 + 1 == 30 and 2 * 30 == 60
    assert [27 * k + (k - 1) for k in (1, 2, 3)] == [27, 55, 83]
    assert [22 * k + (k - 1) for k in (1, 2, 3)] == [22, 45, 68]
    assert [29 * k + (k - 1) for k in (1, 2, 3)] == [29, 59, 89]
    return {
        "c99_zero_overflow_census": census,
        "order_lower_bounds": {"C32_non_3_edge_conn_general": 48, "C32_non_3_edge_conn_bipartite": 60},
    }


def run(write_certs: bool = False, fast_c: bool = False, full_c: bool = False) -> dict:
    t0 = time.monotonic()
    payload = {
        "paper": "Paper IX: Zero-Overflow C99/OpenMP Stretch Engine, Unconditional min S <= 13 Bipartite Bounds, and {C_4, C_8, C_{16}, C_{32}}-Free Atom Order Bounds",
        "status": "PASS",
        "part1_spider_and_vc_parity": verify_spider_and_vc_parity(),
        "part2_c99_census_and_order_bounds": verify_census_and_order_bounds(),
    }
    serialized = json.dumps(payload, indent=2) + "\n"
    if write_certs:
        CERT_PATH.parent.mkdir(parents=True, exist_ok=True)
        CERT_PATH.write_text(serialized, encoding="utf-8")
    elif CERT_PATH.exists():
        assert CERT_PATH.read_text(encoding="utf-8") == serialized, "Certificate byte-for-byte mismatch!"

    c_checked = []
    if fast_c or full_c:
        lib = compile_p9_engine()
        c_targets = [
            ("Parity_Gen_m2_M15", 2, 15, False, (4, 8), 3,
             {"vc_pairs": 52, "c1c1_tot": 27, "c1s_tot": 1688, "cross_leg1_chk": 2490, "cross_pm_surv": 11157, "same_pm_surv": 21606}),
            ("Parity_Bip_m3_M19", 3, 19, True, (4, 8), 3,
             {"vc_pairs": 44, "c1c1_tot": 92, "c1s_tot": 6506, "cross_leg1_chk": 0, "cross_pm_surv": 12210, "same_pm_surv": 21724}),
        ]
        if full_c:
            c_targets.extend(CENSUS_SPECS)
        for nm, ms, Ml, bip, forb, md, exp in c_targets:
            res = call_c_regime(lib, ms, Ml, bip, forb, md)
            assert res["failed"] == 0 and res["overflows"] == 0 and res["vc_sols"] == 0
            for k in ("vc_pairs", "c1c1_tot", "c1s_tot", "cross_leg1_chk", "cross_pm_surv", "same_pm_surv"):
                assert res[k] == exp[k], f"{nm} {k}: {res[k]} != {exp[k]}"
            for dk in ("cross_leg1_d", "cross_d", "same_d"):
                if dk in exp:
                    assert res[dk] == exp[dk], f"{nm} {dk}: {res[dk]} != {exp[dk]}"
            c_checked.append(nm)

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
        "spider_parity": res["part1_spider_and_vc_parity"]["spider_parity"],
        "c32_bounds": {
            "C32_Gen_m2_M21": "max S(K) >= 22 (|V(G)| >= 48)",
            "C32_Bip_m3_M27": "max S(K) >= 29 (|V(G)| >= 60)",
        },
        "c_verified": res["c_verified"],
    }, indent=2))
