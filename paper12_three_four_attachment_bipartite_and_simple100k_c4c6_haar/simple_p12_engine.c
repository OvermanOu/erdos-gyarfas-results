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

#define MAXN 100000
#define MAXD 65
#define HT_SIZE 262144
#define HT_MASK (HT_SIZE - 1)

typedef struct {
    uint8_t p[MAXD];
} Perm;

static inline uint32_t perm_hash(const Perm *a, int d) {
    uint32_t h = 2166136261u;
    for (int i = 0; i < d; ++i) {
        h ^= a->p[i];
        h *= 16777619u;
    }
    return h;
}

static inline void perm_mul(Perm *out, const Perm *a, const Perm *b, int d) {
    for (int i = 0; i < d; ++i) out->p[i] = a->p[b->p[i]];
}

static inline void perm_inv(Perm *out, const Perm *a, int d) {
    for (int i = 0; i < d; ++i) out->p[a->p[i]] = (uint8_t)i;
}

static inline int perm_eq(const Perm *a, const Perm *b, int d) {
    return memcmp(a->p, b->p, (size_t)d) == 0;
}

typedef struct {
    int n, d;
    Perm elems[MAXN];
    Perm invs[MAXN];
    int ht[HT_SIZE];
} Group;

static int grp_find(const Group *G, const Perm *a) {
    uint32_t idx = perm_hash(a, G->d) & HT_MASK;
    while (G->ht[idx] >= 0) {
        if (perm_eq(&G->elems[G->ht[idx]], a, G->d)) return G->ht[idx];
        idx = (idx + 1) & HT_MASK;
    }
    return -1;
}

static int grp_insert(Group *G, const Perm *a) {
    uint32_t idx = perm_hash(a, G->d) & HT_MASK;
    while (G->ht[idx] >= 0) {
        if (perm_eq(&G->elems[G->ht[idx]], a, G->d)) return G->ht[idx];
        idx = (idx + 1) & HT_MASK;
    }
    if (G->n >= MAXN) return -1;
    int id = G->n++;
    G->elems[id] = *a;
    perm_inv(&G->invs[id], a, G->d);
    G->ht[idx] = id;
    return id;
}

static inline int grp_mul_id(const Group *G, int a, int b) {
    Perm c;
    perm_mul(&c, &G->elems[a], &G->elems[b], G->d);
    return grp_find(G, &c);
}

static inline int grp_inv_id(const Group *G, int a) {
    return grp_find(G, &G->invs[a]);
}

static inline uint64_t xorshift64(uint64_t *s) {
    uint64_t x = *s;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    return (*s = x);
}

typedef struct {
    int32_t s0[32];
    int32_t s1[32];
    uint8_t first, last;
    int32_t ep;
} WalkRec;

/* Independent exact verifier for a found Theta(L, L, L) witness. */
static int verify_theta_exact(const Group *G, int g1, int g2, int g1i, int g2i, int L, const uint8_t w[3][64]) {
    int gs[3] = {0, g1, g2}, gsi[3] = {0, g1i, g2i};
    int seen_first = 0, seen_last = 0;
    int s0[96], ns0 = 0, s1[96], ns1 = 0, eps[3];
    s0[ns0++] = 0;
    for (int bi = 0; bi < 3; ++bi) {
        seen_first |= (1 << w[bi][0]);
        seen_last |= (1 << w[bi][L - 1]);
        int cur = 0;
        for (int t = 0; t < L; ++t) {
            if (t > 0 && w[bi][t] == w[bi][t - 1]) return 0;
            int sg = ((t & 1) == 0) ? gs[w[bi][t]] : gsi[w[bi][t]];
            if (sg != 0) cur = grp_mul_id(G, cur, sg);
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

static int find_theta_L(
    const Group *G,
    const int32_t *rmul_g1, const int32_t *rmul_g2,
    const int32_t *rmul_g1i, const int32_t *rmul_g2i,
    int g1, int g2, int g1i, int g2i, int L, int budget, uint64_t seed
) {
    int half = L / 2;
    int *head = (int *)malloc(sizeof(int) * (size_t)G->n);
    int *next = (int *)malloc(sizeof(int) * (size_t)(budget * 3 + 4));
    WalkRec *recs = (WalkRec *)malloc(sizeof(WalkRec) * (size_t)(budget * 3 + 4));
    uint8_t (*words)[64] = (uint8_t (*)[64])malloc(sizeof(uint8_t) * 64 * (size_t)(budget * 3 + 4));
    uint32_t *st0 = (uint32_t *)calloc((size_t)G->n, sizeof(uint32_t));
    uint32_t *st1 = (uint32_t *)calloc((size_t)G->n, sizeof(uint32_t));
    if (!head || !next || !recs || !words || !st0 || !st1) {
        free(head); free(next); free(recs); free(words); free(st0); free(st1);
        return 0;
    }
    for (int i = 0; i < G->n; ++i) head[i] = -1;
    int nrec = 0;
    uint32_t stamp = 1;
    uint64_t rng = seed ? seed : 0x9e3779b97f4a7c15ULL;
    int found = 0;
    const int32_t *fwd[3] = {NULL, rmul_g1, rmul_g2};
    const int32_t *bwd[3] = {NULL, rmul_g1i, rmul_g2i};
    int gs0[3] = {0, g1, g2};

    for (int it = 0; it < budget && !found; ++it) {
        for (int first = 0; first < 3 && !found; ++first) {
            stamp++;
            int cur = gs0[first];
            st0[0] = stamp;
            st1[cur] = stamp;
            WalkRec r;
            uint8_t cur_w[64];
            cur_w[0] = (uint8_t)first;
            r.first = (uint8_t)first;
            r.s1[0] = (int32_t)cur;
            int ns0 = 0, ns1 = 1, ok = 1, prev_c = first;
            for (int t = 1; t < L; ++t) {
                int c1 = (prev_c + 1) % 3, c2 = (prev_c + 2) % 3;
                if (xorshift64(&rng) & 1ULL) { int tmp = c1; c1 = c2; c2 = tmp; }
                const int32_t *const *tbl = ((t & 1) == 0) ? fwd : bwd;
                int v1 = (c1 == 0) ? cur : tbl[c1][cur];
                int bad1 = ((t & 1) == 0) ? (st1[v1] == stamp) : (t < L - 1 ? (st0[v1] == stamp) : (v1 == 0 || st0[v1] == stamp));
                int c = c1, nxt = v1;
                if (bad1) {
                    int v2 = (c2 == 0) ? cur : tbl[c2][cur];
                    int bad2 = ((t & 1) == 0) ? (st1[v2] == stamp) : (t < L - 1 ? (st0[v2] == stamp) : (v2 == 0 || st0[v2] == stamp));
                    if (bad2) { ok = 0; break; }
                    c = c2;
                    nxt = v2;
                }
                cur_w[t] = (uint8_t)c;
                prev_c = c;
                cur = nxt;
                if ((t & 1) == 0) {
                    st1[cur] = stamp;
                    r.s1[ns1++] = (int32_t)cur;
                } else if (t < L - 1) {
                    st0[cur] = stamp;
                    r.s0[ns0++] = (int32_t)cur;
                } else {
                    r.ep = (int32_t)cur;
                    r.last = (uint8_t)c;
                }
            }
            if (!ok) continue;
            int idx = nrec++;
            recs[idx] = r;
            memcpy(words[idx], cur_w, (size_t)L);
            next[idx] = head[r.ep];
            head[r.ep] = idx;

            int b0[16], b1[16], b2[16], n0 = 0, n1 = 0, n2 = 0;
            for (int p = head[r.ep]; p >= 0; p = next[p]) {
                int f = recs[p].first;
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
                        if (recs[id0].last == recs[id1].last) continue;
                        stamp++;
                        int dj = 1;
                        for (int k = 0; k < half - 1; ++k) st0[recs[id0].s0[k]] = stamp;
                        for (int k = 0; k < half; ++k) st1[recs[id0].s1[k]] = stamp;
                        for (int k = 0; k < half - 1; ++k) if (st0[recs[id1].s0[k]] == stamp) { dj = 0; break; }
                        if (!dj) continue;
                        for (int k = 0; k < half; ++k) if (st1[recs[id1].s1[k]] == stamp) { dj = 0; break; }
                        if (!dj) continue;
                        for (int k = 0; k < half - 1; ++k) st0[recs[id1].s0[k]] = stamp;
                        for (int k = 0; k < half; ++k) st1[recs[id1].s1[k]] = stamp;
                        for (int i2 = 0; i2 < lim2 && !found; ++i2) {
                            int id2 = (r.first == 2) ? idx : b2[i2];
                            if (recs[id2].last == recs[id0].last || recs[id2].last == recs[id1].last) continue;
                            int dj2 = 1;
                            for (int k = 0; k < half - 1; ++k) if (st0[recs[id2].s0[k]] == stamp) { dj2 = 0; break; }
                            if (!dj2) continue;
                            for (int k = 0; k < half; ++k) if (st1[recs[id2].s1[k]] == stamp) { dj2 = 0; break; }
                            if (dj2) {
                                uint8_t ww[3][64];
                                memcpy(ww[0], words[id0], (size_t)L);
                                memcpy(ww[1], words[id1], (size_t)L);
                                memcpy(ww[2], words[id2], (size_t)L);
                                if (verify_theta_exact(G, g1, g2, g1i, g2i, L, ww)) {
                                    found = 1;
                                    break;
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    free(head); free(next); free(recs); free(words); free(st0); free(st1);
    return found;
}

/* Verify simplicity from first principles: every non-identity conjugacy class generates Q. */
static int verify_simple_c(const Group *G, int n_cls, const int *cls_rep, const int *gens_id, int n_gens) {
    int n = G->n;
    if (n <= 2) return 0;
    int *inv_g = (int *)malloc(sizeof(int) * (size_t)n_gens);
    uint8_t *seen = (uint8_t *)malloc((size_t)n);
    int *que = (int *)malloc(sizeof(int) * (size_t)n);
    if (!inv_g || !seen || !que) { free(inv_g); free(seen); free(que); return 0; }
    for (int i = 0; i < n_gens; ++i) inv_g[i] = grp_inv_id(G, gens_id[i]);

    int is_simple = 1;
    for (int ci = 0; ci < n_cls && is_simple; ++ci) {
        int rep = cls_rep[ci];
        if (rep == 0) continue;
        memset(seen, 0, (size_t)n);
        int q0 = 0, q1 = 0;
        seen[0] = 1; que[q1++] = 0;
        seen[rep] = 1; que[q1++] = rep;
        while (q0 < q1 && q1 < n) {
            int u = que[q0++];
            if (u != 0) {
                for (int i = 0; i < n_gens; ++i) {
                    int v = grp_mul_id(G, inv_g[i], grp_mul_id(G, u, gens_id[i]));
                    if (!seen[v]) { seen[v] = 1; que[q1++] = v; }
                }
            }
            for (int j = 0; j < q1 && q1 < n; ++j) {
                int w = que[j];
                int p1 = grp_mul_id(G, u, w);
                if (!seen[p1]) { seen[p1] = 1; que[q1++] = p1; }
                int p2 = grp_mul_id(G, w, u);
                if (!seen[p2]) { seen[p2] = 1; que[q1++] = p2; }
            }
        }
        if (q1 != n) is_simple = 0;
    }
    free(inv_g); free(seen); free(que);
    return is_simple;
}

typedef struct {
    int64_t order;
    int64_t n_classes;
    int64_t is_simple;
    int64_t n_gen_q_orbits;
    int64_t n_gen_total_pairs;
    int64_t solved_4;
    int64_t solved_8;
    int64_t solved_16;
    int64_t solved_32;
    int64_t solved_64;
    int64_t missed;
} SimpleStats;

typedef struct { int g2, orb_sz; } CandPair;

EG_EXP int verify_simple_group_c(int d, int n_gens, const uint8_t *gen_perms, SimpleStats *out) {
    memset(out, 0, sizeof(SimpleStats));
    if (d < 1 || d > MAXD || n_gens < 1 || n_gens > 8) return -1;
    Group *G = (Group *)malloc(sizeof(Group));
    if (!G) return -1;
    G->n = 0;
    G->d = d;
    for (int i = 0; i < HT_SIZE; ++i) G->ht[i] = -1;
    Perm idp;
    for (int i = 0; i < d; ++i) idp.p[i] = (uint8_t)i;
    grp_insert(G, &idp);
    Perm gperms[8], ginvp[8];
    int gens_id[8];
    for (int i = 0; i < n_gens; ++i) {
        for (int j = 0; j < d; ++j) gperms[i].p[j] = gen_perms[i * d + j];
        perm_inv(&ginvp[i], &gperms[i], d);
        gens_id[i] = grp_insert(G, &gperms[i]);
    }
    int qh = 0;
    while (qh < G->n) {
        Perm u = G->elems[qh++];
        for (int i = 0; i < n_gens; ++i) {
            Perm v;
            perm_mul(&v, &u, &gperms[i], d);
            if (grp_insert(G, &v) < 0) { free(G); return -2; }
        }
    }
    int n = G->n;
    uint8_t *vis = (uint8_t *)calloc((size_t)n, 1);
    int *cls_rep = (int *)malloc(sizeof(int) * (size_t)n);
    int *cls_sz = (int *)malloc(sizeof(int) * (size_t)n);
    int *que = (int *)malloc(sizeof(int) * (size_t)n);
    if (!vis || !cls_rep || !cls_sz || !que) {
        free(vis); free(cls_rep); free(cls_sz); free(que); free(G);
        return -1;
    }
    int n_cls = 0;
    for (int x = 0; x < n; ++x) {
        if (vis[x]) continue;
        int q0 = 0, q1 = 0;
        vis[x] = 1; que[q1++] = x;
        while (q0 < q1) {
            int u = que[q0++];
            for (int i = 0; i < n_gens; ++i) {
                Perm t1, v;
                perm_mul(&t1, &ginvp[i], &G->elems[u], d);
                perm_mul(&v, &t1, &gperms[i], d);
                int vid = grp_find(G, &v);
                if (!vis[vid]) { vis[vid] = 1; que[q1++] = vid; }
            }
        }
        cls_rep[n_cls] = x;
        cls_sz[n_cls] = q1;
        n_cls++;
    }
    free(vis); free(que);

    int is_simple = verify_simple_c(G, n_cls, cls_rep, gens_id, n_gens);

    typedef struct { int g1, g2; } OrbPair;
    int cap_orbs = n * 4 + 2048;
    OrbPair *orbs = (OrbPair *)malloc(sizeof(OrbPair) * (size_t)cap_orbs);
    int *inv_id = (int *)malloc(sizeof(int) * (size_t)n);
    uint8_t *seen2 = (uint8_t *)malloc((size_t)n);
    int *cent = (int *)malloc(sizeof(int) * (size_t)n);
    int *cent_inv = (int *)malloc(sizeof(int) * (size_t)n);
    int32_t *rmul_rep = (int32_t *)malloc(sizeof(int32_t) * (size_t)n);
    CandPair *cands = (CandPair *)malloc(sizeof(CandPair) * (size_t)n);
    uint8_t *cand_ok = (uint8_t *)malloc((size_t)n);
    if (!orbs || !inv_id || !seen2 || !cent || !cent_inv || !rmul_rep || !cands || !cand_ok) {
        free(orbs); free(inv_id); free(seen2); free(cent); free(cent_inv);
        free(rmul_rep); free(cands); free(cand_ok);
        free(cls_rep); free(cls_sz); free(G);
        return -1;
    }
    for (int i = 0; i < n; ++i) inv_id[i] = grp_inv_id(G, i);
    int n_orbs = 0;
    int64_t total_gen_pairs = 0;
    int alloc_err = 0;

    for (int ci = 0; ci < n_cls && !alloc_err; ++ci) {
        int rep = cls_rep[ci];
        if (rep == 0) continue;
        int ncent = 0;
        for (int h = 0; h < n; ++h) {
            Perm a, b;
            perm_mul(&a, &G->elems[h], &G->elems[rep], d);
            perm_mul(&b, &G->elems[rep], &G->elems[h], d);
            if (perm_eq(&a, &b, d)) { cent[ncent] = h; cent_inv[ncent] = inv_id[h]; ncent++; }
        }
        for (int u = 0; u < n; ++u) rmul_rep[u] = (int32_t)grp_mul_id(G, u, rep);
        memset(seen2, 0, (size_t)n);
        int n_cands = 0;
        for (int g2 = 1; g2 < n; ++g2) {
            if (g2 == rep || seen2[g2]) continue;
            int orb_sz = 0;
            for (int k = 0; k < ncent; ++k) {
                Perm t1, v;
                perm_mul(&t1, &G->elems[cent_inv[k]], &G->elems[g2], d);
                perm_mul(&v, &t1, &G->elems[cent[k]], d);
                int vid = grp_find(G, &v);
                if (!seen2[vid]) { seen2[vid] = 1; orb_sz++; }
            }
            cands[n_cands].g2 = g2;
            cands[n_cands].orb_sz = orb_sz;
            n_cands++;
        }
        int kc;
        #pragma omp parallel
        {
            uint8_t *sub = (uint8_t *)malloc((size_t)n);
            int *sq = (int *)malloc(sizeof(int) * (size_t)n);
            if (!sub || !sq) {
                #pragma omp critical
                { alloc_err = 1; }
            }
            #pragma omp for schedule(dynamic, 16)
            for (kc = 0; kc < n_cands; ++kc) {
                if (!sub || !sq) { cand_ok[kc] = 0; continue; }
                int g2 = cands[kc].g2;
                memset(sub, 0, (size_t)n);
                int q0 = 0, q1 = 0;
                sub[0] = 1; sq[q1++] = 0;
                while (q0 < q1 && q1 < n) {
                    int u = sq[q0++];
                    int v1 = rmul_rep[u]; if (!sub[v1]) { sub[v1] = 1; sq[q1++] = v1; }
                    int v2 = grp_mul_id(G, u, g2); if (!sub[v2]) { sub[v2] = 1; sq[q1++] = v2; }
                }
                cand_ok[kc] = (q1 == n) ? 1 : 0;
            }
            free(sub);
            free(sq);
        }
        if (alloc_err) {
            free(orbs); free(inv_id); free(seen2); free(cent); free(cent_inv);
            free(rmul_rep); free(cands); free(cand_ok);
            free(cls_rep); free(cls_sz); free(G);
            return -1;
        }
        for (int k = 0; k < n_cands; ++k) {
            if (cand_ok[k]) {
                if (n_orbs >= cap_orbs) {
                    free(orbs); free(inv_id); free(seen2); free(cent); free(cent_inv);
                    free(rmul_rep); free(cands); free(cand_ok);
                    free(cls_rep); free(cls_sz); free(G);
                    return -3;
                }
                orbs[n_orbs].g1 = rep;
                orbs[n_orbs].g2 = cands[k].g2;
                total_gen_pairs += (int64_t)cls_sz[ci] * cands[k].orb_sz;
                n_orbs++;
            }
        }
    }
    free(seen2); free(cent); free(cent_inv); free(rmul_rep); free(cands); free(cand_ok);

    int64_t s4 = 0, s8 = 0, s16 = 0, s32 = 0, s64 = 0, miss = 0;
    int oi;
    #pragma omp parallel for schedule(dynamic, 8) reduction(+:s4,s8,s16,s32,s64,miss)
    for (oi = 0; oi < n_orbs; ++oi) {
        int g1 = orbs[oi].g1, g2 = orbs[oi].g2;
        int g1i = inv_id[g1], g2i = inv_id[g2];
        int32_t *m1 = (int32_t *)malloc(sizeof(int32_t) * (size_t)n);
        int32_t *m2 = (int32_t *)malloc(sizeof(int32_t) * (size_t)n);
        int32_t *m1i = (int32_t *)malloc(sizeof(int32_t) * (size_t)n);
        int32_t *m2i = (int32_t *)malloc(sizeof(int32_t) * (size_t)n);
        if (!m1 || !m2 || !m1i || !m2i) {
            free(m1); free(m2); free(m1i); free(m2i);
            miss++;
            continue;
        }
        for (int u = 0; u < n; ++u) {
            m1[u] = (int32_t)grp_mul_id(G, u, g1);
            m2[u] = (int32_t)grp_mul_id(G, u, g2);
            m1i[u] = (int32_t)grp_mul_id(G, u, g1i);
            m2i[u] = (int32_t)grp_mul_id(G, u, g2i);
        }
        uint64_t seed = (uint64_t)(oi + 1) * 0x9e3779b97f4a7c15ULL;
        int hit = 0;
        if (!hit && find_theta_L(G, m1, m2, m1i, m2i, g1, g2, g1i, g2i, 4, 30, seed)) { s4++; hit = 1; }
        if (!hit && find_theta_L(G, m1, m2, m1i, m2i, g1, g2, g1i, g2i, 8, 250, seed + 1)) { s8++; hit = 1; }
        if (!hit && find_theta_L(G, m1, m2, m1i, m2i, g1, g2, g1i, g2i, 16, 2500, seed + 2)) { s16++; hit = 1; }
        if (!hit && find_theta_L(G, m1, m2, m1i, m2i, g1, g2, g1i, g2i, 32, 20000, seed + 3)) { s32++; hit = 1; }
        for (int rt = 0; rt < 32 && !hit; ++rt) {
            if (find_theta_L(G, m1, m2, m1i, m2i, g1, g2, g1i, g2i, 64, 40000, seed + 4 + (uint64_t)rt * 1315423911ULL)) {
                s64++; hit = 1;
            }
        }
        if (!hit) {
            if (find_theta_L(G, m1, m2, m1i, m2i, g1, g2, g1i, g2i, 64, 150000, seed + 999)) {
                s64++; hit = 1;
            }
        }
        if (!hit) miss++;
        free(m1); free(m2); free(m1i); free(m2i);
    }

    out->order = n;
    out->n_classes = n_cls;
    out->is_simple = is_simple;
    out->n_gen_q_orbits = n_orbs;
    out->n_gen_total_pairs = total_gen_pairs;
    out->solved_4 = s4;
    out->solved_8 = s8;
    out->solved_16 = s16;
    out->solved_32 = s32;
    out->solved_64 = s64;
    out->missed = miss;

    free(orbs); free(inv_id); free(cls_rep); free(cls_sz); free(G);
    return 0;
}
