/*
 * atom_s23_engine.c -- Exact C99/OpenMP solver for k-attachment (k in {2..8})
 * bipartite {C4, C8}-free and {C4, C8, C16}-free cubic atoms (|V_0| = n <= 26).
 *
 * Conventions (V_0 = {0..n-1}, V_1 has n_ports port 2-edges + n_tri triangles):
 * - k_att = 2 (2-attachment, {k_0, k_1} = {1, 1}):
 *   |V_0| = |V_1| = n; vertex {0} in V_0 has deg 2, {1..n-1} have deg 3;
 *   n_edges = 1 port 2-edge in V_1 plus (n - 1) triangles. |V(A)| = 2n.
 * - k_att = 3 (3-attachment, {0, 3}): |V_0| = n, |V_1| = n + 1, n_edges = 3, |V(A)| = 2n + 1.
 * - k_att = 4 (4-attachment, {2, 2}): |V_0| = |V_1| = n; {0,1} deg 2; n_edges = 2, |V(A)| = 2n.
 * - k_att = 5 (5-attachment, {1, 4}): |V_0| = n, |V_1| = n + 1; {0} deg 2; n_edges = 4, |V(A)| = 2n + 1.
 * - k_att = 60 (6-attachment, {0, 6}): |V_0| = n, |V_1| = n + 2, n_edges = 6, |V(A)| = 2n + 2.
 * - k_att = 63 (6-attachment, {3, 3}): |V_0| = |V_1| = n; {0,1,2} deg 2; n_edges = 3, |V(A)| = 2n.
 * - k_att = 7 (7-attachment, {2, 5}): |V_0| = n, |V_1| = n + 1; {0,1} deg 2; n_edges = 5, |V(A)| = 2n + 1.
 * - k_att = 81 (8-attachment, {1, 7}):
 *   |V_0| = n, |V_1| = n + 2; vertex {0} in V_0 has deg 2, {1..n-1} have deg 3;
 *   n_edges = 7 port 2-edges in V_1 plus (n - 5) triangles. |V(A)| = 2n + 2.
 * - k_att = 84 (8-attachment, {4, 4}):
 *   |V_0| = |V_1| = n; vertices {0,1,2,3} in V_0 have deg 2, {4..n-1} have deg 3;
 *   n_edges = 4 port 2-edges in V_1 plus (n - 4) triangles. |V(A)| = 2n.
 *
 * Cycle characterization in bipartite atom A:
 * - C_4-free iff no two vertices of V_1 share >= 2 neighbors in V_0.
 * - C_8-free iff no pair {x, y} inside a new triangle {a, b, c} has a 6-edge
 *   simple path x - w1 - u1 - w2 - u2 - w3 - y using existing V_1-vertices
 *   w1 != w2 != w3 and distinct V_0-vertices u1 != u2 outside {x, y}.
 * - C_16-free checked on completed bipartite graphs (rem_t == 0 everywhere)
 *   via exact simple-path DFS over all canonical starting vertices s in V_0.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _MSC_VER
#include <intrin.h>
#endif
#ifdef _OPENMP
#include <omp.h>
#endif

#ifdef _WIN32
#define EG_EXP __declspec(dllexport)
#else
#define EG_EXP __attribute__((visibility("default")))
#endif

#define MAXN 26

static inline int ctz32(uint32_t x) {
#ifdef _MSC_VER
    unsigned long idx;
    _BitScanForward(&idx, x);
    return (int)idx;
#else
    return __builtin_ctz(x);
#endif
}

static inline int popc32(uint32_t x) {
#ifdef _MSC_VER
    return (int)__popcnt(x);
#else
    return __builtin_popcount(x);
#endif
}

typedef struct {
    int n;
    int port_n;
    int n_ports;
    int forbid_c8;
    int forbid_c16;
    int stop_at_first;
    int use_sym;
    uint32_t adj[MAXN];
    uint8_t rem_t[MAXN];
    int n_tri;
    uint32_t v0_to_v1[MAXN];
    uint32_t v1_to_v0[MAXN + 6];
    uint64_t nodes;
    uint64_t sols;
} State;

static inline void build_pair_bad(const State *st, uint32_t active_mask, uint32_t *pair_bad) {
    uint32_t m = active_mask;
    while (m) {
        int x = ctz32(m);
        m &= m - 1;
        pair_bad[x] = st->adj[x] | (1u << x);
    }
    if (!st->forbid_c8) return;
    m = active_mask;
    while (m) {
        int x = ctz32(m);
        m &= m - 1;
        uint32_t bad = pair_bad[x];
        uint32_t w1s = st->v0_to_v1[x];
        while (w1s) {
            int w1 = ctz32(w1s);
            w1s &= w1s - 1;
            uint32_t u1s = st->v1_to_v0[w1] & ~(1u << x);
            while (u1s) {
                int u1 = ctz32(u1s);
                u1s &= u1s - 1;
                uint32_t w2s = st->v0_to_v1[u1] & ~(1u << w1);
                while (w2s) {
                    int w2 = ctz32(w2s);
                    w2s &= w2s - 1;
                    uint32_t u2s = st->v1_to_v0[w2] & ~(1u << x) & ~(1u << u1);
                    while (u2s) {
                        int u2 = ctz32(u2s);
                        u2s &= u2s - 1;
                        uint32_t w3s = st->v0_to_v1[u2] & ~(1u << w1) & ~(1u << w2);
                        while (w3s) {
                            int w3 = ctz32(w3s);
                            w3s &= w3s - 1;
                            bad |= st->v1_to_v0[w3] & ~(1u << x) & ~(1u << u1) & ~(1u << u2);
                        }
                    }
                }
            }
        }
        pair_bad[x] = bad;
    }
}

static int dfs_c16(const uint32_t *v0v1, const uint32_t *v1v0, int start_v0, int cur_v0,
                   int step, uint32_t vis0, uint32_t vis1) {
    if (step == 7) {
        return (v0v1[cur_v0] & v0v1[start_v0] & ~vis1) != 0;
    }
    uint32_t ws = v0v1[cur_v0] & ~vis1;
    while (ws) {
        int w = ctz32(ws);
        ws &= ws - 1;
        uint32_t next0 = v1v0[w] & ~vis0;
        uint32_t nvis1 = vis1 | (1u << w);
        while (next0) {
            int u = ctz32(next0);
            next0 &= next0 - 1;
            if (dfs_c16(v0v1, v1v0, start_v0, u, step + 1, vis0 | (1u << u), nvis1)) return 1;
        }
    }
    return 0;
}

static int has_any_c16(const State *st) {
    int n = st->n;
    for (int s = 0; s < n; s++) {
        uint32_t forbid0 = (1u << (s + 1)) - 1u;
        uint32_t ws = st->v0_to_v1[s];
        while (ws) {
            int w = ctz32(ws);
            ws &= ws - 1;
            uint32_t next0 = st->v1_to_v0[w] & ~forbid0;
            uint32_t vis1 = (1u << w);
            while (next0) {
                int u = ctz32(next0);
                next0 &= next0 - 1;
                if (dfs_c16(st->v0_to_v1, st->v1_to_v0, s, u, 1, forbid0 | (1u << u), vis1)) return 1;
            }
        }
    }
    return 0;
}

static inline int gf_load(const volatile long *p) {
#ifdef _MSC_VER
    return (int)_InterlockedCompareExchange((volatile long *)p, 0, 0);
#else
    return (int)__atomic_load_n(p, __ATOMIC_RELAXED);
#endif
}

static inline void gf_set(volatile long *p) {
#ifdef _MSC_VER
    _InterlockedExchange((volatile long *)p, 1);
#else
    __atomic_store_n(p, 1, __ATOMIC_RELAXED);
#endif
}

static void record_witness(const State *st, uint32_t *out_witness_v1, volatile int *witness_locked) {
    if (!out_witness_v1) return;
    #pragma omp critical(witness_lock)
    {
        if (!*witness_locked) {
            int nv1 = st->n_ports + st->n_tri;
            for (int k = 0; k < nv1; k++) {
                out_witness_v1[k] = st->v1_to_v0[k];
            }
            *witness_locked = 1;
        }
    }
}

static void backtrack(State *st, volatile long *global_found, uint32_t *out_witness_v1,
                      volatile int *witness_locked) {
    if (st->stop_at_first && (st->nodes & 63u) == 0 && gf_load(global_found)) return;
    st->nodes++;
    int n = st->n;

    uint32_t active = 0;
    for (int i = 0; i < n; i++) {
        if (st->rem_t[i] > 0) active |= (1u << i);
    }
    if (active == 0) {
        if (st->forbid_c16 && has_any_c16(st)) return;
        st->sols++;
        record_witness(st, out_witness_v1, witness_locked);
        if (st->stop_at_first) gf_set(global_found);
        return;
    }

    uint32_t pair_bad[MAXN];
    build_pair_bad(st, active, pair_bad);

    uint32_t untouched = 0;
    int first_untouched = n;
    if (st->use_sym) {
        for (int i = st->port_n; i < n; i++) {
            if (st->adj[i] == 0) {
                untouched |= (1u << i);
                if (first_untouched == n) first_untouched = i;
            }
        }
    }

    int best_u = -1;
    int best_cnt = 1000000;
    uint32_t m = active;
    while (m) {
        int v = ctz32(m);
        m &= m - 1;
        uint32_t avail = active & ~pair_bad[v];
        int need = 2 * st->rem_t[v];
        if (popc32(avail) < need) return;

        int full_cnt = 0;
        uint32_t used_nbrs = 0;
        uint32_t bm = avail;
        while (bm) {
            int b = ctz32(bm);
            bm &= bm - 1;
            uint32_t cm = bm & ~pair_bad[b];
            if (cm) {
                full_cnt += popc32(cm);
                used_nbrs |= (1u << b) | cm;
            }
        }
        if (full_cnt < st->rem_t[v] || popc32(used_nbrs) < need) return;

        if (st->use_sym && (untouched & (1u << v)) && v != first_untouched) continue;

        int sym_cnt = 0;
        if (st->use_sym) {
            uint32_t rem_unt = untouched & ~(1u << v);
            int fu1 = rem_unt ? ctz32(rem_unt) : n;
            uint32_t bm2 = avail & (~rem_unt | (fu1 < n ? (1u << fu1) : 0u));
            while (bm2) {
                int b = ctz32(bm2);
                bm2 &= bm2 - 1;
                uint32_t rem_unt2 = rem_unt & ~(1u << b);
                int fu2 = rem_unt2 ? ctz32(rem_unt2) : n;
                uint32_t c_all = avail & ~pair_bad[b] & (~rem_unt2 | (fu2 < n ? (1u << fu2) : 0u));
                c_all &= ~((1u << (b + 1)) - 1u);
                sym_cnt += popc32(c_all);
            }
        } else {
            sym_cnt = full_cnt;
        }
        if (sym_cnt == 0) return;
        if (sym_cnt < best_cnt) {
            best_cnt = sym_cnt;
            best_u = v;
            if (best_cnt == 1) break;
        }
    }

    int u = best_u;
    int w_idx = st->n_ports + st->n_tri;
    uint32_t avail = active & ~pair_bad[u];
    uint32_t rem_unt = st->use_sym ? (untouched & ~(1u << u)) : 0u;
    int fu1 = rem_unt ? ctz32(rem_unt) : n;
    uint32_t bm = st->use_sym ? (avail & (~rem_unt | (fu1 < n ? (1u << fu1) : 0u))) : avail;

    while (bm) {
        int b = ctz32(bm);
        bm &= bm - 1;
        uint32_t cm;
        if (st->use_sym) {
            uint32_t rem_unt2 = rem_unt & ~(1u << b);
            int fu2 = rem_unt2 ? ctz32(rem_unt2) : n;
            cm = avail & ~pair_bad[b] & (~rem_unt2 | (fu2 < n ? (1u << fu2) : 0u));
        } else {
            cm = avail & ~pair_bad[b];
        }
        cm &= ~((1u << (b + 1)) - 1u);

        while (cm) {
            int c = ctz32(cm);
            cm &= cm - 1;

            st->adj[u] |= (1u << b) | (1u << c);
            st->adj[b] |= (1u << u) | (1u << c);
            st->adj[c] |= (1u << u) | (1u << b);
            st->rem_t[u]--; st->rem_t[b]--; st->rem_t[c]--;
            st->v0_to_v1[u] |= (1u << w_idx);
            st->v0_to_v1[b] |= (1u << w_idx);
            st->v0_to_v1[c] |= (1u << w_idx);
            st->v1_to_v0[w_idx] = (1u << u) | (1u << b) | (1u << c);
            st->n_tri++;

            backtrack(st, global_found, out_witness_v1, witness_locked);

            st->n_tri--;
            st->v1_to_v0[w_idx] = 0;
            st->v0_to_v1[u] &= ~(1u << w_idx);
            st->v0_to_v1[b] &= ~(1u << w_idx);
            st->v0_to_v1[c] &= ~(1u << w_idx);
            st->rem_t[u]++; st->rem_t[b]++; st->rem_t[c]++;
            st->adj[u] &= ~((1u << b) | (1u << c));
            st->adj[b] &= ~((1u << u) | (1u << c));
            st->adj[c] &= ~((1u << u) | (1u << b));

            if (st->stop_at_first && (st->nodes & 63u) == 0 && gf_load(global_found)) return;
        }
    }
}

static void collect_frontier(State *st, int depth, State **arr, int *cnt, int *cap) {
    if (*arr == NULL) return;
    if (depth == 0) {
        if (*cnt == *cap) {
            *cap *= 2;
            State *tmp = (State *)realloc(*arr, sizeof(State) * (*cap));
            if (!tmp) {
                free(*arr);
                *arr = NULL;
                *cnt = 0;
                return;
            }
            *arr = tmp;
        }
        (*arr)[(*cnt)++] = *st;
        return;
    }
    int n = st->n;
    uint32_t active = 0;
    for (int i = 0; i < n; i++) {
        if (st->rem_t[i] > 0) active |= (1u << i);
    }
    if (!active) {
        collect_frontier(st, 0, arr, cnt, cap);
        return;
    }

    uint32_t pair_bad[MAXN];
    build_pair_bad(st, active, pair_bad);

    uint32_t untouched = 0;
    int first_untouched = n;
    if (st->use_sym) {
        for (int i = st->port_n; i < n; i++) {
            if (st->adj[i] == 0) {
                untouched |= (1u << i);
                if (first_untouched == n) first_untouched = i;
            }
        }
    }

    int best_u = -1, best_cnt = 1000000;
    uint32_t m = active;
    while (m) {
        int v = ctz32(m);
        m &= m - 1;
        uint32_t avail = active & ~pair_bad[v];
        int need = 2 * st->rem_t[v];
        if (popc32(avail) < need) return;

        int full_cnt = 0;
        uint32_t used_nbrs = 0;
        uint32_t bm = avail;
        while (bm) {
            int b = ctz32(bm);
            bm &= bm - 1;
            uint32_t cm = bm & ~pair_bad[b];
            if (cm) {
                full_cnt += popc32(cm);
                used_nbrs |= (1u << b) | cm;
            }
        }
        if (full_cnt < st->rem_t[v] || popc32(used_nbrs) < need) return;
        if (st->use_sym && (untouched & (1u << v)) && v != first_untouched) continue;

        int sym_cnt = 0;
        if (st->use_sym) {
            uint32_t rem_unt = untouched & ~(1u << v);
            int fu1 = rem_unt ? ctz32(rem_unt) : n;
            uint32_t bm2 = avail & (~rem_unt | (fu1 < n ? (1u << fu1) : 0u));
            while (bm2) {
                int b = ctz32(bm2);
                bm2 &= bm2 - 1;
                uint32_t rem_unt2 = rem_unt & ~(1u << b);
                int fu2 = rem_unt2 ? ctz32(rem_unt2) : n;
                uint32_t c_all = avail & ~pair_bad[b] & (~rem_unt2 | (fu2 < n ? (1u << fu2) : 0u));
                c_all &= ~((1u << (b + 1)) - 1u);
                sym_cnt += popc32(c_all);
            }
        } else {
            sym_cnt = full_cnt;
        }
        if (sym_cnt == 0) return;
        if (sym_cnt < best_cnt) {
            best_cnt = sym_cnt;
            best_u = v;
            if (best_cnt == 1) break;
        }
    }

    int u = best_u;
    int w_idx = st->n_ports + st->n_tri;
    uint32_t avail = active & ~pair_bad[u];
    uint32_t rem_unt = st->use_sym ? (untouched & ~(1u << u)) : 0u;
    int fu1 = rem_unt ? ctz32(rem_unt) : n;
    uint32_t bm = st->use_sym ? (avail & (~rem_unt | (fu1 < n ? (1u << fu1) : 0u))) : avail;

    while (bm) {
        int b = ctz32(bm);
        bm &= bm - 1;
        uint32_t cm;
        if (st->use_sym) {
            uint32_t rem_unt2 = rem_unt & ~(1u << b);
            int fu2 = rem_unt2 ? ctz32(rem_unt2) : n;
            cm = avail & ~pair_bad[b] & (~rem_unt2 | (fu2 < n ? (1u << fu2) : 0u));
        } else {
            cm = avail & ~pair_bad[b];
        }
        cm &= ~((1u << (b + 1)) - 1u);
        while (cm) {
            int c = ctz32(cm);
            cm &= cm - 1;
            st->adj[u] |= (1u << b) | (1u << c);
            st->adj[b] |= (1u << u) | (1u << c);
            st->adj[c] |= (1u << u) | (1u << b);
            st->rem_t[u]--; st->rem_t[b]--; st->rem_t[c]--;
            st->v0_to_v1[u] |= (1u << w_idx);
            st->v0_to_v1[b] |= (1u << w_idx);
            st->v0_to_v1[c] |= (1u << w_idx);
            st->v1_to_v0[w_idx] = (1u << u) | (1u << b) | (1u << c);
            st->n_tri++;

            collect_frontier(st, depth - 1, arr, cnt, cap);

            st->n_tri--;
            st->v1_to_v0[w_idx] = 0;
            st->v0_to_v1[u] &= ~(1u << w_idx);
            st->v0_to_v1[b] &= ~(1u << w_idx);
            st->v0_to_v1[c] &= ~(1u << w_idx);
            st->rem_t[u]++; st->rem_t[b]++; st->rem_t[c]++;
            st->adj[u] &= ~((1u << b) | (1u << c));
            st->adj[b] &= ~((1u << u) | (1u << c));
            st->adj[c] &= ~((1u << u) | (1u << b));
        }
    }
}

EG_EXP int solve_atom(int k_att, int n, int port_n, const int *edges, int n_edges,
                      int forbid_c8, int forbid_c16, int stop_at_first, int f_depth,
                      int use_sym, uint64_t *out_sols, uint64_t *out_nodes,
                      uint32_t *out_witness_v1) {
    if (!out_sols || !out_nodes) return -1;
    if (k_att != 2 && k_att != 3 && k_att != 4 && k_att != 5 &&
        k_att != 60 && k_att != 63 && k_att != 7 && k_att != 81 && k_att != 84) return -1;
    int n_deg2_v0 = (k_att == 84) ? 4 :
                    ((k_att == 63) ? 3 :
                    ((k_att == 4 || k_att == 7) ? 2 :
                    ((k_att == 2 || k_att == 5 || k_att == 81) ? 1 : 0)));
    if (n < 1 || port_n < n_deg2_v0 || n > MAXN || port_n > n) return -1;
    if ((k_att == 2 && n_edges != 1) || (k_att == 3 && n_edges != 3) ||
        (k_att == 4 && n_edges != 2) || (k_att == 5 && n_edges != 4) ||
        (k_att == 60 && n_edges != 6) || (k_att == 63 && n_edges != 3) ||
        (k_att == 7 && n_edges != 5) || (k_att == 81 && n_edges != 7) ||
        (k_att == 84 && n_edges != 4)) return -2;
    if (n_edges > 0 && !edges) return -3;
    int nv1_max = n + ((k_att == 60 || k_att == 81) ? 2 : ((k_att == 3 || k_att == 5 || k_att == 7) ? 1 : 0));
    if (nv1_max > MAXN + 6 || nv1_max > 32) return -1;

    State root;
    memset(&root, 0, sizeof(root));
    root.n = n;
    root.port_n = port_n;
    root.n_ports = n_edges;
    root.forbid_c8 = forbid_c8;
    root.forbid_c16 = forbid_c16;
    root.stop_at_first = stop_at_first;
    root.use_sym = use_sym;

    for (int i = 0; i < n; i++) {
        root.rem_t[i] = (i < n_deg2_v0) ? 2 : 3;
    }

    for (int k = 0; k < n_edges; k++) {
        int u = edges[2 * k], v = edges[2 * k + 1];
        if (u < 0 || u >= port_n || v < 0 || v >= port_n || u == v) return -3;
        if (root.adj[u] & (1u << v)) return -4;
        if (root.rem_t[u] == 0 || root.rem_t[v] == 0) return -5;
        root.adj[u] |= (1u << v);
        root.adj[v] |= (1u << u);
        root.rem_t[u]--;
        root.rem_t[v]--;
        root.v0_to_v1[u] |= (1u << k);
        root.v0_to_v1[v] |= (1u << k);
        root.v1_to_v0[k] = (1u << u) | (1u << v);
    }
    if (forbid_c8) {
        for (int x = 0; x < port_n; x++) {
            for (int y = x + 1; y < port_n; y++) {
                if (popc32(root.adj[x] & root.adj[y]) >= 2) return -4;
            }
        }
    }

    int cap = 1024, n_front = 0;
    State *frontier = (State *)malloc(sizeof(State) * cap);
    if (!frontier) return -6;
    collect_frontier(&root, f_depth, &frontier, &n_front, &cap);
    if (!frontier) return -6;

    int64_t total_sols = 0, total_nodes = 0;
    volatile long global_found = 0;
    volatile int witness_locked = 0;
    int i;
    #pragma omp parallel for schedule(dynamic, 1) reduction(+:total_sols, total_nodes)
    for (i = 0; i < n_front; i++) {
        if (root.stop_at_first && gf_load(&global_found)) continue;
        State st = frontier[i];
        backtrack(&st, &global_found, out_witness_v1, &witness_locked);
        total_sols += (int64_t)st.sols;
        total_nodes += (int64_t)st.nodes;
    }
    free(frontier);
    *out_sols = (uint64_t)total_sols;
    *out_nodes = (uint64_t)total_nodes;
    return 0;
}
