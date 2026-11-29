#!/usr/bin/env python3
"""Standalone standard-library verifier for Paper VIII:
Exception-Free Frobenius, Universal Inversion Quotients, Free Metabelian M_2
L <= 16 Barrier & Shore-1 Duality, and Universal Central-Metabelian Frobenius Lifting.

Run from repository root or paper8_central_metabelian_frobenius_and_inversion_haar/:
    python verify_paper8.py
    python verify_paper8.py --write-certificates
"""
from __future__ import annotations

import argparse
import collections
import itertools
import json
import math
from pathlib import Path
import random
import time

HERE = Path(__file__).resolve().parent
CERT_PATH = HERE / "certificates" / "paper8_certificates.json"

# ---------------------------------------------------------------------------
# Frozen Witness Libraries (100% Self-Contained, Pure Python 3 Stdlib)
# ---------------------------------------------------------------------------

AB_WORDS_LIFT = [
    "01", "02", "12",
    "0101", "0202", "1212", "0102", "0121", "0212",
    "01010212", "01210202", "01212102", "01012102",
    "0101012010201212",
]

# Section 1 & 2: Exception-Free F_20 Orbit B, Universal Inversion, & Cutwidth
W_F20_ORBIT_B = ("01010121", "12101010", "20120212")
W_UINV_THETA8 = ("01020120", "12012101", "21210202")
W_DINF_Z_THETA16 = ("0101010102121010", "1010201021010101", "2010102101020102")

ZC4_WITS = [
    ("A(0,1)", (1, 0), (0, 1), ("01012020", "12101012", "21210101"), {1, 2, 3}),
    ("B(1,2)", (0, 1), (1, 2), ("02021010", "12120202", "21202021"), {1, 2, 3}),
    ("C(1,1)", (0, 1), (1, 1), ("01012121", "10121210", "21021202"), {1, 2, 3}),
]
ZC6_WITS = [
    ("(0,1)", (1, 0), (0, 1), ("01020202", "12120210", "20102121"), {1, 2}),
    ("(1,2)", (0, 1), (1, 2), ("01010120", "10210212", "21210201"), {1, 2}),
    ("(1,3)", (0, 1), (1, 3), ("01010201", "10102010", "20121012"), {1, 2}),
    ("(1,2)_(0,3)", (1, 2), (0, 3), ("01012120", "12120212", "21020101"), {1, 2}),
]

# Section 3: M_2-Closed Theta(32) Witnesses & Shore-1 Duality
W_M2_C6B = (
    "02120120201201010201201012102021",
    "12010102012010121020210212012020",
    "21010210120102012010102101201012",
)
W_M2_C6A_1 = (
    "02012121201202121021212102121010",
    "12020201202120210212120210202021",
    "20210120121201010210202021021212",
)
W_M2_C6A_13 = (
    "01202102021012120121212020120210",
    "12121201012121201212021010212121",
    "20210201021012120121212010201202",
)
W_M2_C4A_1 = (
    "01010102121021012012120120102010",
    "12021021012101021020121012012021",
    "21010202021020210212012020201012",
)
W_M2_C4A_17 = (
    "02102120202012102101020202120120",
    "10201021021020210212012012010201",
    "20212120101212102101210102121202",
)
W_M2_C4A_17_T13 = (
    "01010212120120201201021020212010",
    "12021021012101021020121012012021",
    "21010121021212102101212012101012",
)

# Section 4: Universal Z^2-Balanced Central-Metabelian Witnesses
W_Z2_C4A = ("01021020", "12102101", "21201202")
W_Z2_F20_A = ("01012020", "10210121", "20212102")
W_Z2_F20_B = ("01010210", "12012102", "21021201")
W_Z2_C6A = ("0101202121202012", "1201212121212010", "2121201012012121")
W_Z2_C6B12 = ("0121201202120121", "1012010120210102", "2102010121021010")
W_Z2_C5B12 = ("0102010210101021", "1021212102120212", "2121021201021010")
W_Z2_C3A = ("0121201020120212", "1012120201202021", "2012012120120210")
W_Z2_F9C4_A = ("01201201", "10210102", "21010210")
W_Z2_F9C4_B = ("0120121021212120", "1021012021212012", "2120212120101201")

F42_Z2_WITS = [
    ("0120212121010210", "1021020121202101", "2021212121010212"),
    ("01010210", "12020121", "21010212"),
    ("0120120212010210", "1010210201021202", "2012010210120201"),
    ("0101012102101010", "1012102102010121", "2012021021210102"),
    ("0121010210102010", "1201202102101021", "2121201210210212"),
]

ORBIT_A_5 = [
    ("0120210202020120", "1201210120210202", "2021020212012101"),
    ("0120120202012020", "1202012021012012", "2012120201202101"),
    ("0120121202012120", "1201020120212012", "2012120102012021"),
    ("0120202012020210", "1020202012020201", "2010202012020102"),
    ("0120121202102120", "1201021020212012", "2012120102102021"),
]

FINITE_ORBIT_A_PATCHES = {
    "F9C8_a": ("0202120210212120", "1021021202102101", "2021201212010202"),
    "F9C8_b": ("0202012020202010", "1021212020121201", "2102101021212012"),
    "C11_5_C5": ("0212120210202020", "1012021010102101", "2012121210202102"),
    "C11_9_C5": ("0201202012102120", "1021012020101201", "2010202102102102"),
    "C11_2_C10": ("0201202012101210", "1010120202102021", "2120102012120212"),
    "C11_6_C10": ("0201202012101210", "1202021010201021", "2021201212101202"),
}

REDUCIBLE_ORBIT_A_PATCHES = {
    "C5_2_diag23_C4": ("02012010", "10120121", "20210212"),
    "F9_2_t12_C8": ("0210102010210210", "1020101210120121", "2012101201202012"),
    "C11_2_diag59_C5": ("0102101210102020", "1210121010202101", "2012101201202012"),
    "C11_2_diag26_C10": ("0120121212102020", "1020101210120121", "2012101201202012"),
}

ORBIT_B_3 = [
    ("0101201012021010", "1201201012021021", "2021021210201202"),
    ("0120210102021020", "1021010202102121", "2102021021202102"),
    ("0201212021020210", "1210210201212102", "2012012121021201"),
]

CYC_SMALL = [(-1, 1), (1, 1), (1, 1, 1), (1, 0, 1), (1, -1, 1)]


# ---------------------------------------------------------------------------
# Self-Contained Algebraic, Polynomial & Haar Helpers
# ---------------------------------------------------------------------------

def trace_theta(branches: tuple[str, str, str], mul, inv, id_el, gens: list):
    L = len(branches[0])
    assert L >= 2 and L % 2 == 0 and all(len(w) == L for w in branches)
    ginv = [inv(g) for g in gens]
    assert {w[0] for w in branches} == {"0", "1", "2"}
    assert {w[-1] for w in branches} == {"0", "1", "2"}
    s0 = [id_el]
    s1 = []
    end_pts = []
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
                end_pts.append(cur)
    assert end_pts[0] == end_pts[1] == end_pts[2] != id_el
    s0.append(end_pts[0])
    assert len(set(s0)) == 1 + 3 * (L // 2 - 1) + 1
    assert len(set(s1)) == 3 * (L // 2)
    return end_pts[0], s0, s1


def is_theta(br: tuple[str, str, str], mul, inv, id_el, gens: list) -> bool:
    try:
        trace_theta(br, mul, inv, id_el, gens)
        return True
    except AssertionError:
        return False


def verify_simple_cycle(word: str, mul, inv, id_el, gens: list) -> int:
    L = len(word)
    assert L >= 4 and L % 2 == 0 and (L & (L - 1)) == 0
    assert word[0] != word[-1] and all(word[i] != word[i + 1] for i in range(L - 1))
    ginv = [inv(g) for g in gens]
    cur = id_el
    s0 = [id_el]
    s1 = []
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


def perm_word(br: tuple[str, str, str], perm: tuple[int, int, int]) -> tuple[str, str, str]:
    mp = {"0": str(perm[0]), "1": str(perm[1]), "2": str(perm[2])}
    return tuple("".join(mp[ch] for ch in w) for w in br)


def s3_closure(wits) -> list[tuple[str, str, str]]:
    out, seen = [], set()
    for br in wits:
        for perm in itertools.permutations((0, 1, 2)):
            pw = perm_word(br, perm)
            if pw not in seen:
                seen.add(pw)
                out.append(pw)
    return out


# Free Metabelian Group M_2
def _geom_sum(n: int) -> dict[int, int]:
    if n > 0:
        return {k: 1 for k in range(n)}
    if n < 0:
        return {k: -1 for k in range(n, 0)}
    return {}


M2_ID = (0, 0, frozenset())
M2_A = (1, 0, frozenset())
M2_B = (0, 1, frozenset())


def m2_mul(g1, g2):
    x1, y1, p1 = g1
    x2, y2, p2 = g2
    res = dict(p1)
    for (i, j), v in p2:
        k = (i + x1, j + y1)
        nv = res.get(k, 0) + v
        if nv:
            res[k] = nv
        else:
            res.pop(k, None)
    for ix, vx in _geom_sum(x2).items():
        for jy, vy in _geom_sum(y1).items():
            k = (x1 + ix, jy)
            nv = res.get(k, 0) - vx * vy
            if nv:
                res[k] = nv
            else:
                res.pop(k, None)
    return (x1 + x2, y1 + y2, frozenset(res.items()))


def m2_inv(g):
    x, y, _ = g
    _, _, rem = m2_mul((-x, -y, frozenset()), g)
    neg = frozenset((k, -v) for k, v in rem)
    return m2_mul((0, 0, neg), (-x, -y, frozenset()))


def poly_trim(p: list[int]) -> list[int]:
    q = list(p)
    while len(q) > 1 and q[-1] == 0:
        q.pop()
    return q


def poly_res(f, g) -> int:
    m, n = len(f) - 1, len(g) - 1
    if m == 0:
        return f[0] ** n
    if n == 0:
        return g[0] ** m
    sz = m + n
    M = [[0] * sz for _ in range(sz)]
    for i in range(n):
        for j, c in enumerate(f):
            M[i][i + (m - j)] = c
    for i in range(m):
        for j, c in enumerate(g):
            M[n + i][i + (n - j)] = c
    sign, prev_piv = 1, 1
    for k in range(sz - 1):
        if M[k][k] == 0:
            sw = next((r for r in range(k + 1, sz) if M[r][k] != 0), None)
            if sw is None:
                return 0
            M[k], M[sw] = M[sw], M[k]
            sign = -sign
        piv = M[k][k]
        for i in range(k + 1, sz):
            mik = M[i][k]
            for j in range(k + 1, sz):
                M[i][j] = (M[i][j] * piv - mik * M[k][j]) // prev_piv
            M[i][k] = 0
        prev_piv = piv
    return sign * M[sz - 1][sz - 1]


def factor_pollard(n: int) -> set[int]:
    if n <= 1:
        return set()
    res = set()
    while n % 2 == 0:
        res.add(2)
        n //= 2
    for p in range(3, 10000, 2):
        if p * p > n:
            break
        if n % p == 0:
            res.add(p)
            while n % p == 0:
                n //= p

    def is_prime(m: int) -> bool:
        if m < 2:
            return False
        for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
            if m == a:
                return True
            if m % a == 0:
                return False
        d, s = m - 1, 0
        while d % 2 == 0:
            d //= 2
            s += 1
        for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
            x = pow(a, d, m)
            if x == 1 or x == m - 1:
                continue
            for _ in range(s - 1):
                x = (x * x) % m
                if x == m - 1:
                    break
            else:
                return False
        return True

    todo = [n]
    while todo:
        m = todo.pop()
        if m == 1:
            continue
        if is_prime(m):
            res.add(m)
            continue
        rng = random.Random(12345)
        found = None
        while not found:
            c, x = rng.randrange(1, m), rng.randrange(2, m)
            y, d = x, 1
            while d == 1:
                x = (x * x + c) % m
                y = (y * y + c) % m
                y = (y * y + c) % m
                d = math.gcd(abs(x - y), m)
            if d != m:
                found = d
        todo.extend([found, m // found])
    return res


def _cyc_mats(p_k: int, q_c: int, u_fr: int, e_a: int):
    d = q_c - 1
    sh1 = lambda v: tuple(((v[i - 1] if i > 0 else 0) - v[-1]) % p_k for i in range(d))
    xp = [(1,) + (0,) * (d - 1)]
    for _ in range(q_c - 1):
        xp.append(sh1(xp[-1]))

    def mulx(a: int):
        cols = []
        for j in range(d):
            v = tuple(1 if i == j else 0 for i in range(d))
            for _ in range(a % q_c):
                v = sh1(v)
            cols.append(v)
        return tuple(tuple(cols[j][i] for j in range(d)) for i in range(d))

    cols_f = [xp[(u_fr * j) % q_c] for j in range(d)]
    fm = tuple(tuple(cols_f[j][i] for j in range(d)) for i in range(d))
    mm = lambda A, B: tuple(tuple(sum(A[i][k] * B[k][j] for k in range(d)) % p_k for j in range(d)) for i in range(d))
    mats, cur_f = {}, tuple(tuple(1 if i == j else 0 for j in range(d)) for i in range(d))
    for k in range(e_a):
        for a in range(q_c):
            mats[(a, k)] = mm(mulx(a), cur_f)
        cur_f = mm(cur_f, fm)
    return mats


def _make_u_mod_phi(e_val: int, phi: list[int]):
    deg = len(phi) - 1

    def norm(p):
        p = list(p)
        while len(p) > deg:
            c = p.pop()
            if c:
                for i in range(deg):
                    p[len(p) - deg + i] -= c * phi[i]
        return tuple(p + [0] * (deg - len(p)))

    t_pow = [norm([1])]
    for _ in range(1, e_val):
        t_pow.append(norm([0] + list(t_pow[-1])))

    def mul_poly(a, b):
        res = [0] * (2 * deg - 1)
        for i, ca in enumerate(a):
            if ca:
                for j, cb in enumerate(b):
                    res[i + j] += ca * cb
        return norm(res)

    def mul(u, v):
        pu, ku = u
        pv, kv = v
        sv = mul_poly(t_pow[ku % e_val], pv)
        return (tuple(pu[i] + sv[i] for i in range(deg)), (ku + kv) % e_val)

    def inv(u):
        pu, ku = u
        ki = (-ku) % e_val
        sv = mul_poly(t_pow[ki], tuple(-c for c in pu))
        return (sv, ki)

    return mul, inv, ((0,) * deg, 0), (1,) + (0,) * (deg - 1)


def _laurent_mul(u, v):
    pu, ku = u
    pv, kv = v
    d = dict(pu)
    for deg, c in pv:
        nd = deg + ku
        d[nd] = d.get(nd, 0) + c
        if d[nd] == 0:
            del d[nd]
    return (frozenset(d.items()), ku + kv)


def _laurent_inv(u):
    pu, ku = u
    ki = -ku
    return (frozenset((deg + ki, -c) for deg, c in pu), ki)


LAUR_ID = (frozenset(), 0)
LAUR_ONE = (frozenset({(0, 1)}), 0)


def _poly_from_fs(fs: frozenset) -> tuple[tuple[int, ...], int]:
    d = dict(fs)
    md, mx = min(d.keys()), max(d.keys())
    p = [d.get(i, 0) for i in range(md, mx + 1)]
    g = 0
    for c in p:
        g = math.gcd(g, abs(c))
    if g > 1:
        p = [c // g for c in p]
    if p[-1] < 0:
        p = [-c for c in p]
    return tuple(p), g


def _div_exact_z(p: tuple[int, ...], q: tuple[int, ...]):
    p_l, q_l = list(p), list(q)
    if len(p_l) < len(q_l):
        return None
    res = [0] * (len(p_l) - len(q_l) + 1)
    for i in range(len(res) - 1, -1, -1):
        if p_l[i + len(q_l) - 1] % q_l[-1] != 0:
            return None
        c = p_l[i + len(q_l) - 1] // q_l[-1]
        res[i] = c
        for j in range(len(q_l)):
            p_l[i + j] -= c * q_l[j]
    if any(p_l):
        return None
    return tuple(res)


def _strip_small_cyc_z(p: tuple[int, ...]) -> tuple[int, ...]:
    for q in CYC_SMALL:
        while True:
            d = _div_exact_z(p, q)
            if d is None:
                break
            p = d
    return p


def _poly_mod(p, mod: int) -> list[int]:
    r = [c % mod for c in p]
    while r and r[-1] == 0:
        r.pop()
    return r


def _poly_divmod_mod(a, b, mod: int):
    a, b = _poly_mod(a, mod), _poly_mod(b, mod)
    if len(a) < len(b):
        return [], a
    inv_lc = pow(b[-1], -1, mod)
    q = [0] * (len(a) - len(b) + 1)
    for i in range(len(q) - 1, -1, -1):
        c = (a[i + len(b) - 1] * inv_lc) % mod
        q[i] = c
        if c:
            for j in range(len(b)):
                a[i + j] = (a[i + j] - c * b[j]) % mod
    return _poly_mod(q, mod), _poly_mod(a, mod)


def _poly_gcd_mod(a, b, mod: int) -> list[int]:
    a, b = _poly_mod(a, mod), _poly_mod(b, mod)
    while b:
        _, r = _poly_divmod_mod(a, b, mod)
        a, b = b, r
    return a


def _strip_small_cyc_mod(a, mod: int) -> list[int]:
    a = _poly_mod(a, mod)
    for cyc in CYC_SMALL:
        while len(a) > 1:
            g = _poly_gcd_mod(a, cyc, mod)
            if len(g) <= 1:
                break
            a, _ = _poly_divmod_mod(a, g, mod)
    return a


def _has_theta_exact(mul, inv, ide, gens, L: int) -> bool:
    ginv = [inv(g) for g in gens]
    by_end = collections.defaultdict(list)
    buf = [0] * L
    vis0, vis1 = {ide}, set()

    def dfs(pos: int, cur, prev_c: int):
        if pos == L:
            if cur != ide:
                by_end[cur].append(("".join(str(c) for c in buf), frozenset(vis0 - {ide, cur}), frozenset(vis1)))
            return
        even = (pos % 2 == 0)
        for c in (0, 1, 2):
            if c == prev_c:
                continue
            nc = mul(cur, gens[c] if even else ginv[c])
            vis = vis1 if even else vis0
            if nc in vis:
                continue
            vis.add(nc)
            buf[pos] = c
            dfs(pos + 1, nc, c)
            vis.remove(nc)

    dfs(0, ide, -1)
    for ws in by_end.values():
        if len(ws) < 3:
            continue
        by_se = collections.defaultdict(list)
        for it in ws:
            by_se[(it[0][0], it[0][-1])].append(it)
        for perm in itertools.permutations(("0", "1", "2")):
            ks = [("0", perm[0]), ("1", perm[1]), ("2", perm[2])]
            if all(k in by_se for k in ks):
                for _, i0, j0 in by_se[ks[0]]:
                    for _, i1, j1 in by_se[ks[1]]:
                        if not (i0 & i1 or j0 & j1):
                            u0, v0 = i0 | i1, j0 | j1
                            for _, i2, j2 in by_se[ks[2]]:
                                if not (u0 & i2 or v0 & j2):
                                    return True
    return False


# ---------------------------------------------------------------------------
# Section 1: Exception-Free Universal Even Frobenius (F_20 Orbit B Closure)
# ---------------------------------------------------------------------------

def verify_section1_exception_free_even_frobenius() -> dict:
    s3_b = s3_closure([W_F20_ORBIT_B])
    for t in (2, 3):
        m20 = lambda a, b, t=t: ((a[0] + pow(t, a[1], 5) * b[0]) % 5, (a[1] + b[1]) % 4)
        i20 = lambda a, t=t: ((-pow(t, (-a[1]) % 4, 5) * a[0]) % 5, (-a[1]) % 4)
        if t == 2:
            assert is_theta(W_F20_ORBIT_B, m20, i20, (0, 0), [(0, 0), (0, 1), (1, 2)])
        for k1 in (1, 3):
            for u in (1, 2, 3, 4):
                assert any(is_theta(w, m20, i20, (0, 0), [(0, 0), (0, k1), (u, 2)]) for w in s3_b)

    mf20 = lambda u, v: ((u[0] + pow(2, u[1], 5) * v[0]) % 5, (u[1] + v[1]) % 4)
    if20 = lambda u: ((-pow(2, (-u[1]) % 4, 5) * u[0]) % 5, (-u[1]) % 4)

    def _f20_ext(p_base: int, gens_xy):
        mp = _cyc_mats(p_base, 5, 2, 4)
        mv = lambda M, v: tuple(sum(M[i][j] * v[j] for j in range(4)) % p_base for i in range(4))
        for vec in itertools.product(range(p_base), repeat=4):
            if any(vec) and p_base == 3:
                assert mv(mp[(1, 0)], vec) != vec
        m = lambda u, v: (tuple((u[0][i] + mv(mp[u[1]], v[0])[i]) % p_base for i in range(4)), mf20(u[1], v[1]))
        iv = lambda u: (mv(mp[if20(u[1])], tuple((-x) % p_base for x in u[0])), if20(u[1]))
        ide = ((0, 0, 0, 0), (0, 0))
        return lift_theta_to_cycle(W_F20_ORBIT_B, m, iv, ide, [ide] + gens_xy)

    cl_1620, aw_1620 = _f20_ext(3, [((1, 2, 0, 1), (0, 1)), ((0, 1, 2, 1), (1, 2))])
    cl_48020, _ = _f20_ext(7, [((1, 2, 3, 4), (0, 1)), ((0, 3, 1, 2), (1, 2))])
    cl_320, _ = _f20_ext(2, [((1, 0, 1, 0), (0, 1)), ((0, 1, 1, 1), (1, 2))])
    assert (cl_1620, aw_1620, cl_48020, cl_320) == (64, "01012102", 128, 16)

    return {
        "W_F20_ORBIT_B": list(W_F20_ORBIT_B),
        "F20_OrbitB_t2_t3_all_scalings": True,
        "F3_4_rtimes_F20_order1620_cycle": cl_1620,
        "F7_4_rtimes_F20_order48020_cycle": cl_48020,
        "C2_4_rtimes_F20_order320_cycle": cl_320,
    }


# ---------------------------------------------------------------------------
# Section 2: Universal Odd-Kernel Inversion Quotients & Cutwidth Obstructions
# ---------------------------------------------------------------------------

def verify_section2_universal_inversion_and_cutwidth() -> dict:
    u_mul = lambda a, b: (a[0] + (-1 if a[2] % 2 else 1) * b[0], a[1] + b[1], a[2] + b[2])
    u_inv = lambda a: (-(-1 if a[2] % 2 else 1) * a[0], -a[1], -a[2])
    id_u = (0, 0, 0)
    gens_u = [id_u, (1, 1, 0), (0, 0, 1)]

    q_mul = lambda p, q: ((p[0] + (-1 if p[2] % 2 else 1) * q[0]) % 11, (p[1] + q[1]) % 5, (p[2] + q[2]) % 6)
    phi = lambda g: ((g[0] * 3 + (g[2] % 2) * 4) % 11, (g[1] * 2) % 5, (g[2] * 3) % 6)
    rng = random.Random(15)
    for _ in range(100):
        g = (rng.randint(-5, 5), rng.randint(-5, 5), rng.randint(-5, 5))
        h = (rng.randint(-5, 5), rng.randint(-5, 5), rng.randint(-5, 5))
        assert phi(u_mul(g, h)) == q_mul(phi(g), phi(h))

    ep, s0, s1 = trace_theta(W_UINV_THETA8, u_mul, u_inv, id_u, gens_u)
    all_d = {ep}
    for arr in (s0, s1):
        for i in range(len(arr)):
            for j in range(i + 1, len(arr)):
                all_d.add(u_mul(arr[j], u_inv(arr[i])))
    uv0_x = sorted({abs(x) for x, u, v in all_d if u == 0 and v == 0})
    assert uv0_x == [2]
    assert max(abs(u) for _, u, _ in all_d) == 3 and max(abs(v) for _, _, v in all_d) == 3

    for mod_k, wits in ((4, ZC4_WITS), (6, ZC6_WITS)):
        zm = lambda u, v, mk=mod_k: (u[0] + (-1 if u[1] % 2 else 1) * v[0], (u[1] + v[1]) % mk)
        zi = lambda u, mk=mod_k: (-(-1 if u[1] % 2 else 1) * u[0], (-u[1]) % mk)
        for nm, g1, g2, w, exp_d in wits:
            epk, s0k, s1k = trace_theta(w, zm, zi, (0, 0), [(0, 0), g1, g2])
            ds = {abs(epk[0])} if epk[1] == 0 else set()
            for arr in (s0k, s1k):
                for i in range(len(arr)):
                    for j in range(i + 1, len(arr)):
                        d = zm(arr[j], zi(arr[i]))
                        if d[1] == 0:
                            ds.add(abs(d[0]))
            assert ds == exp_d, f"C_n |>_inv C_{mod_k} {nm} diffs={ds}"

    # D_inf x Z -> D_{2n} x C_r canonical involutive orbit + off-involutive check
    dm = lambda a, b: (a[0] + (-1 if a[2] else 1) * b[0], a[1] + b[1], (a[2] + b[2]) % 2)
    di = lambda a: (-(-1 if a[2] else 1) * a[0], -a[1], a[2])
    ep_d, s0_d, s1_d = trace_theta(W_DINF_Z_THETA16, dm, di, (0, 0, 0), [(0, 0, 0), (1, 1, 0), (0, 0, 1)])
    all_dd = {ep_d}
    for arr in (s0_d, s1_d):
        for i in range(len(arr)):
            for j in range(i + 1, len(arr)):
                all_dd.add(dm(arr[j], di(arr[i])))
    u0_xs = sorted({abs(x) for x, u, v in all_dd if u == 0 and v == 0})
    max_u_d = max(abs(u) for _, u, _ in all_dd)
    assert u0_xs == [2, 4] and max_u_d == 7

    md_t = lambda a, b: ((a[0] + (-1 if a[2] else 1) * b[0]) % 5, (a[1] + b[1]) % 8, (a[2] + b[2]) % 2)
    id_t = lambda a: ((-(-1 if a[2] else 1) * a[0]) % 5, (-a[1]) % 8, a[2])
    for b2_inv in (0, 4):
        assert is_theta(W_DINF_Z_THETA16, md_t, id_t, (0, 0, 0), [(0, 0, 0), (1, 1, 0), (0, b2_inv, 1)])
    assert is_theta(W_UINV_THETA8, md_t, id_t, (0, 0, 0), [(0, 0, 0), (1, 1, 0), (0, 2, 1)])

    # Cutwidth/2-gen obstructions: D_inf x C_2 (3 index-2 D_inf copies) & K_0 = Z |>_inv Z (L <= 12)
    d2_m = lambda u, v: (u[0] + (-1 if u[1] else 1) * v[0], (u[1] + v[1]) % 2, (u[2] + v[2]) % 2)
    d2_i = lambda u: (-(-1 if u[1] else 1) * u[0], u[1], u[2])
    k0_m = lambda u, v: (u[0] + (-1 if u[1] % 2 else 1) * v[0], u[1] + v[1])
    k0_i = lambda u: (-(-1 if u[1] % 2 else 1) * u[0], -u[1])
    for g1, g2 in [((1, 0, 1), (0, 1, 0)), ((1, 0, 0), (0, 1, 1)), ((1, 0, 1), (0, 1, 1))]:
        for L in (4, 6, 8, 10, 12):
            assert not _has_theta_exact(d2_m, d2_i, (0, 0, 0), [(0, 0, 0), g1, g2], L)
    for L in (4, 6, 8, 10, 12):
        assert not _has_theta_exact(k0_m, k0_i, (0, 0), [(0, 0), (1, 0), (0, 1)], L)

    # Physical O_2 = 1 inversion controls
    mp = _cyc_mats(3, 5, 4, 2)
    mv3 = lambda M, v: tuple(sum(M[i][j] * v[j] for j in range(4)) % 3 for i in range(4))
    c_invs = {}
    for k_mod in (4, 8):
        mq = lambda u, v, km=k_mod: ((u[0] + (-1 if u[1] % 2 else 1) * v[0]) % 5, (u[1] + v[1]) % km)
        iq = lambda u, km=k_mod: (-(-1 if u[1] % 2 else 1) * u[0] % 5, (-u[1]) % km)
        mg = lambda a, b, mq=mq: (tuple((a[0][i] + mv3(mp[(a[1][0], a[1][1] % 2)], b[0])[i]) % 3 for i in range(4)), mq(a[1], b[1]))
        ig = lambda a, iq=iq: (mv3(mp[(iq(a[1])[0], iq(a[1])[1] % 2)], tuple((-x) % 3 for x in a[0])), iq(a[1]))
        idg = ((0, 0, 0, 0), (0, 0))
        cl_c, _ = lift_theta_to_cycle(W_UINV_THETA8, mg, ig, idg, [idg, ((1, 0, 2, 1), (1, 0)), ((0, 1, 2, 0), (0, 1))])
        assert cl_c <= 128
        c_invs[f"F3_4_rtimes_C5C{k_mod}"] = cl_c

    md10 = lambda u, v: ((u[0] + (-1 if u[2] else 1) * v[0]) % 5, (u[1] + v[1]) % 8, (u[2] + v[2]) % 2)
    id10 = lambda u: ((-(-1 if u[2] else 1) * u[0]) % 5, (-u[1]) % 8, u[2])
    mgd = lambda a, b: (tuple((a[0][i] + mv3(mp[(a[1][0], a[1][2])], b[0])[i]) % 3 for i in range(4)), md10(a[1], b[1]))
    igd = lambda a: (mv3(mp[(id10(a[1])[0], id10(a[1])[2])], tuple((-x) % 3 for x in a[0])), id10(a[1]))
    idg3 = ((0, 0, 0, 0), (0, 0, 0))
    cl_d10c8, _ = lift_theta_to_cycle(W_DINF_Z_THETA16, mgd, igd, idg3, [idg3, ((1, 2, 0, 1), (1, 1, 0)), ((0, 1, 1, 2), (0, 0, 1))])
    assert cl_d10c8 == 128

    return {
        "u_inv_uv0_x": uv0_x,
        "zc4_all_3_orbits_diffs": [1, 2, 3],
        "zc6_all_4_orbits_diffs": [1, 2],
        "dinf_z_theta16_u0_xs": u0_xs,
        "dinf_z_theta16_max_u": max_u_d,
        "dinf_c2_and_k0_zero_up_to_12": True,
        "physical_controls": {**c_invs, "F3_4_rtimes_D10xC8_order6480": cl_d10c8},
    }


# ---------------------------------------------------------------------------
# Section 3: Free Metabelian M_2 L<=16 Barrier & M_2-Closed Shore-1 Duality
# ---------------------------------------------------------------------------

def verify_section3_m2_barrier_and_shore1_duality() -> dict:
    gens_m2 = [M2_ID, M2_A, M2_B]
    ginv_m2 = [m2_inv(g) for g in gens_m2]
    barrier = {}
    for L in (8, 12, 16):
        by_end = collections.defaultdict(list)
        buf = [0] * L
        vis0, vis1 = {M2_ID}, set()

        def dfs(pos: int, cur, prev_c: int):
            if pos == L:
                if cur != M2_ID:
                    by_end[cur].append(("".join(str(c) for c in buf), frozenset(vis0 - {M2_ID, cur}), frozenset(vis1)))
                return
            even = (pos % 2 == 0)
            for c in (0, 1, 2):
                if c == prev_c:
                    continue
                nc = m2_mul(cur, gens_m2[c] if even else ginv_m2[c])
                vis = vis1 if even else vis0
                if nc in vis:
                    continue
                vis.add(nc)
                buf[pos] = c
                dfs(pos + 1, nc, c)
                vis.remove(nc)

        dfs(0, M2_ID, -1)
        ep3 = sum(1 for ws in by_end.values() if len(ws) >= 3)
        th_cnt = 0
        for ws in by_end.values():
            if len(ws) < 3:
                continue
            by_se = collections.defaultdict(list)
            for it in ws:
                by_se[(it[0][0], it[0][-1])].append(it)
            for perm in itertools.permutations(("0", "1", "2")):
                ks = [("0", perm[0]), ("1", perm[1]), ("2", perm[2])]
                if all(k in by_se for k in ks):
                    for _, i0, j0 in by_se[ks[0]]:
                        for _, i1, j1 in by_se[ks[1]]:
                            if not (i0 & i1 or j0 & j1):
                                u0, v0 = i0 | i1, j0 | j1
                                for _, i2, j2 in by_se[ks[2]]:
                                    if not (u0 & i2 or v0 & j2):
                                        th_cnt += 1
        assert th_cnt == 0
        barrier[str(L)] = {"triple_endpoints": ep3, "thetas": th_cnt}
    assert barrier == {
        "8": {"triple_endpoints": 0, "thetas": 0},
        "12": {"triple_endpoints": 0, "thetas": 0},
        "16": {"triple_endpoints": 144, "thetas": 0},
    }

    def u_bad(e_val: int, phi: list[int], k1: int, k2: int, wit: tuple[str, str, str]) -> list[int]:
        trace_theta(wit, m2_mul, m2_inv, M2_ID, gens_m2)
        mul_u, inv_u, id_u, one_u = _make_u_mod_phi(e_val, phi)
        g1 = (one_u, 0) if k1 == 0 else (id_u[0], k1 % e_val)
        g2 = (id_u[0], k2 % e_val) if k1 == 0 else (one_u, k2 % e_val)
        ep, s0, s1 = trace_theta(wit, mul_u, inv_u, id_u, [id_u, g1, g2])
        diffs = [ep[0]] if ep[1] == 0 else []
        for arr in (s0, s1):
            for i in range(len(arr)):
                for j in range(i + 1, len(arr)):
                    d = mul_u(arr[j], inv_u(arr[i]))
                    if d[1] == 0:
                        diffs.append(d[0])
        np = 1
        for vec in set(diffs):
            rv = abs(poly_res(poly_trim(list(vec)), phi))
            assert rv != 0
            np *= rv
        return sorted(q for q in factor_pollard(np) if q > 2 and e_val % q != 0)

    b_c6b = u_bad(6, [1, -1, 1], 1, 2, W_M2_C6B)
    b_c6a_1 = u_bad(6, [1, -1, 1], 0, 1, W_M2_C6A_1)
    trace_theta(W_M2_C6A_13, m2_mul, m2_inv, M2_ID, gens_m2)
    b_c4a_1 = u_bad(4, [1, 0, 1], 0, 1, W_M2_C4A_1)
    trace_theta(W_M2_C4A_17, m2_mul, m2_inv, M2_ID, gens_m2)
    trace_theta(W_M2_C4A_17_T13, m2_mul, m2_inv, M2_ID, gens_m2)
    assert b_c6b == [7] and b_c6a_1 == [7, 13] and b_c4a_1 == [3, 5, 13, 17]

    gal_hits = {}
    for nm, p, e, ts, wits in [
        ("C13_C6_Shore0", 13, 6, (4,), [W_M2_C6A_13]),
        ("C17_C4_Shore0", 17, 4, (4, 13), [W_M2_C4A_17, W_M2_C4A_17_T13]),
    ]:
        s3_w = s3_closure(wits)
        gal_hits[nm] = {}
        for t in ts:
            mf = lambda a, b, p=p, e=e, t=t: ((a[0] + pow(t, a[1], p) * b[0]) % p, (a[1] + b[1]) % e)
            iv = lambda a, p=p, e=e, t=t: ((-pow(t, (-a[1]) % e, p) * a[0]) % p, (-a[1]) % e)
            cnt = sum(1 for w in s3_w if is_theta(w, mf, iv, (0, 0), [(0, 0), (1, 0), (0, 1)]))
            assert cnt == 2
            gal_hits[nm][str(t)] = cnt

    m10 = lambda a, b: ((a[0] + pow(10, a[1], 13) * b[0]) % 13, (a[1] + b[1]) % 6)
    i10 = lambda a: ((-pow(10, (-a[1]) % 6, 13) * a[0]) % 13, (-a[1]) % 6)
    assert is_theta(W_M2_C6A_13, m10, i10, (0, 0), [i10(g) for g in ((0, 0), (1, 0), (0, 1))])
    gal_hits["C13_C6_Shore1_dual_t10"] = 1

    # Physical dl=3, O_2=1, K_0=C_5 metabelian-kernel controls Gamma_4 & Gamma_10 (order > 10^14)
    def run_gamma(t_root: int, shore1: bool) -> tuple[int, str]:
        def perm13(v13, x: int, k: int):
            tk = pow(t_root, k, 13)
            out = [0] * 13
            for j in range(13):
                out[(x + tk * j) % 13] = v13[j]
            return tuple(out)

        def perm5(v5, c5: int):
            c5 %= 5
            return v5[-c5:] + v5[:-c5] if c5 else v5

        mq = lambda u, v: ((u[0] + v[0]) % 5, (u[1] + pow(t_root, u[2], 13) * v[1]) % 13, (u[2] + v[2]) % 6)
        iq = lambda u: ((-u[0]) % 5, (-pow(t_root, (-u[2]) % 6, 13) * u[1]) % 13, (-u[2]) % 6)
        mb = lambda a, b: (
            tuple((a[0][i] + perm13(b[0], a[2][1], a[2][2])[i]) % 3 for i in range(13)),
            tuple((a[1][i] + perm5(b[1], a[2][0])[i]) % 11 for i in range(5)),
            mq(a[2], b[2]),
        )
        ib = lambda a: (
            perm13(tuple((-z) % 3 for z in a[0]), iq(a[2])[1], iq(a[2])[2]),
            perm5(tuple((-z) % 11 for z in a[1]), iq(a[2])[0]),
            iq(a[2]),
        )
        id_b = ((0,) * 13, (0,) * 5, (0, 0, 0))
        g1_b = ((1, 0, 2, 1, 0, 0, 1, 2, 0, 1, 0, 2, 1), (1, 3, 5, 7, 2), (1, 1, 0))
        g2_b = ((0, 1, 1, 2, 0, 1, 0, 2, 1, 1, 2, 0, 1), (2, 0, 4, 8, 1), (2, 0, 1))
        gs = [id_b, g1_b, g2_b]
        if not shore1:
            return lift_theta_to_cycle(W_M2_C6A_13, mb, ib, id_b, gs)
        cl, aw = lift_theta_to_cycle(W_M2_C6A_13, mb, ib, id_b, [ib(g) for g in gs])
        br_rev = tuple(w[::-1] for w in W_M2_C6A_13)
        full = "".join(W_M2_C6A_13[int(c)] if idx % 2 == 0 else br_rev[int(c)] for idx, c in enumerate(aw))
        ginv = [ib(g) for g in gs]
        cur, vis = id_b, {(id_b, 1)}
        for st, ch in enumerate(full):
            ic = int(ch)
            cur = mb(cur, ginv[ic] if st % 2 == 0 else gs[ic])
            sh = st % 2
            if st < len(full) - 1:
                assert (cur, sh) not in vis
                vis.add((cur, sh))
            else:
                assert cur == id_b and sh == 1
        return cl, aw

    cl_g4, aw_g4 = run_gamma(4, False)
    cl_g10, aw_g10 = run_gamma(10, True)
    assert (cl_g4, aw_g4, cl_g10, aw_g10) == (256, "01012102", 256, "01012102")

    return {
        "free_M2_barrier": barrier,
        "Z_w_C6B_bad_primes": b_c6b,
        "Z_w_C6A_combined_bad_primes": [q for q in b_c6a_1 if q != 13],
        "Z_i_C4A_combined_bad_primes": [q for q in b_c4a_1 if q != 17],
        "galois_s3_hits": gal_hits,
        "Gamma4_order3e13x11e5x390_cycle": cl_g4,
        "Gamma10_shore1_cycle": cl_g10,
    }


# ---------------------------------------------------------------------------
# Section 4: Universal Z^2-Balanced Central-Metabelian Frobenius Theorem
# ---------------------------------------------------------------------------

def verify_section4_universal_central_frobenius() -> dict:
    def z2_bal(wit, f_mul, f_inv, f_id, g1, g2) -> bool:
        mul = lambda a, b: (a[0] + b[0], a[1] + b[1], f_mul(a[2], b[2]))
        inv = lambda a: (-a[0], -a[1], f_inv(a[2]))
        ide = (0, 0, f_id)
        return is_theta(wit, mul, inv, ide, [ide, (1, 0, g1), (0, 1, g2)]) and is_theta(wit, f_mul, f_inv, f_id, [f_id, g1, g2])

    def z2_bad(wit, e_val: int, phi: list[int], k1: int, k2: int) -> list[int]:
        mu, iv, id_u, one_u = _make_u_mod_phi(e_val, phi)
        g1 = (one_u, 0) if k1 == 0 else (id_u[0], k1 % e_val)
        g2 = (id_u[0], k2 % e_val) if k1 == 0 else (one_u, k2 % e_val)
        assert z2_bal(wit, mu, iv, id_u, g1, g2)
        ep, s0, s1 = trace_theta(wit, mu, iv, id_u, [id_u, g1, g2])
        diffs = [ep[0]] if ep[1] == 0 else []
        for arr in (s0, s1):
            for i in range(len(arr)):
                for j in range(i + 1, len(arr)):
                    d = mu(arr[j], iv(arr[i]))
                    if d[1] == 0:
                        diffs.append(d[0])
        np = 1
        for vec in set(diffs):
            rv = abs(poly_res(poly_trim(list(vec)), phi))
            assert rv != 0
            np *= rv
        return sorted(q for q in factor_pollard(np) if q > 2 and e_val % q != 0)

    assert z2_bad(W_Z2_C4A, 4, [1, 0, 1], 0, 1) == [5]
    assert z2_bad(W_Z2_C6A, 6, [1, -1, 1], 0, 1) == []
    assert z2_bad(W_Z2_C3A, 3, [1, 1, 1], 0, 1) == [7]
    assert z2_bad(W_Z2_C5B12, 5, [1, 1, 1, 1, 1], 1, 2) == []
    assert z2_bad(W_Z2_C6B12, 6, [1, -1, 1], 1, 2) == []

    # F_21 has zero Z^2-balanced Theta(8) (vertex-disjoint already in F_21)
    m21 = lambda a, b: ((a[0] + pow(2, a[1], 7) * b[0]) % 7, (a[1] + b[1]) % 3)
    i21 = lambda a: ((-pow(2, (-a[1]) % 3, 7) * a[0]) % 7, (-a[1]) % 3)
    mul21 = lambda a, b: (a[0] + b[0], a[1] + b[1], m21(a[2], b[2]))
    inv21 = lambda a: (-a[0], -a[1], i21(a[2]))
    id21 = (0, 0, (0, 0))
    gs21 = [id21, (1, 0, (1, 0)), (0, 1, (0, 1))]
    gi21 = [inv21(g) for g in gs21]
    by21 = collections.defaultdict(list)
    buf21 = [0] * 8
    v0_21, v1_21 = {(0, 0)}, set()

    def dfs21(pos: int, cur, pc: int):
        if pos == 8:
            if cur[2] != (0, 0):
                by21[cur].append(("".join(str(c) for c in buf21), frozenset(v0_21 - {(0, 0), cur[2]}), frozenset(v1_21)))
            return
        ev = (pos % 2 == 0)
        for c in (0, 1, 2):
            if c == pc:
                continue
            nc = mul21(cur, gs21[c] if ev else gi21[c])
            v = v1_21 if ev else v0_21
            if nc[2] in v:
                continue
            v.add(nc[2])
            buf21[pos] = c
            dfs21(pos + 1, nc, c)
            v.remove(nc[2])

    dfs21(0, id21, -1)
    f21_t8 = 0
    for ws in by21.values():
        if len(ws) < 3:
            continue
        by_se = collections.defaultdict(list)
        for it in ws:
            by_se[(it[0][0], it[0][-1])].append(it)
        for perm in itertools.permutations(("0", "1", "2")):
            ks = [("0", perm[0]), ("1", perm[1]), ("2", perm[2])]
            if all(k in by_se for k in ks):
                for _, i0, j0 in by_se[ks[0]]:
                    for _, i1, j1 in by_se[ks[1]]:
                        if not (i0 & i1 or j0 & j1):
                            u0, v0_s = i0 | i1, j0 | j1
                            for _, i2, j2 in by_se[ks[2]]:
                                if not (u0 & i2 or v0_s & j2):
                                    f21_t8 += 1
    assert f21_t8 == 0

    # Laurent polynomial Z[t^+-1] |> Z resultant/GCD elimination across ORBIT_A_5 and ORBIT_B_3
    def laur_analyze(wit_list, g1_l, g2_l, max_k_lim: int):
        csets, mks = [], []
        for w in wit_list:
            assert z2_bal(w, _laurent_mul, _laurent_inv, LAUR_ID, g1_l, g2_l)
            ep, s0, s1 = trace_theta(w, _laurent_mul, _laurent_inv, LAUR_ID, [LAUR_ID, g1_l, g2_l])
            diffs = {ep}
            for arr in (s0, s1):
                for i in range(len(arr)):
                    for j in range(i + 1, len(arr)):
                        diffs.add(_laurent_mul(arr[j], _laurent_inv(arr[i])))
            mk = max(abs(k) for _, k in diffs)
            assert mk <= max_k_lim
            mks.append(mk)
            cores = set()
            for p_fs, k in diffs:
                if k == 0 and p_fs:
                    poly, g = _poly_from_fs(p_fs)
                    assert all(q == 2 for q in factor_pollard(g))
                    core = _strip_small_cyc_z(poly)
                    if len(core) > 1:
                        cores.add(core)
            csets.append(cores)

        def surv(sub_sets, q: int):
            cur = [list(x) for x in sub_sets[0]]
            for ps in sub_sets[1:]:
                nxt = []
                for a in cur:
                    for b in ps:
                        gd = _strip_small_cyc_mod(_poly_gcd_mod(a, b, q), q)
                        if len(gd) > 1:
                            nxt.append(gd)
                if not nxt:
                    return []
                cur = [list(x) for x in set(tuple(x) for x in nxt)]
            return sorted({tuple((c * pow(p[-1], -1, q)) % q for c in p) for p in cur})

        assert not (csets[0] & csets[1])
        p01 = set()
        for p1 in csets[0]:
            for p2 in csets[1]:
                rv = abs(poly_res(list(p1), list(p2)))
                assert rv != 0
                p01.update(q for q in factor_pollard(rv) if q > 2)
        real01 = [q for q in sorted(p01) if surv(csets[:2], q)]
        out_surv = {str(q): [list(f) for f in surv(csets, q)] for q in real01 if surv(csets, q)}
        return mks, real01, out_surv

    mks_a, real01_a, surv_a = laur_analyze(ORBIT_A_5, LAUR_ONE, (frozenset(), 1), 3)
    assert real01_a == [3, 5, 11, 13, 17, 23] and surv_a == {"3": [[2, 1, 1], [2, 2, 1]], "11": [[2, 1], [5, 1], [6, 1], [9, 1]]}

    mks_b, real01_b, surv_b = laur_analyze(ORBIT_B_3, (frozenset(), 1), (frozenset({(0, 1)}), 2), 5)
    assert real01_b == [11, 13] and surv_b == {}

    # 6 finite Orbit A residual closures
    for c1, key in ((1, "F9C8_a"), (2, "F9C8_b")):
        def mt(v, k, c1=c1):
            a, b = v
            for _ in range(k % 8):
                a, b = (-b * 2) % 3, (a - b * c1) % 3
            return (a, b)
        mf = lambda u, v, mt=mt: (((u[0][0] + mt(v[0], u[1])[0]) % 3, (u[0][1] + mt(v[0], u[1])[1]) % 3), (u[1] + v[1]) % 8)
        iv = lambda u, mt=mt: (mt(((-u[0][0]) % 3, (-u[0][1]) % 3), (-u[1]) % 8), (-u[1]) % 8)
        assert z2_bal(FINITE_ORBIT_A_PATCHES[key], mf, iv, ((0, 0), 0), ((1, 0), 0), ((0, 0), 1))
    for key, ev, tv in (("C11_5_C5", 5, 5), ("C11_9_C5", 5, 9), ("C11_2_C10", 10, 2), ("C11_6_C10", 10, 6)):
        mf = lambda a, b, e=ev, t=tv: ((a[0] + pow(t, a[1], 11) * b[0]) % 11, (a[1] + b[1]) % e)
        iv = lambda a, e=ev, t=tv: ((-pow(t, (-a[1]) % e, 11) * a[0]) % 11, (-a[1]) % e)
        assert z2_bal(FINITE_ORBIT_A_PATCHES[key], mf, iv, (0, 0), (1, 0), (0, 1))

    # 4 mixed-eigenvalue reducible Orbit A direct-sum closures
    def mt_f9_both(v1, v2, k):
        a1, b1 = v1
        a2, b2 = v2
        for _ in range(k % 8):
            a1, b1 = (-b1 * 2) % 3, (a1 - b1 * 1) % 3
            a2, b2 = (-b2 * 2) % 3, (a2 - b2 * 2) % 3
        return (a1, b1), (a2, b2)
    mf_f9d = lambda u, v: (
        ((u[0][0] + mt_f9_both(v[0], v[1], u[2])[0][0]) % 3, (u[0][1] + mt_f9_both(v[0], v[1], u[2])[0][1]) % 3),
        ((u[1][0] + mt_f9_both(v[0], v[1], u[2])[1][0]) % 3, (u[1][1] + mt_f9_both(v[0], v[1], u[2])[1][1]) % 3),
        (u[2] + v[2]) % 8,
    )
    iv_f9d = lambda u: (
        mt_f9_both(((-u[0][0]) % 3, (-u[0][1]) % 3), ((-u[1][0]) % 3, (-u[1][1]) % 3), (-u[2]) % 8)[0],
        mt_f9_both(((-u[0][0]) % 3, (-u[0][1]) % 3), ((-u[1][0]) % 3, (-u[1][1]) % 3), (-u[2]) % 8)[1],
        (-u[2]) % 8,
    )
    assert z2_bal(REDUCIBLE_ORBIT_A_PATCHES["F9_2_t12_C8"], mf_f9d, iv_f9d, ((0, 0), (0, 0), 0), ((1, 0), (1, 0), 0), ((0, 0), (0, 0), 1))
    for key, qv, ev, t1, t2 in (
        ("C5_2_diag23_C4", 5, 4, 2, 3),
        ("C11_2_diag59_C5", 11, 5, 5, 9),
        ("C11_2_diag26_C10", 11, 10, 2, 6),
    ):
        mf = lambda a, b, q=qv, e=ev, t1=t1, t2=t2: (
            (a[0] + pow(t1, a[2], q) * b[0]) % q,
            (a[1] + pow(t2, a[2], q) * b[1]) % q,
            (a[2] + b[2]) % e,
        )
        iv = lambda a, q=qv, e=ev, t1=t1, t2=t2: (
            (-pow(t1, (-a[2]) % e, q) * a[0]) % q,
            (-pow(t2, (-a[2]) % e, q) * a[1]) % q,
            (-a[2]) % e,
        )
        assert z2_bal(REDUCIBLE_ORBIT_A_PATCHES[key], mf, iv, (0, 0, 0), (1, 1, 0), (0, 0, 1))

    # Exhaustive all-orbit closure of F_20, F_42, F_9 |> C_4
    def any_z2(s3_w, fm, fi, fid, g1, g2) -> bool:
        mul = lambda a, b: (a[0] + b[0], a[1] + b[1], fm(a[2], b[2]))
        inv = lambda a: (-a[0], -a[1], fi(a[2]))
        ide = (0, 0, fid)
        gens = [ide, (1, 0, g1), (0, 1, g2)]
        ginv = [inv(g) for g in gens]
        return any(is_theta(sw, mul, inv, ide, gs) and is_theta(sw, fm, fi, fid, [g[2] for g in gs]) for sw in s3_w for gs in (gens, ginv))

    s3_f20a, s3_f20b = s3_closure([W_Z2_F20_A]), s3_closure([W_Z2_F20_B])
    for t in (2, 3):
        m = lambda a, b, t=t: ((a[0] + pow(t, a[1], 5) * b[0]) % 5, (a[1] + b[1]) % 4)
        iv = lambda a, t=t: ((-pow(t, (-a[1]) % 4, 5) * a[0]) % 5, (-a[1]) % 4)
        for u in (1, 2, 3, 4):
            for k in (1, 3):
                assert any_z2(s3_f20a, m, iv, (0, 0), (u, 0), (0, k))
                assert any_z2(s3_f20b, m, iv, (0, 0), (0, k), (u, 2))

    s3_f42 = s3_closure(F42_Z2_WITS)
    for t in (3, 5):
        m = lambda a, b, t=t: ((a[0] + pow(t, a[1], 7) * b[0]) % 7, (a[1] + b[1]) % 6)
        iv = lambda a, t=t: ((-pow(t, (-a[1]) % 6, 7) * a[0]) % 7, (-a[1]) % 6)
        for k1 in range(6):
            for k2 in range(6):
                if math.gcd(math.gcd(k1, k2), 6) != 1:
                    continue
                g1, g2 = ((1, 0), (0, k2)) if k1 == 0 else (((0, k1), (1, 0)) if k2 == 0 else ((0, k1), (1, k2)))
                assert any_z2(s3_f42, m, iv, (0, 0), g1, g2)

    s3_f9a, s3_f9b = s3_closure([W_Z2_F9C4_A]), s3_closure([W_Z2_F9C4_B])
    for sgn in (1, 3):
        def act9(v, k: int, s=sgn):
            x, y = v
            k = (k * s) % 4
            return (x, y) if k == 0 else (((-y) % 3, x) if k == 1 else (((-x) % 3, (-y) % 3) if k == 2 else (y, (-x) % 3)))
        m = lambda a, b, ac=act9: (((a[0][0] + ac(b[0], a[1])[0]) % 3, (a[0][1] + ac(b[0], a[1])[1]) % 3), (a[1] + b[1]) % 4)
        iv = lambda a, ac=act9: (ac(((-a[0][0]) % 3, (-a[0][1]) % 3), (-a[1]) % 4), (-a[1]) % 4)
        for u in [(a, b) for a in range(3) for b in range(3) if (a, b) != (0, 0)]:
            for k in (1, 3):
                assert any_z2(s3_f9a, m, iv, ((0, 0), 0), (u, 0), ((0, 0), k))
                assert any_z2(s3_f9b, m, iv, ((0, 0), 0), ((0, 0), k), (u, 2))

    # Physical dl=3, O_2=1, central kernel B != 1 controls
    mp3 = _cyc_mats(3, 5, 2, 4)
    mv3 = lambda M, v: tuple(sum(M[i][j] * v[j] for j in range(4)) % 3 for i in range(4))
    mf20 = lambda u, v: ((u[0] + pow(2, u[1], 5) * v[0]) % 5, (u[1] + v[1]) % 4)
    if20 = lambda u: ((-pow(2, (-u[1]) % 4, 5) * u[0]) % 5, (-u[1]) % 4)
    mg1 = lambda a, b: (tuple((a[0][i] + mv3(mp3[a[2]], b[0])[i]) % 3 for i in range(4)), (a[1] + b[1]) % 7, mf20(a[2], b[2]))
    ig1 = lambda a: (mv3(mp3[if20(a[2])], tuple((-z) % 3 for z in a[0])), (-a[1]) % 7, if20(a[2]))
    cl_1, aw_1 = lift_theta_to_cycle(W_Z2_F20_B, mg1, ig1, ((0, 0, 0, 0), 0, (0, 0)), [((0, 0, 0, 0), 0, (0, 0)), ((1, 2, 0, 1), 1, (0, 1)), ((0, 1, 2, 1), 0, (1, 2))])

    mp5 = _cyc_mats(5, 7, 3, 6)
    mv5 = lambda M, v: tuple(sum(M[i][j] * v[j] for j in range(6)) % 5 for i in range(6))
    mf42 = lambda u, v: ((u[0] + pow(3, u[1], 7) * v[0]) % 7, (u[1] + v[1]) % 6)
    if42 = lambda u: ((-pow(3, (-u[1]) % 6, 7) * u[0]) % 7, (-u[1]) % 6)
    mg2 = lambda a, b: (tuple((a[0][i] + mv5(mp5[a[2]], b[0])[i]) % 5 for i in range(6)), (a[1] + b[1]) % 11, mf42(a[2], b[2]))
    ig2 = lambda a: (mv5(mp5[if42(a[2])], tuple((-z) % 5 for z in a[0])), (-a[1]) % 11, if42(a[2]))
    cl_2, aw_2 = lift_theta_to_cycle(F42_Z2_WITS[2], mg2, ig2, ((0,) * 6, 0, (0, 0)), [((0,) * 6, 0, (0, 0)), ((1, 0, 2, 1, 3, 4), 1, (0, 5)), ((0, 2, 1, 4, 0, 1), 2, (1, 2))])

    def perm_aff(vec, x: int, k: int, p_q: int, t_q: int):
        tk = pow(t_q, k, p_q)
        out = [0] * p_q
        for j in range(p_q):
            out[(x + tk * j) % p_q] = vec[j]
        return tuple(out)

    mc17 = lambda u, v: ((u[0] + pow(2, u[1], 17) * v[0]) % 17, (u[1] + v[1]) % 8)
    ic17 = lambda u: ((-pow(2, (-u[1]) % 8, 17) * u[0]) % 17, (-u[1]) % 8)
    mg4 = lambda a, b: (tuple((a[0][i] + perm_aff(b[0], a[2][0], a[2][1], 17, 2)[i]) % 5 for i in range(17)), (a[1] + b[1]) % 9, mc17(a[2], b[2]))
    ig4 = lambda a: (perm_aff(tuple((-z) % 5 for z in a[0]), ic17(a[2])[0], ic17(a[2])[1], 17, 2), (-a[1]) % 9, ic17(a[2]))
    id4 = ((0,) * 17, 0, (0, 0))
    gens4 = [id4, ((1, 2, 0, 3, 4, 1, 0, 2, 3, 1, 4, 0, 2, 1, 3, 4, 0), 1, (0, 1)), ((0, 1, 3, 2, 4, 0, 2, 1, 4, 3, 0, 1, 2, 4, 3, 1, 2), 2, (1, 2))]
    w_hit = next(w for w in ORBIT_B_3 if is_theta(w, mc17, ic17, (0, 0), [(0, 0), (0, 1), (1, 2)]))
    cl_4, aw_4 = lift_theta_to_cycle(w_hit, mg4, ig4, id4, gens4)
    assert (cl_1, aw_1) == (64, "01012102")
    assert (cl_2, aw_2) == (256, "0101012010201212")
    assert (cl_4, aw_4) == (256, "0101012010201212")

    return {
        "orbit_A_bad_e4": [5],
        "orbit_A_bad_e6": [],
        "orbit_A_5_max_k": mks_a,
        "orbit_A_5_surviving": surv_a,
        "finite_6_plus_4_reducible_patches_verified": True,
        "orbit_A_e3_F21_theta8": 0,
        "orbit_B_3_max_k": mks_b,
        "orbit_B_3_surviving": [],
        "F20_F42_F9C4_all_orbits_closed": True,
        "central_controls": {"C7xF20": cl_1, "C11xF42": cl_2, "C9xC17C8": cl_4},
    }


def run(write_certs: bool = False) -> dict:
    t0 = time.monotonic()
    payload = {
        "paper": "Paper VIII: Exception-Free Even Frobenius, Universal Inversion Quotients, M_2 Barrier, and Universal Central-Metabelian Frobenius Lifting",
        "status": "PASS",
        "section1_exception_free_frob": verify_section1_exception_free_even_frobenius(),
        "section2_universal_inversion": verify_section2_universal_inversion_and_cutwidth(),
        "section3_m2_barrier_and_duality": verify_section3_m2_barrier_and_shore1_duality(),
        "section4_central_metabelian_frob": verify_section4_universal_central_frobenius(),
    }
    serialized = json.dumps(payload, indent=2) + "\n"
    if write_certs:
        CERT_PATH.parent.mkdir(parents=True, exist_ok=True)
        CERT_PATH.write_text(serialized, encoding="utf-8")
    elif CERT_PATH.exists():
        assert CERT_PATH.read_text(encoding="utf-8") == serialized, "Certificate byte-for-byte mismatch!"
    out = dict(payload)
    out["elapsed_seconds"] = round(time.monotonic() - t0, 3)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-certificates", action="store_true")
    args = parser.parse_args()
    res = run(write_certs=args.write_certificates)
    print(json.dumps({
        "status": res["status"],
        "elapsed_seconds": res["elapsed_seconds"],
        "f20_orbit_b_cycles": [
            res["section1_exception_free_frob"]["F3_4_rtimes_F20_order1620_cycle"],
            res["section1_exception_free_frob"]["F7_4_rtimes_F20_order48020_cycle"],
            res["section1_exception_free_frob"]["C2_4_rtimes_F20_order320_cycle"],
        ],
        "m2_barrier": res["section3_m2_barrier_and_duality"]["free_M2_barrier"],
        "central_orbitA_surviving": res["section4_central_metabelian_frob"]["orbit_A_5_surviving"],
        "central_orbitB_surviving": res["section4_central_metabelian_frob"]["orbit_B_3_surviving"],
        "central_controls": res["section4_central_metabelian_frob"]["central_controls"],
    }, indent=2))
