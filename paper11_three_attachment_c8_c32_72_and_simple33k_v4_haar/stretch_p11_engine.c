#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#ifdef _WIN32
#define EG_EXPORT __declspec(dllexport)
#else
#define EG_EXPORT __attribute__((visibility("default")))
#endif
#if defined(_MSC_VER) && (defined(_M_X64) || defined(_M_ARM64))
#include <intrin.h>
static inline void eg_bsf64(unsigned long *idx, uint64_t x) {
    _BitScanForward64(idx, x);
}
#elif defined(__GNUC__) || defined(__clang__)
static inline void eg_bsf64(unsigned long *idx, uint64_t x) {
    *idx = (unsigned long)__builtin_ctzll(x);
}
#else
static inline void eg_bsf64(unsigned long *idx, uint64_t x) {
    unsigned long k = 0;
    while ((x & 1ULL) == 0ULL) { x >>= 1; k++; }
    *idx = k;
}
#endif

#define MAXN 128
#define MAX_PATHS 2048
#define MAX_EXITS 512

typedef struct {
    uint64_t lo, hi;
} Mask;

static inline Mask m_bit(int u) {
    Mask m = {0, 0};
    if (u < 64) m.lo = 1ULL << u;
    else m.hi = 1ULL << (u - 64);
    return m;
}

static inline int m_test(Mask m, int u) {
    return (u < 64) ? (int)((m.lo >> u) & 1ULL) : (int)((m.hi >> (u - 64)) & 1ULL);
}

static inline Mask m_set(Mask m, int u) {
    if (u < 64) m.lo |= (1ULL << u);
    else m.hi |= (1ULL << (u - 64));
    return m;
}

static inline Mask m_or(Mask a, Mask b) {
    Mask m = {a.lo | b.lo, a.hi | b.hi};
    return m;
}

static inline int m_disj(Mask a, Mask b) {
    return ((a.lo & b.lo) | (a.hi & b.hi)) == 0ULL;
}

static inline Mask m_andnot(Mask a, Mask b) {
    Mask m = {a.lo & ~b.lo, a.hi & ~b.hi};
    return m;
}

typedef struct {
    int n;
    uint8_t deg[MAXN];
    uint8_t adj[MAXN][4];
} Graph;

static inline void g_init(Graph *g, int n) {
    g->n = n;
    memset(g->deg, 0, (size_t)n);
}

static inline void g_add_edge(Graph *g, int u, int v) {
    g->adj[u][g->deg[u]++] = (uint8_t)v;
    g->adj[v][g->deg[v]++] = (uint8_t)u;
}

static inline void g_pop_edge(Graph *g, int u, int v) {
    g->deg[u]--;
    g->deg[v]--;
}

static inline int g_has_edge(const Graph *g, int u, int v) {
    for (int i = 0; i < g->deg[u]; ++i) {
        if (g->adj[u][i] == v) return 1;
    }
    return 0;
}

static inline int g_add_path(const Graph *src, Graph *dst, int v, int w, int L) {
    if (src->n + L - 1 >= MAXN) return 0;
    *dst = *src;
    int p = v;
    for (int k = 0; k < L - 1; ++k) {
        int nid = dst->n++;
        dst->deg[nid] = 0;
        g_add_edge(dst, p, nid);
        p = nid;
    }
    g_add_edge(dst, p, w);
    return 1;
}

static inline int is_forb(int len, uint64_t fm) {
    return (len >= 0 && len < 64) ? (int)((fm >> len) & 1ULL) : 0;
}

static void dfs_plens_rec(const Graph *g, int u, int d, int max_d, Mask vis, uint64_t *masks) {
    int du = g->deg[u];
    for (int i = 0; i < du; ++i) {
        int nb = g->adj[u][i];
        if (m_test(vis, nb)) continue;
        int prev = u, cur = nb, cd = d + 1;
        Mask cvis = m_set(vis, cur);
        masks[cur] |= (1ULL << cd);
        while (g->deg[cur] == 2 && cd < max_d) {
            int nxt = (g->adj[cur][0] == prev) ? g->adj[cur][1] : g->adj[cur][0];
            if (m_test(cvis, nxt)) { cur = -1; break; }
            prev = cur;
            cur = nxt;
            cd++;
            cvis = m_set(cvis, cur);
            masks[cur] |= (1ULL << cd);
        }
        if (cur >= 0 && cd < max_d) {
            dfs_plens_rec(g, cur, cd, max_d, cvis, masks);
        }
    }
}

static void dfs_plens(const Graph *g, int u, int d, int max_d, Mask vis, uint64_t *masks) {
    if (d > 0) masks[u] |= (1ULL << d);
    if (d >= max_d) return;
    dfs_plens_rec(g, u, d, max_d, vis, masks);
}

typedef struct {
    int d;
    Mask m;
} PathRec;

typedef struct {
    int cnt, ovf;
    PathRec p[MAX_PATHS];
} PathList;

static void dfs_paths(const Graph *g, int u, int target, int d, Mask vis, Mask strip_mask, PathList *out) {
    if (u == target) {
        if (out->cnt < MAX_PATHS) {
            out->p[out->cnt].d = d;
            out->p[out->cnt].m = m_andnot(vis, strip_mask);
            out->cnt++;
        } else {
            out->ovf = 1;
        }
        return;
    }
    int du = g->deg[u];
    for (int i = 0; i < du; ++i) {
        int nb = g->adj[u][i];
        if (m_test(vis, nb)) continue;
        int prev = u, cur = nb, cd = d + 1;
        Mask cvis = m_set(vis, cur);
        while (cur != target && g->deg[cur] == 2) {
            int nxt = (g->adj[cur][0] == prev) ? g->adj[cur][1] : g->adj[cur][0];
            if (m_test(cvis, nxt)) { cur = -1; break; }
            prev = cur;
            cur = nxt;
            cd++;
            cvis = m_set(cvis, cur);
        }
        if (cur >= 0) dfs_paths(g, cur, target, cd, cvis, strip_mask, out);
    }
}

static int get_01_paths(const Graph *g, PathList *out) {
    out->cnt = 0;
    out->ovf = 0;
    Mask strip = {3ULL, 0ULL};
    dfs_paths(g, 0, 1, 0, m_bit(0), strip, out);
    return !out->ovf;
}

#define MAX_V_PATHS 1024

typedef struct {
    int cnt, ovf;
    PathRec p[MAX_V_PATHS];
} SmallPathList;

typedef struct {
    SmallPathList p0[MAXN];
    SmallPathList p1[MAXN];
    int16_t e_min[MAXN][MAXN];
    int16_t e_max[MAXN][MAXN];
    int16_t e_cyc[MAXN][MAXN];
    uint8_t e_done[MAXN][MAXN];
} PrecompPaths;

static void dfs_collect_all(const Graph *g, int u, int forbid_v, int d, Mask vis, SmallPathList *dest, int *ovf) {
    int du = g->deg[u];
    for (int i = 0; i < du; ++i) {
        int nb = g->adj[u][i];
        if (nb == forbid_v || m_test(vis, nb)) continue;
        int prev = u, cur = nb, cd = d + 1;
        Mask cvis = m_set(vis, cur);
        while (g->deg[cur] == 2 && cur >= 2) {
            SmallPathList *sl = &dest[cur];
            if (sl->cnt < MAX_V_PATHS) {
                sl->p[sl->cnt].d = cd;
                sl->p[sl->cnt].m = cvis;
                sl->cnt++;
            } else {
                sl->ovf = 1;
                *ovf = 1;
                return;
            }
            int nxt = (g->adj[cur][0] == prev) ? g->adj[cur][1] : g->adj[cur][0];
            if (nxt == forbid_v || m_test(cvis, nxt)) { cur = -1; break; }
            prev = cur;
            cur = nxt;
            cd++;
            cvis = m_set(cvis, cur);
        }
        if (cur >= 0) {
            dfs_collect_all(g, cur, forbid_v, cd, cvis, dest, ovf);
            if (*ovf) return;
        }
    }
}

static int precompute_01_side_paths(const Graph *g, const int *deg2, int nd2, PrecompPaths *pp) {
    for (int i = 0; i < nd2; ++i) {
        int v = deg2[i];
        pp->p0[v].cnt = 0; pp->p0[v].ovf = 0;
        pp->p1[v].cnt = 0; pp->p1[v].ovf = 0;
    }
    for (int i = 0; i < nd2; ++i) {
        int vi = deg2[i];
        for (int j = i + 1; j < nd2; ++j) {
            int vj = deg2[j];
            pp->e_done[vi][vj] = 0;
            pp->e_done[vj][vi] = 0;
        }
    }
    int ovf = 0;
    dfs_collect_all(g, 0, 1, 0, m_bit(0), pp->p0, &ovf);
    if (ovf) return 0;
    dfs_collect_all(g, 1, 0, 0, m_bit(1), pp->p1, &ovf);
    return !ovf;
}

typedef struct {
    PathList np;
} EdgeScratch;

static int edge_01_stats_cached(const PathList *old_p, int v, int w, int *min_oh_o, int *max_oh_o, int *max_cyc_oh_o, PrecompPaths *pp, EdgeScratch *sc) {
    if (pp->e_done[v][w]) {
        *min_oh_o = pp->e_min[v][w];
        *max_oh_o = pp->e_max[v][w];
        *max_cyc_oh_o = pp->e_cyc[v][w];
        return 1;
    }
    int min_oh = 999, max_oh = -1, max_cyc_oh = -1;
    sc->np.cnt = 0;
    Mask strip01 = {3ULL, 0ULL};
    int ab[2][2] = {{v, w}, {w, v}};
    for (int dir = 0; dir < 2; ++dir) {
        int a = ab[dir][0], b = ab[dir][1];
        const SmallPathList *p0 = &pp->p0[a];
        const SmallPathList *p1 = &pp->p1[b];
        if (p0->cnt == 0 || p1->cnt == 0) continue;
        for (int i = 0; i < p0->cnt; ++i) {
            Mask m0 = p0->p[i].m;
            if (m_test(m0, b)) continue;
            int d0 = p0->p[i].d;
            for (int j = 0; j < p1->cnt; ++j) {
                Mask m1 = p1->p[j].m;
                if (m_disj(m0, m1)) {
                    int oh = d0 + p1->p[j].d;
                    if (oh < min_oh) min_oh = oh;
                    if (oh > max_oh) max_oh = oh;
                    if (sc->np.cnt < MAX_PATHS) {
                        sc->np.p[sc->np.cnt].d = oh;
                        sc->np.p[sc->np.cnt].m = m_andnot(m_or(m0, m1), strip01);
                        sc->np.cnt++;
                    } else {
                        return 0;
                    }
                }
            }
        }
    }
    if (max_oh >= 0) {
        for (int i = 0; i < sc->np.cnt; ++i) {
            Mask mi = sc->np.p[i].m;
            int di = sc->np.p[i].d;
            for (int j = 0; j < old_p->cnt; ++j) {
                if (m_disj(mi, old_p->p[j].m)) {
                    int c = di + old_p->p[j].d;
                    if (c > max_cyc_oh) max_cyc_oh = c;
                }
            }
        }
    }
    pp->e_min[v][w] = pp->e_min[w][v] = (int16_t)min_oh;
    pp->e_max[v][w] = pp->e_max[w][v] = (int16_t)max_oh;
    pp->e_cyc[v][w] = pp->e_cyc[w][v] = (int16_t)max_cyc_oh;
    pp->e_done[v][w] = pp->e_done[w][v] = 1;
    *min_oh_o = min_oh;
    *max_oh_o = max_oh;
    *max_cyc_oh_o = max_cyc_oh;
    return 1;
}

static void get_bip_colors(const Graph *g, int *col) {
    for (int i = 0; i < g->n; ++i) col[i] = -1;
    int q[MAXN], qh = 0, qt = 0;
    col[0] = 0;
    q[qt++] = 0;
    while (qh < qt) {
        int u = q[qh++], cu = 1 - col[u];
        for (int i = 0; i < g->deg[u]; ++i) {
            int nb = g->adj[u][i];
            if (col[nb] == -1) {
                col[nb] = cu;
                q[qt++] = nb;
            }
        }
    }
}

typedef struct {
    uint16_t w, L;
} Exit;

typedef struct {
    int nex, v, moh;
    Exit exs[MAX_EXITS];
} Cand;

typedef struct {
    EdgeScratch esc;
    PathList old_p[6];
    PrecompPaths pp[7];
    Cand cands[5][MAXN];
} ThreadWS;

static int fast_exits_for_v(
    const Graph *g, const PathList *old_p, int v, const int *deg2, int nd2,
    int min_s, int M_lim, int max_cyc, int bip_only, const int *col,
    uint64_t forb_mask, int max_forb, int stop_on_any,
    int *min_oh_v_o, Exit *exits_out, int max_exits, PrecompPaths *pp, EdgeScratch *esc
) {
    uint64_t plens[MAXN];
    int plens_ready = 0;
    int n_ex = 0, min_oh_v = 999;
    for (int idx = 0; idx < nd2; ++idx) {
        int w = deg2[idx];
        if (w == v) continue;
        int min_oh, max_oh, max_cyc_oh;
        if (!edge_01_stats_cached(old_p, v, w, &min_oh, &max_oh, &max_cyc_oh, pp, esc)) return -2;
        if (max_oh < 1) {
            *min_oh_v_o = -1;
            return -1;
        }
        if (max_oh < min_oh_v) min_oh_v = max_oh;
        int hi = M_lim - max_oh;
        if (max_cyc_oh >= 0 && max_cyc - max_cyc_oh < hi) hi = max_cyc - max_cyc_oh;
        if (hi < 1) continue;
        int lo = min_s - min_oh;
        if (lo < 1) lo = 1;
        if (lo > hi) continue;
        int step = 1;
        if (bip_only) {
            int par = (col[v] ^ col[w]) ? 1 : 2;
            if ((lo & 1) != (par & 1)) lo++;
            step = 2;
            if (lo > hi) continue;
        }
        if (!plens_ready) {
            memset(plens, 0, sizeof(uint64_t) * (size_t)g->n);
            dfs_plens(g, v, 0, max_forb - 1, m_bit(v), plens);
            plens_ready = 1;
        }
        uint64_t pm = plens[w];
        int w_adj = g_has_edge(g, v, w);
        for (int L = lo; L <= hi; L += step) {
            if (L == 1 && w_adj) continue;
            int bad = 0;
            uint64_t fm = forb_mask;
            while (fm) {
                unsigned long f;
                eg_bsf64(&f, fm);
                fm &= fm - 1;
                if (L < (int)f && ((pm >> ((int)f - L)) & 1ULL)) {
                    bad = 1;
                    break;
                }
            }
            if (bad) continue;
            if (n_ex < max_exits) {
                exits_out[n_ex].w = (uint16_t)w;
                exits_out[n_ex].L = (uint16_t)L;
            } else {
                return -2;
            }
            n_ex++;
            if (stop_on_any) {
                *min_oh_v_o = min_oh_v;
                return n_ex;
            }
        }
    }
    *min_oh_v_o = min_oh_v;
    return n_ex;
}

static int dead_v_1step(const Graph *g, int min_s, int M_lim, int max_cyc, int bip_only, uint64_t forb_mask, int max_forb, int *moh_o, int *ovf, ThreadWS *ws) {
    int col[MAXN];
    if (bip_only) get_bip_colors(g, col);
    if (!get_01_paths(g, &ws->old_p[0])) {
        *ovf = 1;
        return 0;
    }
    int deg2[MAXN], nd2 = 0;
    for (int v = 2; v < g->n; ++v) if (g->deg[v] == 2) deg2[nd2++] = v;
    if (!precompute_01_side_paths(g, deg2, nd2, &ws->pp[0])) {
        *ovf = 1;
        return 0;
    }
    Exit tmp[2];
    for (int i = 0; i < nd2; ++i) {
        int moh;
        int nex = fast_exits_for_v(g, &ws->old_p[0], deg2[i], deg2, nd2, min_s, M_lim, max_cyc, bip_only, col, forb_mask, max_forb, 1, &moh, tmp, 2, &ws->pp[0], &ws->esc);
        if (nex == -2) {
            *ovf = 1;
            return 0;
        }
        if (nex == 0) {
            *moh_o = moh;
            return 1;
        }
    }
    return 0;
}

static int dead_v_kstep(const Graph *g, int min_s, int M_lim, int max_cyc, int bip_only, uint64_t forb_mask, int max_forb, int max_depth, int *moh_o, int *ovf, ThreadWS *ws) {
    int col[MAXN];
    if (bip_only) get_bip_colors(g, col);
    PathList *op = &ws->old_p[max_depth];
    if (!get_01_paths(g, op)) {
        *ovf = 1;
        return 0;
    }
    int deg2[MAXN], nd2 = 0;
    for (int v = 2; v < g->n; ++v) if (g->deg[v] == 2) deg2[nd2++] = v;
    PrecompPaths *pp = &ws->pp[max_depth];
    if (!precompute_01_side_paths(g, deg2, nd2, pp)) {
        *ovf = 1;
        return 0;
    }
    Cand *cands = ws->cands[max_depth];
    int nc = 0;
    for (int i = 0; i < nd2; ++i) {
        int moh;
        int nex = fast_exits_for_v(g, op, deg2[i], deg2, nd2, min_s, M_lim, max_cyc, bip_only, col, forb_mask, max_forb, (max_depth == 1), &moh, cands[nc].exs, MAX_EXITS, pp, &ws->esc);
        if (nex == -2) {
            *ovf = 1;
            return 0;
        }
        if (nex == 0) {
            *moh_o = moh;
            return 1;
        }
        if (nex > 0 && max_depth >= 2) {
            cands[nc].nex = nex;
            cands[nc].v = deg2[i];
            cands[nc].moh = moh;
            nc++;
        }
    }
    if (max_depth == 1) return 0;
    int order[MAXN];
    for (int i = 0; i < nc; ++i) order[i] = i;
    for (int i = 1; i < nc; ++i) {
        int key = order[i], j = i - 1;
        while (j >= 0 && cands[order[j]].nex > cands[key].nex) {
            order[j + 1] = order[j];
            j--;
        }
        order[j + 1] = key;
    }
    int lim2 = nc < 10 ? nc : 10;
    for (int ci = 0; ci < lim2; ++ci) {
        Cand *cc = &cands[order[ci]];
        int all_ok = 1, min_mo = cc->moh;
        for (int e = 0; e < cc->nex; ++e) {
            Graph g2;
            if (!g_add_path(g, &g2, cc->v, cc->exs[e].w, cc->exs[e].L)) {
                *ovf = 1;
                return 0;
            }
            int mo2 = 999;
            if (!dead_v_1step(&g2, min_s, M_lim, max_cyc, bip_only, forb_mask, max_forb, &mo2, ovf, ws)) {
                all_ok = 0;
                break;
            }
            if (mo2 < min_mo) min_mo = mo2;
        }
        if (all_ok) {
            *moh_o = min_mo;
            return 2;
        }
    }
    if (max_depth >= 3) {
        int lim3 = nc < 8 ? nc : 8;
        for (int ci = 0; ci < lim3; ++ci) {
            Cand *cc = &cands[order[ci]];
            int all_ok = 1, min_mo = cc->moh;
            for (int e = 0; e < cc->nex; ++e) {
                Graph g2;
                if (!g_add_path(g, &g2, cc->v, cc->exs[e].w, cc->exs[e].L)) {
                    *ovf = 1;
                    return 0;
                }
                int mo2 = 999;
                if (!dead_v_kstep(&g2, min_s, M_lim, max_cyc, bip_only, forb_mask, max_forb, 2, &mo2, ovf, ws)) {
                    all_ok = 0;
                    break;
                }
                if (mo2 < min_mo) min_mo = mo2;
            }
            if (all_ok) {
                *moh_o = min_mo;
                return 3;
            }
        }
    }
    if (max_depth >= 4) {
        int lim4 = nc < 5 ? nc : 5;
        for (int ci = 0; ci < lim4; ++ci) {
            Cand *cc = &cands[order[ci]];
            int all_ok = 1, min_mo = cc->moh;
            for (int e = 0; e < cc->nex; ++e) {
                Graph g2;
                if (!g_add_path(g, &g2, cc->v, cc->exs[e].w, cc->exs[e].L)) {
                    *ovf = 1;
                    return 0;
                }
                int mo2 = 999;
                if (!dead_v_kstep(&g2, min_s, M_lim, max_cyc, bip_only, forb_mask, max_forb, 3, &mo2, ovf, ws)) {
                    all_ok = 0;
                    break;
                }
                if (mo2 < min_mo) min_mo = mo2;
            }
            if (all_ok) {
                *moh_o = min_mo;
                return 4;
            }
        }
    }
    return 0;
}

static int cross_spider_fast_ok(int qa, int qb, int w1, int w2, int w3, int l1, int l2, int l3, int min_s, int M_lim, uint64_t fm) {
    if (qa < min_s || qa > M_lim || qb < min_s || qb > M_lim || is_forb(qa + qb, fm)) return 0;
    int dw = w2 - w1;
    int c1 = dw + l1 + l2, c2 = w1 + l1 + l3 + w3, c3 = (qa - w2) + l2 + l3 + (qb - w3);
    int c4 = w2 + l2 + l3 + w3, c5 = (qa - w1) + l1 + l3 + (qb - w3), p3 = qa - dw + l1 + l2, c6 = p3 + qb;
    if (is_forb(c1, fm) || is_forb(c2, fm) || is_forb(c3, fm) || is_forb(c4, fm) || is_forb(c5, fm) || is_forb(c6, fm)) return 0;
    int p4 = w1 + l1 + l3 + (qb - w3), p5 = w2 + l2 + l3 + (qb - w3), p6 = w3 + l3 + l1 + (qa - w1), p7 = w3 + l3 + l2 + (qa - w2);
    if (p3 < min_s || p3 > M_lim || p4 < min_s || p4 > M_lim || p5 < min_s || p5 > M_lim || p6 < min_s || p6 > M_lim || p7 < min_s || p7 > M_lim) return 0;
    return (c6 <= qa + qb);
}

static int same_spider_fast_ok(int qa, int qb, int b1, int b2, int b3, int l1, int l2, int l3, int min_s, int M_lim, uint64_t fm) {
    if (qa < min_s || qa > M_lim || qb < min_s || qb > M_lim || is_forb(qa + qb, fm)) return 0;
    int c1 = (b2 - b1) + l1 + l2, c2 = (b3 - b2) + l2 + l3, c3 = (b3 - b1) + l1 + l3;
    if (is_forb(c1, fm) || is_forb(c2, fm) || is_forb(c3, fm)) return 0;
    int p1 = qa - (b2 - b1) + l1 + l2, p2 = qa - (b3 - b2) + l2 + l3, p3 = qa - (b3 - b1) + l1 + l3;
    if (p1 < min_s || p1 > M_lim || p2 < min_s || p2 > M_lim || p3 < min_s || p3 > M_lim) return 0;
    if (is_forb(p1 + qb, fm) || is_forb(p2 + qb, fm) || is_forb(p3 + qb, fm)) return 0;
    return (p1 <= qa && p2 <= qa && p3 <= qa);
}

static void build_base_cycle(Graph *g, int qa, int qb, int *qav, int *qbv) {
    g_init(g, qa + qb);
    qav[0] = 0;
    qav[qa] = 1;
    int idx = 2;
    for (int i = 1; i < qa; ++i) qav[i] = idx++;
    qbv[0] = 0;
    qbv[qb] = 1;
    for (int i = 1; i < qb; ++i) qbv[i] = idx++;
    for (int i = 0; i < qa; ++i) g_add_edge(g, qav[i], qav[i + 1]);
    for (int i = 0; i < qb; ++i) g_add_edge(g, qbv[i], qbv[i + 1]);
}

static int add_spider(Graph *g, int t1, int t2, int t3, int l1, int l2, int l3, int *lints, int *n_lints) {
    if (g->n + l1 + l2 + l3 - 2 >= MAXN) {
        *n_lints = 0;
        return 0;
    }
    int z = g->n++;
    g->deg[z] = 0;
    int ts[3] = {t1, t2, t3}, ls[3] = {l1, l2, l3};
    *n_lints = 0;
    for (int k = 0; k < 3; ++k) {
        int prev = z;
        for (int j = 0; j < ls[k] - 1; ++j) {
            int cur = g->n++;
            g->deg[cur] = 0;
            g_add_edge(g, prev, cur);
            lints[(*n_lints)++] = cur;
            prev = cur;
        }
        g_add_edge(g, prev, ts[k]);
    }
    return 1;
}

static int has_forb_cycle_graph(const Graph *g, uint64_t fm, int max_forb) {
    uint64_t plens[MAXN];
    for (int u = 0; u < g->n; ++u) {
        for (int i = 0; i < g->deg[u]; ++i) {
            int v = g->adj[u][i];
            if (v <= u) continue;
            memset(plens, 0, sizeof(uint64_t) * (size_t)g->n);
            Mask vis = m_bit(u);
            for (int j = 0; j < g->deg[u]; ++j) {
                int nb = g->adj[u][j];
                if (nb == v) continue;
                dfs_plens(g, nb, 1, max_forb - 1, m_set(vis, nb), plens);
            }
            uint64_t pm = plens[v], t = fm;
            while (t) {
                unsigned long f;
                eg_bsf64(&f, t);
                t &= t - 1;
                if (f >= 1 && ((pm >> ((int)f - 1)) & 1ULL)) return 1;
            }
        }
    }
    return 0;
}

static int check_bounds_graph(const Graph *g, int min_s, int M_lim, int max_cyc, int *ovf, PathList *p) {
    if (!get_01_paths(g, p)) {
        *ovf = 1;
        return 0;
    }
    for (int i = 0; i < p->cnt; ++i) {
        if (p->p[i].d < min_s || p->p[i].d > M_lim) return 0;
    }
    for (int i = 0; i < p->cnt; ++i) {
        for (int j = i + 1; j < p->cnt; ++j) {
            if (m_disj(p->p[i].m, p->p[j].m) && p->p[i].d + p->p[j].d > max_cyc) return 0;
        }
    }
    return 1;
}

typedef struct {
    int64_t failed, overflows;
    int64_t cross_raw, cross_leg1, cross_leg1_chk, cross_leg1_d1, cross_leg1_d2, cross_leg1_d3, cross_leg1_d4;
    int64_t cross_pm_surv, cross_d1, cross_d2, cross_d3, cross_d4;
    int64_t same_pm_surv, same_d1, same_d2, same_d3, same_d4;
    int64_t c1c1_tot, c1c1_d1, c1c1_d2, c1c1_d3;
    int64_t c1s_tot, c1s_d1, c1s_d2, c1s_d3;
} Stats;

EG_EXPORT void run_regime(
    int min_s, int M_lim, int bip_only, uint64_t forb_mask, int max_forb, int max_depth, Stats *out_s
) {
    memset(out_s, 0, sizeof(Stats));
    if (max_forb < 1 || max_forb >= 64 || max_depth < 1 || max_depth > 4) {
        out_s->overflows++;
        return;
    }
    int step = bip_only ? 2 : 1;
    int pairs_qa[1024], pairs_qb[1024], np = 0;
    for (int qa = min_s; qa <= M_lim; qa += step) {
        for (int qb = min_s; qb <= M_lim; qb += step) {
            if (np >= 1024) {
                out_s->overflows++;
                return;
            }
            pairs_qa[np] = qa;
            pairs_qb[np] = qb;
            np++;
        }
    }
    int qa_start = bip_only ? (min_s > 9 ? min_s : 9) : (min_s > 8 ? min_s : 8);
    if (bip_only && (qa_start & 1) == 0) qa_start++;

    int64_t failed = 0, overflows = 0;
    int64_t cross_raw = 0, cross_leg1 = 0, cross_leg1_chk = 0, l1_d1 = 0, l1_d2 = 0, l1_d3 = 0, l1_d4 = 0;
    int64_t cross_pm = 0, c_d1 = 0, c_d2 = 0, c_d3 = 0, c_d4 = 0;
    int64_t same_pm = 0, s_d1 = 0, s_d2 = 0, s_d3 = 0, s_d4 = 0;

    #pragma omp parallel reduction(+:failed,overflows,cross_raw,cross_leg1,cross_leg1_chk,l1_d1,l1_d2,l1_d3,l1_d4,cross_pm,c_d1,c_d2,c_d3,c_d4,same_pm,s_d1,s_d2,s_d3,s_d4)
    {
        ThreadWS *ws = (ThreadWS *)malloc(sizeof(ThreadWS));
        PathList *pl_tmp = (PathList *)malloc(sizeof(PathList));
        int pi;
        if (!ws || !pl_tmp) { overflows++; } else
        #pragma omp for schedule(dynamic, 1)
        for (pi = 0; pi < np; ++pi) {
            int qa = pairs_qa[pi], qb = pairs_qb[pi];
            int qav[MAXN], qbv[MAXN], lints[MAXN], n_lints, ovf = 0;

            if (qa + qb <= 2 * M_lim - 7 && !is_forb(qa + qb, forb_mask)) {
                for (int w1 = 1; w1 < qa; ++w1)
                for (int w2 = w1 + 3; w2 < qa; ++w2)
                for (int w3 = 1; w3 < qb; ++w3)
                for (int l1 = 1; l1 < w2 - w1; ++l1)
                for (int l2 = 1; l2 <= w2 - w1 - l1; ++l2) {
                    if (qa - (w2 - w1) + l1 + l2 < min_s) continue;
                    for (int l3 = 1; l3 < M_lim; ++l3) {
                        if (bip_only) {
                            int p1 = (w1 + l1) & 1, p2 = (w2 + l2) & 1, p3 = (w3 + l3) & 1;
                            if (p1 != p2 || p1 != p3) continue;
                        }
                        if (qa + qb + (w2 - w1) + l1 + l2 + 2 * l3 > 2 * M_lim) continue;
                        if (w1 > qa - w2 || (w1 == qa - w2 && (w3 > qb - w3 || (w3 == qb - w3 && l1 > l2)))) continue;
                        if (!cross_spider_fast_ok(qa, qb, w1, w2, w3, l1, l2, l3, min_s, M_lim, forb_mask)) continue;
                        Graph g;
                        build_base_cycle(&g, qa, qb, qav, qbv);
                        if (!add_spider(&g, qav[w1], qav[w2], qbv[w3], l1, l2, l3, lints, &n_lints)) {
                            ovf = 1;
                            continue;
                        }
                        cross_raw++;
                        if (n_lints == 0) {
                            cross_leg1++;
                            if (bip_only) {
                                if (((qa + qb + 1) & 1) == 0) failed++;
                            } else if ((min_s < 8) || (qa + qb + 1 >= 20)) {
                                cross_leg1_chk++;
                                int moh = 999;
                                int st = dead_v_kstep(&g, min_s, M_lim, qa + qb, bip_only, forb_mask, max_forb, max_depth, &moh, &ovf, ws);
                                if (st == 1) l1_d1++; else if (st == 2) l1_d2++; else if (st == 3) l1_d3++; else if (st == 4) l1_d4++; else failed++;
                            }
                        } else {
                            int col[MAXN];
                            if (bip_only) get_bip_colors(&g, col);
                            if (!get_01_paths(&g, pl_tmp)) {
                                ovf = 1;
                                continue;
                            }
                            int deg2[MAXN], nd2 = 0;
                            for (int u = 2; u < g.n; ++u) if (g.deg[u] == 2) deg2[nd2++] = u;
                            if (!precompute_01_side_paths(&g, deg2, nd2, &ws->pp[5])) {
                                ovf = 1;
                                continue;
                            }
                            int best_m = -1, best_nex = 999999;
                            Exit best_exs[MAX_EXITS];
                            int any_surv = 0;
                            for (int li = 0; li < n_lints; ++li) {
                                int m = lints[li], moh;
                                Exit exs[MAX_EXITS];
                                int nex = fast_exits_for_v(&g, pl_tmp, m, deg2, nd2, min_s, M_lim, qa + qb, bip_only, col, forb_mask, max_forb, 0, &moh, exs, MAX_EXITS, &ws->pp[5], &ws->esc);
                                if (nex == -2) {
                                    ovf = 1;
                                    any_surv = -1;
                                    break;
                                }
                                if (nex < 0) {
                                    failed++;
                                    any_surv = -1;
                                    break;
                                }
                                if (nex > 0) {
                                    any_surv = 1;
                                    if (nex < best_nex) {
                                        best_nex = nex;
                                        best_m = m;
                                        memcpy(best_exs, exs, sizeof(Exit) * (size_t)nex);
                                    }
                                }
                            }
                            if (any_surv == 1) {
                                cross_pm++;
                                int max_st = 1, ok = 1;
                                for (int e = 0; e < best_nex; ++e) {
                                    Graph g2;
                                    if (!g_add_path(&g, &g2, best_m, best_exs[e].w, best_exs[e].L)) {
                                        ovf = 1;
                                        ok = 0;
                                        break;
                                    }
                                    int moh = 999;
                                    int st = dead_v_kstep(&g2, min_s, M_lim, qa + qb, bip_only, forb_mask, max_forb, max_depth, &moh, &ovf, ws);
                                    if (st == 0) {
                                        ok = 0;
                                        failed++;
                                        break;
                                    }
                                    if (st > max_st) max_st = st;
                                }
                                if (ok) {
                                    if (max_st == 1) c_d1++; else if (max_st == 2) c_d2++; else if (max_st == 3) c_d3++; else c_d4++;
                                }
                            }
                        }
                    }
                }
            }

            if (qa >= qa_start && qa + qb <= 2 * M_lim - 2 && !is_forb(qa + qb, forb_mask)) {
                int ch_k[MAXN][MAXN], ch_nk[MAXN], any_ch = 0;
                for (int i = 1; i < qa; ++i) {
                    ch_nk[i] = 0;
                    for (int k = 1; k < qb; ++k) {
                        if (bip_only && ((i & 1) == (k & 1))) continue;
                        int A = i + 1 + (qb - k), B = k + 1 + (qa - i);
                        if (A >= min_s && A <= M_lim && B >= min_s && B <= M_lim) {
                            if (!is_forb(i + 1 + k, forb_mask) && !is_forb((qa - i) + 1 + (qb - k), forb_mask)) {
                                ch_k[i][ch_nk[i]++] = k;
                                any_ch = 1;
                            }
                        }
                    }
                }
                if (any_ch) {
                    for (int b1 = 1; b1 < qa; ++b1)
                    for (int b2 = b1 + 3; b2 < qa; ++b2)
                    for (int b3 = b2 + 3; b3 < qa; ++b3)
                    for (int l1 = 1; l1 < b2 - b1; ++l1) {
                        int l2max = b2 - b1 - l1;
                        if (b3 - b2 < l2max) l2max = b3 - b2;
                        for (int l2 = 1; l2 <= l2max; ++l2) {
                            int l3max = b3 - b2 - l2;
                            if (b3 - b1 - l1 < l3max) l3max = b3 - b1 - l1;
                            for (int l3 = 1; l3 <= l3max; ++l3) {
                                if (bip_only) {
                                    int p1 = (b1 + l1) & 1, p2 = (b2 + l2) & 1, p3 = (b3 + l3) & 1;
                                    if (p1 != p2 || p1 != p3) continue;
                                }
                                if (b1 > qa - b3 || (b1 == qa - b3 && (b2 > qa - b2 || (b2 == qa - b2 && l1 > l3)))) continue;
                                if (!same_spider_fast_ok(qa, qb, b1, b2, b3, l1, l2, l3, min_s, M_lim, forb_mask)) continue;
                                Graph g0;
                                build_base_cycle(&g0, qa, qb, qav, qbv);
                                if (!add_spider(&g0, qav[b1], qav[b2], qav[b3], l1, l2, l3, lints, &n_lints)) {
                                    ovf = 1;
                                    continue;
                                }
                                if (!get_01_paths(&g0, pl_tmp)) {
                                    ovf = 1;
                                    continue;
                                }
                                int deg2_0[MAXN], nd2_0 = 0;
                                for (int u = 2; u < g0.n; ++u) if (g0.deg[u] == 2) deg2_0[nd2_0++] = u;
                                if (!precompute_01_side_paths(&g0, deg2_0, nd2_0, &ws->pp[6])) {
                                    ovf = 1;
                                    continue;
                                }
                                int n_ch_ok = 0, max_st = 1, ok = 1;
                                for (int i = 1; i < qa; ++i) {
                                    if (ch_nk[i] == 0 || i == b1 || i == b2 || i == b3) continue;
                                    int vi = qav[i];
                                    uint64_t plens[MAXN];
                                    memset(plens, 0, sizeof(uint64_t) * (size_t)g0.n);
                                    dfs_plens(&g0, vi, 0, max_forb - 1, m_bit(vi), plens);
                                    for (int ki = 0; ki < ch_nk[i]; ++ki) {
                                        int k = ch_k[i][ki], vk = qbv[k];
                                        uint64_t pm = plens[vk], fm = forb_mask;
                                        int bad = 0;
                                        while (fm) {
                                            unsigned long f;
                                            eg_bsf64(&f, fm);
                                            fm &= fm - 1;
                                            if (f >= 1 && ((pm >> ((int)f - 1)) & 1ULL)) {
                                                bad = 1;
                                                break;
                                            }
                                        }
                                        if (bad) continue;
                                        int min_oh, max_oh, max_cyc_oh;
                                        if (!edge_01_stats_cached(pl_tmp, vi, vk, &min_oh, &max_oh, &max_cyc_oh, &ws->pp[6], &ws->esc)) {
                                            ovf = 1;
                                            ok = 0;
                                            break;
                                        }
                                        if (min_oh + 1 < min_s || max_oh + 1 > M_lim) continue;
                                        if (max_cyc_oh >= 0 && max_cyc_oh + 1 > qa + qb) continue;
                                        Graph g2;
                                        if (!g_add_path(&g0, &g2, vi, vk, 1)) {
                                            ovf = 1;
                                            ok = 0;
                                            break;
                                        }
                                        int pm_surv = 0;
                                        if (n_lints == 0) pm_surv = 1;
                                        else {
                                            int col2[MAXN];
                                            if (bip_only) get_bip_colors(&g2, col2);
                                            if (!get_01_paths(&g2, &ws->old_p[5])) {
                                                ovf = 1;
                                                ok = 0;
                                                break;
                                            }
                                            int deg2[MAXN], nd2 = 0;
                                            for (int u = 2; u < g2.n; ++u) if (g2.deg[u] == 2) deg2[nd2++] = u;
                                            if (!precompute_01_side_paths(&g2, deg2, nd2, &ws->pp[5])) {
                                                ovf = 1;
                                                ok = 0;
                                                break;
                                            }
                                            Exit tmp[2];
                                            for (int li = 0; li < n_lints; ++li) {
                                                int moh;
                                                int nex = fast_exits_for_v(&g2, &ws->old_p[5], lints[li], deg2, nd2, min_s, M_lim, qa + qb, bip_only, col2, forb_mask, max_forb, 1, &moh, tmp, 2, &ws->pp[5], &ws->esc);
                                                if (nex == -2) {
                                                    ovf = 1;
                                                    ok = 0;
                                                    break;
                                                }
                                                if (nex < 0) {
                                                    failed++;
                                                    ok = 0;
                                                    break;
                                                }
                                                if (nex > 0) {
                                                    pm_surv = 1;
                                                    break;
                                                }
                                            }
                                            if (!ok) break;
                                        }
                                        if (pm_surv) {
                                            n_ch_ok++;
                                            int moh = 999;
                                            int st = dead_v_kstep(&g2, min_s, M_lim, qa + qb, bip_only, forb_mask, max_forb, max_depth, &moh, &ovf, ws);
                                            if (st == 0) {
                                                ok = 0;
                                                failed++;
                                                break;
                                            }
                                            if (st > max_st) max_st = st;
                                        }
                                    }
                                    if (!ok) break;
                                }
                                if (n_ch_ok > 0 && ok) {
                                    same_pm++;
                                    if (max_st == 1) s_d1++; else if (max_st == 2) s_d2++; else if (max_st == 3) s_d3++; else s_d4++;
                                }
                            }
                        }
                    }
                }
            }
            overflows += ovf;
        }
        free(pl_tmp);
        free(ws);
    }

    int64_t c1c1_tot = 0, c1c1_d1 = 0, c1c1_d2 = 0, c1c1_d3 = 0;
    int64_t c1s_tot = 0, c1s_d1 = 0, c1s_d2 = 0, c1s_d3 = 0;
    int mc_pairs_q1[512], mc_pairs_q2[512], nmc = 0;
    for (int q1 = min_s; q1 <= M_lim; q1 += step) {
        for (int q2 = q1; q2 <= M_lim; q2 += step) {
            if (q1 + q2 <= 2 * M_lim - 7 && !is_forb(q1 + q2, forb_mask)) {
                if (nmc >= 512) {
                    out_s->overflows++;
                    return;
                }
                mc_pairs_q1[nmc] = q1;
                mc_pairs_q2[nmc] = q2;
                nmc++;
            }
        }
    }

    #pragma omp parallel reduction(+:failed,overflows,c1c1_tot,c1c1_d1,c1c1_d2,c1c1_d3,c1s_tot,c1s_d1,c1s_d2,c1s_d3)
    {
        ThreadWS *ws = (ThreadWS *)malloc(sizeof(ThreadWS));
        PathList *pl_tmp = (PathList *)malloc(sizeof(PathList));
        int mi;
        if (!ws || !pl_tmp) { overflows++; } else
        #pragma omp for schedule(dynamic, 1)
        for (mi = 0; mi < nmc; ++mi) {
            int q1 = mc_pairs_q1[mi], q2 = mc_pairs_q2[mi], ovf = 0;
            Graph g0;
            int qav[MAXN], qbv[MAXN], lints[MAXN], nl;
            build_base_cycle(&g0, q1, q2, qav, qbv);
            typedef struct { int a, b, c; } Tri;
            Tri *c1s = (Tri *)malloc(sizeof(Tri) * 8192);
            if (!c1s) { overflows++; continue; }
            int nc1 = 0;
            for (int w1 = 1; w1 < q1; ++w1)
            for (int w2 = w1 + 3; w2 < q1; ++w2)
            for (int w3 = 1; w3 < q2; ++w3) {
                if (bip_only && (((w1 & 1) != (w2 & 1)) || ((w1 & 1) != (w3 & 1)))) continue;
                if (!cross_spider_fast_ok(q1, q2, w1, w2, w3, 1, 1, 1, min_s, M_lim, forb_mask)) continue;
                if (nc1 >= 8192) { ovf = 1; continue; }
                c1s[nc1].a = qav[w1]; c1s[nc1].b = qav[w2]; c1s[nc1].c = qbv[w3]; nc1++;
            }
            for (int w1 = 1; w1 < q2; ++w1)
            for (int w2 = w1 + 3; w2 < q2; ++w2)
            for (int w3 = 1; w3 < q1; ++w3) {
                if (bip_only && (((w1 & 1) != (w2 & 1)) || ((w1 & 1) != (w3 & 1)))) continue;
                if (!cross_spider_fast_ok(q2, q1, w1, w2, w3, 1, 1, 1, min_s, M_lim, forb_mask)) continue;
                if (nc1 >= 8192) { ovf = 1; continue; }
                c1s[nc1].a = qbv[w1]; c1s[nc1].b = qbv[w2]; c1s[nc1].c = qav[w3]; nc1++;
            }
            for (int i = 0; i < nc1; ++i) {
                for (int j = i + 1; j < nc1; ++j) {
                    if (c1s[i].a == c1s[j].a || c1s[i].a == c1s[j].b || c1s[i].a == c1s[j].c ||
                        c1s[i].b == c1s[j].a || c1s[i].b == c1s[j].b || c1s[i].b == c1s[j].c ||
                        c1s[i].c == c1s[j].a || c1s[i].c == c1s[j].b || c1s[i].c == c1s[j].c) continue;
                    Graph g2 = g0;
                    if (!add_spider(&g2, c1s[i].a, c1s[i].b, c1s[i].c, 1, 1, 1, lints, &nl) ||
                        !add_spider(&g2, c1s[j].a, c1s[j].b, c1s[j].c, 1, 1, 1, lints, &nl)) {
                        ovf = 1;
                        continue;
                    }
                    if (!has_forb_cycle_graph(&g2, forb_mask, max_forb) && check_bounds_graph(&g2, min_s, M_lim, q1 + q2, &ovf, pl_tmp)) {
                        c1c1_tot++;
                        int moh = 999;
                        int st = dead_v_kstep(&g2, min_s, M_lim, q1 + q2, bip_only, forb_mask, max_forb, 3, &moh, &ovf, ws);
                        if (st == 1) c1c1_d1++; else if (st == 2) c1c1_d2++; else if (st == 3) c1c1_d3++; else failed++;
                    }
                }
            }
            for (int side = 0; side < (q1 == q2 ? 1 : 2); ++side) {
                int *sv = side == 0 ? qav : qbv;
                int ql = side == 0 ? q1 : q2, qo = side == 0 ? q2 : q1;
                for (int b1 = 1; b1 < ql; ++b1)
                for (int b2 = b1 + 3; b2 < ql; ++b2)
                for (int b3 = b2 + 3; b3 < ql; ++b3)
                for (int l1 = 1; l1 < b2 - b1; ++l1) {
                    int l2max = b2 - b1 - l1;
                    if (b3 - b2 < l2max) l2max = b3 - b2;
                    for (int l2 = 1; l2 <= l2max; ++l2) {
                        int l3max = b3 - b2 - l2;
                        if (b3 - b1 - l1 < l3max) l3max = b3 - b1 - l1;
                        for (int l3 = 1; l3 <= l3max; ++l3) {
                            if (bip_only) {
                                int p1 = (b1 + l1) & 1, p2 = (b2 + l2) & 1, p3 = (b3 + l3) & 1;
                                if (p1 != p2 || p1 != p3) continue;
                            }
                            if (b1 > ql - b3 || (b1 == ql - b3 && (b2 > ql - b2 || (b2 == ql - b2 && l1 > l3)))) continue;
                            if (!same_spider_fast_ok(ql, qo, b1, b2, b3, l1, l2, l3, min_s, M_lim, forb_mask)) continue;
                            int ta = sv[b1], tb = sv[b2], tc = sv[b3];
                            Graph gs = g0;
                            if (!add_spider(&gs, ta, tb, tc, l1, l2, l3, lints, &nl)) {
                                ovf = 1;
                                continue;
                            }
                            for (int i = 0; i < nc1; ++i) {
                                if (c1s[i].a == ta || c1s[i].a == tb || c1s[i].a == tc ||
                                    c1s[i].b == ta || c1s[i].b == tb || c1s[i].b == tc ||
                                    c1s[i].c == ta || c1s[i].c == tb || c1s[i].c == tc) continue;
                                Graph g2 = gs;
                                if (!add_spider(&g2, c1s[i].a, c1s[i].b, c1s[i].c, 1, 1, 1, lints, &nl)) {
                                    ovf = 1;
                                    continue;
                                }
                                if (!has_forb_cycle_graph(&g2, forb_mask, max_forb) && check_bounds_graph(&g2, min_s, M_lim, q1 + q2, &ovf, pl_tmp)) {
                                    c1s_tot++;
                                    int moh = 999;
                                    int st = dead_v_kstep(&g2, min_s, M_lim, q1 + q2, bip_only, forb_mask, max_forb, 3, &moh, &ovf, ws);
                                    if (st == 1) c1s_d1++; else if (st == 2) c1s_d2++; else if (st == 3) c1s_d3++; else failed++;
                                }
                            }
                        }
                    }
                }
            }
            free(c1s);
            overflows += ovf;
        }
        free(pl_tmp);
        free(ws);
    }

    out_s->failed = failed;
    out_s->overflows = overflows;
    out_s->cross_raw = cross_raw;
    out_s->cross_leg1 = cross_leg1;
    out_s->cross_leg1_chk = cross_leg1_chk;
    out_s->cross_leg1_d1 = l1_d1;
    out_s->cross_leg1_d2 = l1_d2;
    out_s->cross_leg1_d3 = l1_d3;
    out_s->cross_leg1_d4 = l1_d4;
    out_s->cross_pm_surv = cross_pm;
    out_s->cross_d1 = c_d1;
    out_s->cross_d2 = c_d2;
    out_s->cross_d3 = c_d3;
    out_s->cross_d4 = c_d4;
    out_s->same_pm_surv = same_pm;
    out_s->same_d1 = s_d1;
    out_s->same_d2 = s_d2;
    out_s->same_d3 = s_d3;
    out_s->same_d4 = s_d4;
    out_s->c1c1_tot = c1c1_tot;
    out_s->c1c1_d1 = c1c1_d1;
    out_s->c1c1_d2 = c1c1_d2;
    out_s->c1c1_d3 = c1c1_d3;
    out_s->c1s_tot = c1s_tot;
    out_s->c1s_d1 = c1s_d1;
    out_s->c1s_d2 = c1s_d2;
    out_s->c1s_d3 = c1s_d3;
}

typedef struct {
    int n;
    int nc[MAXN];
    int cands[MAXN][MAXN];
    uint8_t deg[MAXN];
    uint8_t adj[MAXN][4];
    int used[MAXN];
    int min_s, M_lim, max_cyc, max_forb;
    uint64_t forb_mask;
} VCState;

static int vc_creates_forb_dfs(const VCState *st, int u, int target, int d, Mask vis) {
    if (u == target && is_forb(d + 1, st->forb_mask)) return 1;
    if (d >= st->max_forb - 1) return 0;
    for (int i = 0; i < st->deg[u]; ++i) {
        int nb = st->adj[u][i];
        if (!m_test(vis, nb)) {
            if (vc_creates_forb_dfs(st, nb, target, d + 1, m_set(vis, nb))) return 1;
        }
    }
    return 0;
}

static int vc_can_reach1(const VCState *st, int start, Mask blocked) {
    Mask seen = blocked;
    int q[MAXN], head = 0, tail = 0;
    q[tail++] = start;
    while (head < tail) {
        int cur = q[head++];
        for (int i = 0; i < st->deg[cur]; ++i) {
            int nb = st->adj[cur][i];
            if (nb == 1) return 1;
            if (!m_test(seen, nb)) {
                seen = m_set(seen, nb);
                q[tail++] = nb;
            }
        }
    }
    return 0;
}

static int vc_chk01(const VCState *st, int u, int d, Mask vis) {
    if (u == 1) return (d >= st->min_s && d <= st->M_lim);
    if (d >= st->M_lim) return !vc_can_reach1(st, u, vis);
    for (int i = 0; i < st->deg[u]; ++i) {
        int nb = st->adj[u][i];
        if (!m_test(vis, nb)) {
            if (!vc_chk01(st, nb, d + 1, m_set(vis, nb))) return 0;
        }
    }
    return 1;
}

static int vc_bt(VCState *st) {
    int best_u = -1, best_cnt = 999999;
    int best_ps[MAXN];
    for (int u = 2; u < st->n; ++u) {
        if (!st->used[u]) {
            int cnt = 0;
            for (int k = 0; k < st->nc[u]; ++k) {
                int v = st->cands[u][k];
                if (!st->used[v]) best_ps[cnt++] = v;
            }
            if (cnt == 0) return 0;
            if (cnt < best_cnt) {
                best_cnt = cnt;
                best_u = u;
                if (cnt == 1) break;
            }
        }
    }
    if (best_u == -1) {
        return vc_chk01(st, 0, 0, m_bit(0));
    }
    int ps[MAXN], np = 0;
    for (int k = 0; k < st->nc[best_u]; ++k) {
        int v = st->cands[best_u][k];
        if (!st->used[v]) ps[np++] = v;
    }
    st->used[best_u] = 1;
    for (int i = 0; i < np; ++i) {
        int v = ps[i];
        if (!vc_creates_forb_dfs(st, best_u, v, 0, m_bit(best_u))) {
            st->used[v] = 1;
            st->adj[best_u][st->deg[best_u]++] = (uint8_t)v;
            st->adj[v][st->deg[v]++] = (uint8_t)best_u;
            if (vc_bt(st)) return 1;
            st->deg[best_u]--;
            st->deg[v]--;
            st->used[v] = 0;
        }
    }
    st->used[best_u] = 0;
    return 0;
}

EG_EXPORT void run_vc_exact(
    int min_s, int M_lim, int bip_only, uint64_t forb_mask, int max_forb, int64_t *pairs_checked, int64_t *sols_found
) {
    if (max_forb < 1 || max_forb >= 64) {
        *pairs_checked = 0;
        *sols_found = -1;
        return;
    }
    int step = bip_only ? 2 : 1;
    int64_t checked = 0, sols = 0;
    VCState *st = (VCState *)malloc(sizeof(VCState));
    if (!st) {
        *pairs_checked = 0;
        *sols_found = -1;
        return;
    }
    for (int q1 = min_s; q1 <= M_lim; q1 += step) {
        for (int q2 = q1; q2 <= M_lim; q2 += step) {
            if (is_forb(q1 + q2, forb_mask)) continue;
            if (((q1 + q2) & 1) != 0) continue;
            checked++;
            int n = q1 + q2;
            if (n >= MAXN) {
                sols = -1;
                free(st);
                *pairs_checked = checked;
                *sols_found = sols;
                return;
            }
            memset(st, 0, sizeof(VCState));
            st->n = n;
            st->min_s = min_s;
            st->M_lim = M_lim;
            st->max_cyc = n;
            st->max_forb = max_forb;
            st->forb_mask = forb_mask;
            int qav[MAXN], qbv[MAXN];
            qav[0] = 0;
            for (int i = 1; i < q1; ++i) qav[i] = i + 1;
            qav[q1] = 1;
            qbv[0] = 0;
            for (int i = 1; i < q2; ++i) qbv[i] = q1 + i;
            qbv[q2] = 1;
            for (int i = 0; i < q1; ++i) {
                int u = qav[i], v = qav[i + 1];
                st->adj[u][st->deg[u]++] = (uint8_t)v;
                st->adj[v][st->deg[v]++] = (uint8_t)u;
            }
            for (int i = 0; i < q2; ++i) {
                int u = qbv[i], v = qbv[i + 1];
                st->adj[u][st->deg[u]++] = (uint8_t)v;
                st->adj[v][st->deg[v]++] = (uint8_t)u;
            }
            for (int i = 1; i < q1; ++i) {
                int u = qav[i];
                for (int k = 1; k < q2; ++k) {
                    if (bip_only && ((i & 1) == (k & 1))) continue;
                    int p1 = i + 1 + (q2 - k), p2 = k + 1 + (q1 - i);
                    int c1 = i + 1 + k, c2 = (q1 - i) + 1 + (q2 - k);
                    if (p1 >= min_s && p1 <= M_lim && p2 >= min_s && p2 <= M_lim && !is_forb(c1, forb_mask) && !is_forb(c2, forb_mask)) {
                        st->cands[u][st->nc[u]++] = qbv[k];
                    }
                }
                for (int j = 1; j < q1; ++j) {
                    int d = i > j ? (i - j) : (j - i);
                    if (d < 2) continue;
                    if (bip_only && ((d & 1) == 0)) continue;
                    int p1 = q1 - d + 1, c1 = d + 1, c2 = p1 + q2;
                    if (p1 >= min_s && p1 <= M_lim && !is_forb(c1, forb_mask) && !is_forb(c2, forb_mask)) {
                        st->cands[u][st->nc[u]++] = qav[j];
                    }
                }
            }
            for (int k = 1; k < q2; ++k) {
                int u = qbv[k];
                for (int i = 1; i < q1; ++i) {
                    if (bip_only && ((i & 1) == (k & 1))) continue;
                    int p1 = i + 1 + (q2 - k), p2 = k + 1 + (q1 - i);
                    int c1 = i + 1 + k, c2 = (q1 - i) + 1 + (q2 - k);
                    if (p1 >= min_s && p1 <= M_lim && p2 >= min_s && p2 <= M_lim && !is_forb(c1, forb_mask) && !is_forb(c2, forb_mask)) {
                        st->cands[u][st->nc[u]++] = qav[i];
                    }
                }
                for (int j = 1; j < q2; ++j) {
                    int d = k > j ? (k - j) : (j - k);
                    if (d < 2) continue;
                    if (bip_only && ((d & 1) == 0)) continue;
                    int p1 = q2 - d + 1, c1 = d + 1, c2 = p1 + q1;
                    if (p1 >= min_s && p1 <= M_lim && !is_forb(c1, forb_mask) && !is_forb(c2, forb_mask)) {
                        st->cands[u][st->nc[u]++] = qbv[j];
                    }
                }
            }
            int empty = 0;
            for (int u = 2; u < n; ++u) {
                if (st->nc[u] == 0) {
                    empty = 1;
                    break;
                }
            }
            if (!empty && vc_bt(st)) sols++;
        }
    }
    free(st);
    *pairs_checked = checked;
    *sols_found = sols;
}
