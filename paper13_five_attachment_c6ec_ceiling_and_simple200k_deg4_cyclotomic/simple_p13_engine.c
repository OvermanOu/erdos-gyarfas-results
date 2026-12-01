/*
 * simple_s20_engine.c -- High-speed C99/OpenMP exact non-abelian finite simple group
 * Haar Theta(2^k) verifier supporting |Q| <= 200,000 and permutation degree d <= 272.
 *
 * Key algorithmic guarantees:
 * 1. Exact permutation group closure up to MAXN = 200,000, MAXD = 272.
 * 2. Verified collision-free small base (b_len <= 16) via greedy stabilizer reduction,
 *    checked across all |Q| group elements (fail-closed rc = -4 on any collision).
 * 3. First-principles non-abelian simplicity proof: Q is non-abelian and every
 *    non-identity conjugacy class C satisfies |<C>| > |Q|/2 (hence <C> = Q by Lagrange).
 * 4. Exact Haar swap symmetry (cls_rank[g2] >= cls_rank[g1], descending element order,
 *    exact weight mult = 2 for r_g2 > r_ci and mult = 1 for r_g2 == r_ci).
 * 5. <g1>-cycle-first BFS generation check using the exact Lagrange bound |<g1,g2>| > |Q|/5
 *    for non-abelian simple groups (|Q|/2 fallback otherwise), since no non-abelian simple
 *    group has a proper subgroup of index <= 4.
 * 6. C4-chord-avoiding biased random walks + L in {8, 16, 32, 64, 128} fallback on low-order
 *    Hurwitz/(2,3)/(2,5)/(2,7) orbits, with independent full d-point composition verification
 *    (verify_theta_exact) before accepting any witness.
 */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#ifdef _OPENMP
#include <omp.h>
#endif

#ifdef _WIN32
#define EG_EXP __declspec(dllexport)
#else
#define EG_EXP __attribute__((visibility("default")))
#endif

#define MAXN 200000
#define MAXD 272
#define MAXB 16
#define HT_SIZE 524288
#define HT_MASK (HT_SIZE - 1)
#define MAX_BUDGET 150000
#define MAX_RECS (MAX_BUDGET * 3 + 4)

static inline uint32_t hash_u16(const uint16_t *a, int len) {
    uint32_t h = 2166136261u;
    for (int i = 0; i < len; ++i) {
        h ^= (uint32_t)a[i];
        h *= 16777619u;
    }
    return h;
}

static inline void perm_mul(uint16_t *out, const uint16_t *a, const uint16_t *b, int d) {
    for (int i = 0; i < d; ++i) out[i] = a[b[i]];
}

static inline void perm_inv(uint16_t *out, const uint16_t *a, int d) {
    for (int i = 0; i < d; ++i) out[a[i]] = (uint16_t)i;
}

static inline int perm_eq(const uint16_t *a, const uint16_t *b, int len) {
    return memcmp(a, b, (size_t)len * sizeof(uint16_t)) == 0;
}

typedef struct {
    int n, d, b_len;
    uint16_t base[MAXB];
    uint16_t *elems;
    uint16_t *invs;
    uint16_t *b_img;
    int ht[HT_SIZE];
    int bht[HT_SIZE];
} Group;

static inline const uint16_t *grp_el(const Group *G, int id) { return G->elems + (size_t)id * (size_t)G->d; }
static inline const uint16_t *grp_iv(const Group *G, int id) { return G->invs + (size_t)id * (size_t)G->d; }
static inline const uint16_t *grp_bi(const Group *G, int id) { return G->b_img + (size_t)id * (size_t)G->b_len; }

static int grp_find_full(const Group *G, const uint16_t *a) {
    uint32_t idx = hash_u16(a, G->d) & HT_MASK;
    while (G->ht[idx] >= 0) {
        if (perm_eq(grp_el(G, G->ht[idx]), a, G->d)) return G->ht[idx];
        idx = (idx + 1) & HT_MASK;
    }
    return -1;
}

static int grp_insert_full(Group *G, const uint16_t *a) {
    uint32_t idx = hash_u16(a, G->d) & HT_MASK;
    while (G->ht[idx] >= 0) {
        if (perm_eq(grp_el(G, G->ht[idx]), a, G->d)) return G->ht[idx];
        idx = (idx + 1) & HT_MASK;
    }
    if (G->n >= MAXN) return -1;
    int id = G->n++;
    memcpy(G->elems + (size_t)id * (size_t)G->d, a, (size_t)G->d * sizeof(uint16_t));
    perm_inv(G->invs + (size_t)id * (size_t)G->d, a, G->d);
    G->ht[idx] = id;
    return id;
}

static int build_verified_base(Group *G) {
    int n = G->n, d = G->d;
    int *stab = (int *)malloc(sizeof(int) * (size_t)n);
    if (!stab) return 0;
    int n_stab = 0;
    for (int id = 1; id < n; ++id) stab[n_stab++] = id;
    int b_len = 0;
    while (n_stab > 0 && b_len < MAXB) {
        const uint16_t *rp = grp_el(G, stab[0]);
        int chosen = -1;
        for (int p = 0; p < d; ++p) {
            if (rp[p] != (uint16_t)p) { chosen = p; break; }
        }
        if (chosen < 0) { free(stab); return 0; }
        G->base[b_len++] = (uint16_t)chosen;
        int n_next = 0;
        for (int i = 0; i < n_stab; ++i) {
            int id = stab[i];
            if (grp_el(G, id)[chosen] == (uint16_t)chosen) stab[n_next++] = id;
        }
        n_stab = n_next;
    }
    free(stab);
    if (n_stab != 0) return 0;
    if (b_len == 0) { G->base[b_len++] = 0; }

    G->b_len = b_len;
    G->b_img = (uint16_t *)malloc((size_t)n * (size_t)b_len * sizeof(uint16_t));
    if (!G->b_img) return 0;
    for (int i = 0; i < HT_SIZE; ++i) G->bht[i] = -1;
    for (int id = 0; id < n; ++id) {
        const uint16_t *ep = grp_el(G, id);
        uint16_t *bi = G->b_img + (size_t)id * (size_t)b_len;
        for (int k = 0; k < b_len; ++k) bi[k] = ep[G->base[k]];
        uint32_t idx = hash_u16(bi, b_len) & HT_MASK;
        while (G->bht[idx] >= 0) {
            if (perm_eq(grp_bi(G, G->bht[idx]), bi, b_len)) return 0;
            idx = (idx + 1) & HT_MASK;
        }
        G->bht[idx] = id;
    }
    return 1;
}

static inline int grp_mul_id(const Group *G, int a, int b) {
    uint16_t key[MAXB];
    const uint16_t *ap = grp_el(G, a);
    const uint16_t *bb = grp_bi(G, b);
    int bl = G->b_len;
    for (int k = 0; k < bl; ++k) key[k] = ap[bb[k]];
    uint32_t idx = hash_u16(key, bl) & HT_MASK;
    while (G->bht[idx] >= 0) {
        if (perm_eq(grp_bi(G, G->bht[idx]), key, bl)) return G->bht[idx];
        idx = (idx + 1) & HT_MASK;
    }
    return -1;
}

static inline int grp_mul_full_id(const Group *G, int a, int b) {
    uint16_t c[MAXD];
    perm_mul(c, grp_el(G, a), grp_el(G, b), G->d);
    return grp_find_full(G, c);
}

static inline int grp_inv_id(const Group *G, int a) {
    return grp_find_full(G, grp_iv(G, a));
}

static inline uint64_t xorshift64(uint64_t *s) {
    uint64_t x = *s;
    x ^= x << 13; x ^= x >> 7; x ^= x << 17;
    return (*s = x);
}

typedef struct {
    int32_t s0[64];
    int32_t s1[64];
    uint8_t first, last;
    int32_t ep;
} WalkRec;

typedef struct {
    int *head; uint32_t *head_st; uint32_t h_stamp;
    int *next; WalkRec *recs; uint8_t (*words)[128];
    uint32_t *st0; uint32_t *st1; uint32_t v_stamp;
    int32_t *m2; uint32_t *m2_st;
    int32_t *m2i; uint32_t *m2i_st; uint32_t m_stamp;
} ThreadScratch;

static int alloc_scratch(ThreadScratch *ts, int n) {
    memset(ts, 0, sizeof(*ts));
    ts->head = (int *)malloc(sizeof(int) * (size_t)n);
    ts->head_st = (uint32_t *)calloc((size_t)n, sizeof(uint32_t));
    ts->next = (int *)malloc(sizeof(int) * (size_t)MAX_RECS);
    ts->recs = (WalkRec *)malloc(sizeof(WalkRec) * (size_t)MAX_RECS);
    ts->words = (uint8_t (*)[128])malloc(sizeof(uint8_t) * 128 * (size_t)MAX_RECS);
    ts->st0 = (uint32_t *)calloc((size_t)n, sizeof(uint32_t));
    ts->st1 = (uint32_t *)calloc((size_t)n, sizeof(uint32_t));
    ts->m2 = (int32_t *)malloc(sizeof(int32_t) * (size_t)n);
    ts->m2_st = (uint32_t *)calloc((size_t)n, sizeof(uint32_t));
    ts->m2i = (int32_t *)malloc(sizeof(int32_t) * (size_t)n);
    ts->m2i_st = (uint32_t *)calloc((size_t)n, sizeof(uint32_t));
    if (!ts->head || !ts->head_st || !ts->next || !ts->recs || !ts->words ||
        !ts->st0 || !ts->st1 || !ts->m2 || !ts->m2_st || !ts->m2i || !ts->m2i_st) return 0;
    ts->h_stamp = 1; ts->v_stamp = 1; ts->m_stamp = 1;
    return 1;
}

static void free_scratch(ThreadScratch *ts) {
    free(ts->head); free(ts->head_st); free(ts->next); free(ts->recs); free(ts->words);
    free(ts->st0); free(ts->st1); free(ts->m2); free(ts->m2_st); free(ts->m2i); free(ts->m2i_st);
}

static inline int lazy_m2(const Group *G, ThreadScratch *ts, int cur, int g2) {
    if (ts->m2_st[cur] == ts->m_stamp) return ts->m2[cur];
    int v = grp_mul_id(G, cur, g2);
    ts->m2[cur] = (int32_t)v; ts->m2_st[cur] = ts->m_stamp;
    return v;
}

static inline int lazy_m2i(const Group *G, ThreadScratch *ts, int cur, int g2i) {
    if (ts->m2i_st[cur] == ts->m_stamp) return ts->m2i[cur];
    int v = grp_mul_id(G, cur, g2i);
    ts->m2i[cur] = (int32_t)v; ts->m2i_st[cur] = ts->m_stamp;
    return v;
}

/* Independent exact verifier using full d-point permutation composition. */
static int verify_theta_exact(const Group *G, int g1, int g2, int g1i, int g2i, int L, const uint8_t w[3][128]) {
    int gs[3] = {0, g1, g2}, gsi[3] = {0, g1i, g2i};
    int seen_first = 0, seen_last = 0, s0[192], ns0 = 0, s1[192], ns1 = 0, eps[3];
    s0[ns0++] = 0;
    for (int bi = 0; bi < 3; ++bi) {
        seen_first |= (1 << w[bi][0]);
        seen_last |= (1 << w[bi][L - 1]);
        int cur = 0;
        for (int t = 0; t < L; ++t) {
            if (t > 0 && w[bi][t] == w[bi][t - 1]) return 0;
            int sg = ((t & 1) == 0) ? gs[w[bi][t]] : gsi[w[bi][t]];
            if (sg != 0) cur = grp_mul_full_id(G, cur, sg);
            if (cur < 0) return 0;
            if ((t & 1) == 0) s1[ns1++] = cur;
            else if (t < L - 1) s0[ns0++] = cur;
            else eps[bi] = cur;
        }
    }
    if (seen_first != 7 || seen_last != 7) return 0;
    if (eps[0] != eps[1] || eps[0] != eps[2] || eps[0] == 0) return 0;
    s0[ns0++] = eps[0];
    for (int i = 0; i < ns0; ++i) for (int j = i + 1; j < ns0; ++j) if (s0[i] == s0[j]) return 0;
    for (int i = 0; i < ns1; ++i) for (int j = i + 1; j < ns1; ++j) if (s1[i] == s1[j]) return 0;
    return 1;
}

static inline int step_vertex(
    const Group *G, ThreadScratch *ts,
    const int32_t *rmul_g1, const int32_t *rmul_g1i,
    int g2, int g2i, int cur, int c, int is_even
) {
    if (c == 0) return cur;
    if (c == 1) return is_even ? rmul_g1[cur] : rmul_g1i[cur];
    return is_even ? lazy_m2(G, ts, cur, g2) : lazy_m2i(G, ts, cur, g2i);
}

static int find_theta_L(
    const Group *G, ThreadScratch *ts,
    const int32_t *rmul_g1, const int32_t *rmul_g1i,
    int g1, int g2, int g1i, int g2i, int L, int budget, uint64_t seed, int c4_mask
) {
    if (budget > MAX_BUDGET) budget = MAX_BUDGET;
    int half = L / 2;
    if (++ts->h_stamp == 0) { memset(ts->head_st, 0, sizeof(uint32_t) * (size_t)G->n); ts->h_stamp = 1; }
    uint32_t hs = ts->h_stamp;
    int nrec = 0;
    uint64_t rng = seed ? seed : 0x9e3779b97f4a7c15ULL;
    int found = 0, gs0[3] = {0, g1, g2};

    for (int it = 0; it < budget && !found; ++it) {
        for (int first = 0; first < 3 && !found; ++first) {
            if (++ts->v_stamp == 0) {
                memset(ts->st0, 0, sizeof(uint32_t) * (size_t)G->n);
                memset(ts->st1, 0, sizeof(uint32_t) * (size_t)G->n);
                ts->v_stamp = 1;
            }
            uint32_t stamp = ts->v_stamp;
            int cur = gs0[first];
            ts->st0[0] = stamp; ts->st1[cur] = stamp;
            WalkRec r; uint8_t cur_w[128];
            cur_w[0] = (uint8_t)first; r.first = (uint8_t)first; r.s1[0] = (int32_t)cur;
            int ns0 = 0, ns1 = 1, ok = 1, prev_c = first, prev2_c = -1;

            for (int t = 1; t < L; ++t) {
                int c1 = (prev_c + 1) % 3, c2 = (prev_c + 2) % 3;
                int pref_swap = 0;
                if (c4_mask != 0 && prev2_c >= 0 && (c4_mask & (1 << ((prev2_c + prev_c) - 1)))) {
                    if (c1 == prev2_c) pref_swap = 1;
                } else if (xorshift64(&rng) & 1ULL) {
                    pref_swap = 1;
                }
                if (pref_swap) { int tmp = c1; c1 = c2; c2 = tmp; }

                int is_ev = ((t & 1) == 0);
                int v1 = step_vertex(G, ts, rmul_g1, rmul_g1i, g2, g2i, cur, c1, is_ev);
                int bad1 = is_ev ? (ts->st1[v1] == stamp) : (t < L - 1 ? (ts->st0[v1] == stamp) : (v1 == 0 || ts->st0[v1] == stamp));
                int c = c1, nxt = v1;
                if (bad1) {
                    int v2 = step_vertex(G, ts, rmul_g1, rmul_g1i, g2, g2i, cur, c2, is_ev);
                    int bad2 = is_ev ? (ts->st1[v2] == stamp) : (t < L - 1 ? (ts->st0[v2] == stamp) : (v2 == 0 || ts->st0[v2] == stamp));
                    if (bad2) { ok = 0; break; }
                    c = c2; nxt = v2;
                }
                cur_w[t] = (uint8_t)c;
                prev2_c = prev_c; prev_c = c; cur = nxt;
                if (is_ev) { ts->st1[cur] = stamp; r.s1[ns1++] = (int32_t)cur; }
                else if (t < L - 1) { ts->st0[cur] = stamp; r.s0[ns0++] = (int32_t)cur; }
                else { r.ep = (int32_t)cur; r.last = (uint8_t)c; }
            }
            if (!ok) continue;
            int idx = nrec++;
            ts->recs[idx] = r;
            memcpy(ts->words[idx], cur_w, (size_t)L);
            int prev_h = (ts->head_st[r.ep] == hs) ? ts->head[r.ep] : -1;
            ts->next[idx] = prev_h; ts->head[r.ep] = idx; ts->head_st[r.ep] = hs;

            int b0[16], b1[16], b2[16], n0 = 0, n1 = 0, n2 = 0;
            for (int p = ts->head[r.ep]; p >= 0; p = ts->next[p]) {
                int f = ts->recs[p].first;
                if (f == 0 && n0 < 16) b0[n0++] = p;
                else if (f == 1 && n1 < 16) b1[n1++] = p;
                else if (f == 2 && n2 < 16) b2[n2++] = p;
            }
            if (n0 && n1 && n2) {
                int lim0 = (r.first == 0) ? 1 : n0;
                int lim1 = (r.first == 1) ? 1 : n1;
                int lim2 = (r.first == 2) ? 1 : n2;
                for (int i0 = 0; i0 < lim0 && !found; ++i0) {
                    int id0 = (r.first == 0) ? idx : b0[i0];
                    for (int i1 = 0; i1 < lim1 && !found; ++i1) {
                        int id1 = (r.first == 1) ? idx : b1[i1];
                        if (ts->recs[id0].last == ts->recs[id1].last) continue;
                        if (++ts->v_stamp == 0) {
                            memset(ts->st0, 0, sizeof(uint32_t) * (size_t)G->n);
                            memset(ts->st1, 0, sizeof(uint32_t) * (size_t)G->n);
                            ts->v_stamp = 1;
                        }
                        uint32_t ds = ts->v_stamp;
                        int dj = 1;
                        for (int k = 0; k < half - 1; ++k) ts->st0[ts->recs[id0].s0[k]] = ds;
                        for (int k = 0; k < half; ++k) ts->st1[ts->recs[id0].s1[k]] = ds;
                        for (int k = 0; k < half - 1; ++k) if (ts->st0[ts->recs[id1].s0[k]] == ds) { dj = 0; break; }
                        if (!dj) continue;
                        for (int k = 0; k < half; ++k) if (ts->st1[ts->recs[id1].s1[k]] == ds) { dj = 0; break; }
                        if (!dj) continue;
                        for (int k = 0; k < half - 1; ++k) ts->st0[ts->recs[id1].s0[k]] = ds;
                        for (int k = 0; k < half; ++k) ts->st1[ts->recs[id1].s1[k]] = ds;
                        for (int i2 = 0; i2 < lim2 && !found; ++i2) {
                            int id2 = (r.first == 2) ? idx : b2[i2];
                            if (ts->recs[id2].last == ts->recs[id0].last || ts->recs[id2].last == ts->recs[id1].last) continue;
                            int dj2 = 1;
                            for (int k = 0; k < half - 1; ++k) if (ts->st0[ts->recs[id2].s0[k]] == ds) { dj2 = 0; break; }
                            if (!dj2) continue;
                            for (int k = 0; k < half; ++k) if (ts->st1[ts->recs[id2].s1[k]] == ds) { dj2 = 0; break; }
                            if (dj2) {
                                uint8_t ww[3][128];
                                memcpy(ww[0], ts->words[id0], (size_t)L);
                                memcpy(ww[1], ts->words[id1], (size_t)L);
                                memcpy(ww[2], ts->words[id2], (size_t)L);
                                if (verify_theta_exact(G, g1, g2, g1i, g2i, L, ww)) { found = 1; break; }
                            }
                        }
                    }
                }
            }
        }
    }
    return found;
}

static int verify_simple_c(const Group *G, int n_cls, const int *cls_rep, const int *cls_elems_off, const int *cls_elems, int is_abelian) {
    int n = G->n;
    if (n <= 2 || is_abelian) return 0;
    uint8_t *seen = (uint8_t *)malloc((size_t)n);
    int *que = (int *)malloc(sizeof(int) * (size_t)n);
    if (!seen || !que) { free(seen); free(que); return 0; }
    int is_simple = 1;
    for (int ci = 0; ci < n_cls && is_simple; ++ci) {
        if (cls_rep[ci] == 0) continue;
        int off = cls_elems_off[ci];
        int sz = cls_elems_off[ci + 1] - off;
        const int *ce = cls_elems + off;
        int ng = (sz < 3) ? sz : 3;
        int reached = 0;
        for (int pass = 0; pass < 2 && !reached; ++pass) {
            int use_ng = (pass == 0) ? ng : sz;
            memset(seen, 0, (size_t)n);
            int q0 = 0, q1 = 0;
            seen[0] = 1; que[q1++] = 0;
            while (q0 < q1 && q1 <= n / 2) {
                int u = que[q0++];
                for (int k = 0; k < use_ng && q1 <= n / 2; ++k) {
                    int v = grp_mul_id(G, u, ce[k]);
                    if (!seen[v]) { seen[v] = 1; que[q1++] = v; }
                }
            }
            if (q1 > n / 2) reached = 1;
        }
        if (!reached) is_simple = 0;
    }
    free(seen); free(que);
    return is_simple;
}

static int elem_order_c(const Group *G, int x) {
    int cur = x, k = 1;
    while (cur != 0 && k <= G->n) { cur = grp_mul_id(G, cur, x); k++; }
    return k;
}

typedef struct {
    int64_t order, n_classes, is_simple, base_len, n_gen_q_orbits, n_gen_total_pairs;
    int64_t solved_4, solved_8, solved_16, solved_32, solved_64, solved_128, missed;
} SimpleStats;

typedef struct { int g2, orb_sz, mult; } CandPair;

EG_EXP int verify_simple_group_c(int d, int n_gens, const uint16_t *gen_perms, SimpleStats *out) {
    memset(out, 0, sizeof(SimpleStats));
    if (d < 1 || d > MAXD || n_gens < 1 || n_gens > 8) return -1;
    Group *G = (Group *)calloc(1, sizeof(Group));
    if (!G) return -1;
    G->n = 0; G->d = d;
    G->elems = (uint16_t *)malloc((size_t)MAXN * (size_t)d * sizeof(uint16_t));
    G->invs  = (uint16_t *)malloc((size_t)MAXN * (size_t)d * sizeof(uint16_t));
    if (!G->elems || !G->invs) { free(G->elems); free(G->invs); free(G); return -1; }
    for (int i = 0; i < HT_SIZE; ++i) G->ht[i] = -1;
    uint16_t idp[MAXD];
    for (int i = 0; i < d; ++i) idp[i] = (uint16_t)i;
    grp_insert_full(G, idp);
    uint16_t gperms[8][MAXD];
    int gens_id[8], inv_gens_id[8];
    for (int i = 0; i < n_gens; ++i) {
        uint8_t seen_p[MAXD];
        memset(seen_p, 0, (size_t)d);
        for (int j = 0; j < d; ++j) {
            uint16_t val = gen_perms[i * d + j];
            if (val >= (uint16_t)d || seen_p[val]) {
                free(G->elems); free(G->invs); free(G);
                return -5;
            }
            seen_p[val] = 1;
            gperms[i][j] = val;
        }
        gens_id[i] = grp_insert_full(G, gperms[i]);
    }
    int qh = 0;
    while (qh < G->n) {
        const uint16_t *u = grp_el(G, qh++);
        for (int i = 0; i < n_gens; ++i) {
            uint16_t v[MAXD];
            perm_mul(v, u, gperms[i], d);
            if (grp_insert_full(G, v) < 0) { free(G->elems); free(G->invs); free(G); return -2; }
        }
    }
    if (!build_verified_base(G)) { free(G->b_img); free(G->elems); free(G->invs); free(G); return -4; }
    for (int i = 0; i < n_gens; ++i) inv_gens_id[i] = grp_inv_id(G, gens_id[i]);

    int n = G->n;
    int *elem_cls = (int *)malloc(sizeof(int) * (size_t)n);
    int *cls_rep = (int *)malloc(sizeof(int) * (size_t)n);
    int *cls_sz = (int *)malloc(sizeof(int) * (size_t)n);
    int *cls_ord = (int *)malloc(sizeof(int) * (size_t)n);
    int *cls_off = (int *)malloc(sizeof(int) * (size_t)(n + 1));
    int *cls_el = (int *)malloc(sizeof(int) * (size_t)n);
    int *inv_id = (int *)malloc(sizeof(int) * (size_t)n);
    uint8_t *seen2 = (uint8_t *)malloc((size_t)n);
    int *cent = (int *)malloc(sizeof(int) * (size_t)n);
    int *cent_inv = (int *)malloc(sizeof(int) * (size_t)n);
    int32_t *rmul_rep = (int32_t *)malloc(sizeof(int32_t) * (size_t)n);
    int32_t *rmul_repi = (int32_t *)malloc(sizeof(int32_t) * (size_t)n);
    CandPair *cands = (CandPair *)malloc(sizeof(CandPair) * (size_t)n);
    if (!elem_cls || !cls_rep || !cls_sz || !cls_ord || !cls_off || !cls_el || !inv_id ||
        !seen2 || !cent || !cent_inv || !rmul_rep || !rmul_repi || !cands) {
        free(elem_cls); free(cls_rep); free(cls_sz); free(cls_ord); free(cls_off); free(cls_el);
        free(inv_id); free(seen2); free(cent); free(cent_inv); free(rmul_rep); free(rmul_repi);
        free(cands); free(G->b_img); free(G->elems); free(G->invs); free(G);
        return -1;
    }
    for (int i = 0; i < n; ++i) elem_cls[i] = -1;
    int n_cls = 0, el_pos = 0;
    for (int x = 0; x < n; ++x) {
        if (elem_cls[x] >= 0) continue;
        cls_off[n_cls] = el_pos;
        int q0 = el_pos;
        elem_cls[x] = n_cls; cls_el[el_pos++] = x;
        while (q0 < el_pos) {
            int u = cls_el[q0++];
            for (int i = 0; i < n_gens; ++i) {
                int vid = grp_mul_id(G, inv_gens_id[i], grp_mul_id(G, u, gens_id[i]));
                if (elem_cls[vid] < 0) { elem_cls[vid] = n_cls; cls_el[el_pos++] = vid; }
            }
        }
        cls_rep[n_cls] = x;
        cls_sz[n_cls] = el_pos - cls_off[n_cls];
        cls_ord[n_cls] = elem_order_c(G, x);
        n_cls++;
    }
    cls_off[n_cls] = el_pos;
    int is_abelian = (n_cls == n);
    int is_simple = verify_simple_c(G, n_cls, cls_rep, cls_off, cls_el, is_abelian);
    free(cls_off); free(cls_el);
    for (int i = 0; i < n; ++i) inv_id[i] = grp_inv_id(G, i);

    int *cls_order = (int *)malloc(sizeof(int) * (size_t)n_cls);
    int *cls_rank = (int *)malloc(sizeof(int) * (size_t)n_cls);
    if (!cls_order || !cls_rank) {
        free(cls_order); free(cls_rank); free(elem_cls); free(cls_rep); free(cls_sz); free(cls_ord);
        free(inv_id); free(seen2); free(cent); free(cent_inv); free(rmul_rep); free(rmul_repi);
        free(cands); free(G->b_img); free(G->elems); free(G->invs); free(G);
        return -1;
    }
    for (int i = 0; i < n_cls; ++i) cls_order[i] = i;
    for (int i = 0; i < n_cls; ++i) {
        for (int j = i + 1; j < n_cls; ++j) {
            int a = cls_order[i], b = cls_order[j];
            int key_a = (cls_rep[a] == 0) ? 1000000000 : cls_ord[a];
            int key_b = (cls_rep[b] == 0) ? 1000000000 : cls_ord[b];
            if (key_b > key_a) { cls_order[i] = b; cls_order[j] = a; }
        }
    }
    for (int r = 0; r < n_cls; ++r) cls_rank[cls_order[r]] = r;

    int gen_thresh = is_simple ? (n / 5) : (n / 2);
    int64_t n_orbs_total = 0, total_gen_pairs = 0;
    int64_t s4 = 0, s8 = 0, s16 = 0, s32 = 0, s64 = 0, s128 = 0, miss = 0;
    int alloc_err = 0;

    for (int r_ci = 0; r_ci < n_cls && !alloc_err; ++r_ci) {
        int ci = cls_order[r_ci];
        int rep = cls_rep[ci];
        if (rep == 0) continue;
        int repi = inv_id[rep];
        int ord_g1 = cls_ord[ci];
        int ncent = 0;
        for (int h = 0; h < n; ++h) {
            if (grp_mul_id(G, h, rep) == grp_mul_id(G, rep, h)) {
                cent[ncent] = h; cent_inv[ncent] = inv_id[h]; ncent++;
            }
        }
        int u_idx;
        #pragma omp parallel for schedule(static)
        for (u_idx = 0; u_idx < n; ++u_idx) {
            rmul_rep[u_idx] = (int32_t)grp_mul_id(G, u_idx, rep);
            rmul_repi[u_idx] = (int32_t)grp_mul_id(G, u_idx, repi);
        }
        memset(seen2, 0, (size_t)n);
        int n_cands = 0;
        for (int g2 = 1; g2 < n; ++g2) {
            if (g2 == rep || seen2[g2]) continue;
            int r_g2 = cls_rank[elem_cls[g2]];
            if (r_g2 < r_ci) continue;
            int orb_sz = 0;
            for (int k = 0; k < ncent; ++k) {
                int vid = grp_mul_id(G, cent_inv[k], grp_mul_id(G, g2, cent[k]));
                if (!seen2[vid]) { seen2[vid] = 1; orb_sz++; }
            }
            cands[n_cands].g2 = g2;
            cands[n_cands].orb_sz = orb_sz;
            cands[n_cands].mult = (r_g2 > r_ci) ? 2 : 1;
            n_cands++;
        }
        int kc;
        #pragma omp parallel reduction(+:s4,s8,s16,s32,s64,s128,miss,n_orbs_total,total_gen_pairs)
        {
            uint32_t *sub_st = (uint32_t *)calloc((size_t)n, sizeof(uint32_t));
            uint32_t b_stamp = 1;
            int *sq = (int *)malloc(sizeof(int) * (size_t)n);
            ThreadScratch ts;
            int ok_ts = alloc_scratch(&ts, n);
            if (!sub_st || !sq || !ok_ts) {
                #pragma omp critical
                { alloc_err = 1; }
            }
            #pragma omp for schedule(dynamic, 16)
            for (kc = 0; kc < n_cands; ++kc) {
                if (!sub_st || !sq || !ok_ts) continue;
                int g2 = cands[kc].g2;
                int g2i = inv_id[g2];
                int mult = cands[kc].mult;
                if (++ts.m_stamp == 0) {
                    memset(ts.m2_st, 0, sizeof(uint32_t) * (size_t)n);
                    memset(ts.m2i_st, 0, sizeof(uint32_t) * (size_t)n);
                    ts.m_stamp = 1;
                }
                if (++b_stamp == 0) {
                    memset(sub_st, 0, sizeof(uint32_t) * (size_t)n);
                    b_stamp = 1;
                }
                int q0 = 0, q1 = 0, cur = 0;
                while (sub_st[cur] != b_stamp) { sub_st[cur] = b_stamp; sq[q1++] = cur; cur = rmul_rep[cur]; }
                while (q0 < q1 && q1 <= gen_thresh) {
                    int u = sq[q0++];
                    int v2 = lazy_m2(G, &ts, u, g2);
                    if (sub_st[v2] != b_stamp) {
                        int w = v2;
                        while (sub_st[w] != b_stamp) { sub_st[w] = b_stamp; sq[q1++] = w; w = rmul_rep[w]; }
                    }
                }
                if (q1 <= gen_thresh) continue;
                n_orbs_total += mult;
                total_gen_pairs += (int64_t)mult * (int64_t)cls_sz[ci] * (int64_t)cands[kc].orb_sz;
                uint64_t seed = ((uint64_t)ci * 1000003ULL + (uint64_t)kc + 1ULL) * 0x9e3779b97f4a7c15ULL;
                int hit = 0;
                if (!hit && find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 4, 30, seed, 0)) { s4 += mult; hit = 1; }
                if (!hit && find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 8, 80, seed + 1, 0)) { s8 += mult; hit = 1; }
                if (!hit && find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 16, 300, seed + 2, 0)) { s16 += mult; hit = 1; }
                if (!hit && find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 32, 16000, seed + 3, 0)) { s32 += mult; hit = 1; }
                if (!hit && find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 64, 40000, seed + 4, 0)) { s64 += mult; hit = 1; }
                if (!hit) {
                    /* Deep fallback: compute C4-pair mask (ord 2 pairs) + deeper budgets up to L=128. */
                    int c4m = 0;
                    if (ord_g1 == 2) c4m |= 1;
                    if (cls_ord[elem_cls[g2]] == 2) c4m |= 2;
                    int diff12 = grp_mul_id(G, repi, g2);
                    if (diff12 >= 0 && cls_ord[elem_cls[diff12]] == 2) c4m |= 4;
                    if (c4m != 0) {
                        if (!hit && find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 16, 6000, seed + 101, c4m)) { s16 += mult; hit = 1; }
                        if (!hit && find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 32, 30000, seed + 102, c4m)) { s32 += mult; hit = 1; }
                        for (int rt = 0; rt < 8 && !hit; ++rt) {
                            if (find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 64, 40000, seed + 200 + (uint64_t)rt * 1315423911ULL, c4m)) {
                                s64 += mult; hit = 1;
                            }
                        }
                        for (int rt = 0; rt < 8 && !hit; ++rt) {
                            if (find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 128, 60000, seed + 3000 + (uint64_t)rt * 2654435761ULL, c4m)) {
                                s128 += mult; hit = 1;
                            }
                        }
                    }
                    if (!hit && find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 16, 20000, seed + 401, 0)) { s16 += mult; hit = 1; }
                    if (!hit && find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 32, 60000, seed + 402, 0)) { s32 += mult; hit = 1; }
                    for (int rt = 0; rt < 16 && !hit; ++rt) {
                        if (find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 64, 40000, seed + 500 + (uint64_t)rt * 1315423911ULL, 0)) {
                            s64 += mult; hit = 1;
                        }
                    }
                    if (!hit && find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 64, 150000, seed + 999, 0)) { s64 += mult; hit = 1; }
                    for (int rt = 0; rt < 16 && !hit; ++rt) {
                        if (find_theta_L(G, &ts, rmul_rep, rmul_repi, rep, g2, repi, g2i, 128, 60000, seed + 5000 + (uint64_t)rt * 2654435761ULL, 0)) {
                            s128 += mult; hit = 1;
                        }
                    }
                }
                if (!hit) miss += mult;
            }
            free(sub_st); free(sq); free_scratch(&ts);
        }
    }
    int blen_out = G->b_len;
    free(cls_order); free(cls_rank); free(elem_cls); free(cls_rep); free(cls_sz); free(cls_ord);
    free(inv_id); free(seen2); free(cent); free(cent_inv);
    free(rmul_rep); free(rmul_repi); free(cands);
    free(G->b_img); free(G->elems); free(G->invs); free(G);
    if (alloc_err) return -1;
    out->order = n; out->n_classes = n_cls; out->is_simple = is_simple; out->base_len = blen_out;
    out->n_gen_q_orbits = n_orbs_total; out->n_gen_total_pairs = total_gen_pairs;
    out->solved_4 = s4; out->solved_8 = s8; out->solved_16 = s16;
    out->solved_32 = s32; out->solved_64 = s64; out->solved_128 = s128; out->missed = miss;
    return 0;
}
