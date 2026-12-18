/* Simulated annealing that tries to REFUTE Conjecture B' (docs/proofs.md 4.2):
     for every graph with (D1,D2) not in {(1,1),(2,2)}, some valid top pair has E[LB*] >= 3/4 (D1+D2).
   The local configuration is fixed: x = 0 with in-degree D1, y = 1 with in-degree D2, k shared
   in-neighbours, [y->x] = yx, [x->y] = xy. Every other arc may change, subject to each outsider
   keeping in-degree <= D2, so (D1, D2) stays fixed. The objective, max over valid pairs of
   E[LB*]/(D1+D2), is evaluated exactly over all N! orders (integers).
   usage: ./lbanneal N D1 D2 yx xy k iters restarts seed        (N <= 8 fast, N = 9 slow)
   Seeded: ./lbanneal N D1 D2 - - - iters restarts seed "u>v u>v ..."  starts every restart from the
   given graph (on N vertices, isolated agents allowed). Its first top pair (x,y) keeps its in-arcs;
   every other agent's in-arcs may change. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define MAXN 9
static int perms[362880][MAXN], NP = 0, N;
static void gen(int *a, int k) { if (k == N) { memcpy(perms[NP++], a, sizeof(int) * N); return; }
  for (int i = k; i < N; i++) { int t = a[k]; a[k] = a[i]; a[i] = t; gen(a, k + 1); t = a[k]; a[k] = a[i]; a[i] = t; } }
static int extract(const int *o, const unsigned *inm) { int w = o[0], d = 0; unsigned pre = 1u << o[0];
  for (int j = 1; j < N; j++) { int i = o[j]; if (__builtin_popcount(inm[i] & pre & ~(1u << w)) >= d) { w = i; d = __builtin_popcount(inm[i] & pre); } pre |= 1u << i; } return w; }
static int adm(int lx, int ly, int z) { int m = lx > ly ? lx : ly; if (z > m) m = z; return (lx == m) | ((ly == m) << 1) | ((z == m) << 2); }
static int lbstar(int D1, int D2, int Lx, int Ly, int ZL, int ZR) {
  int a = adm(Lx, Ly, ZL), b = adm(D1 - Lx, D2 - Ly, ZR), best = 1 << 30, vf[3] = {D1, D2, ZL}, vr[3] = {D1, D2, ZR};
  for (int f = 0; f < 3; f++) if (a >> f & 1) for (int r = 0; r < 3; r++) if (b >> r & 1) {
    int v = (f == r && f < 2) ? vf[f] : vf[f] + vr[r]; if (v < best) best = v; }
  return best; }
static int FX = 0, FY = 1; static int gD1, gD2; static double gbid; static int TD1, TD2;
static double eval(const unsigned *inm) {
  int deg[MAXN], D1 = 0, D2 = 0;
  for (int v = 0; v < N; v++) { deg[v] = __builtin_popcount(inm[v]); if (deg[v] > D1) { D2 = D1; D1 = deg[v]; } else if (deg[v] > D2) D2 = deg[v]; }
  gD1 = D1; gD2 = D2;
  if (D1 != TD1 || D2 != TD2) return 9;
  int px[128], py[128], np = 0;
  for (int x = 0; x < N; x++) if (deg[x] == D1) for (int y = 0; y < N; y++) if (y != x && deg[y] == D2) { px[np] = x; py[np] = y; np++; }
  long S[128] = {0}, SV = 0;
  for (int q = 0; q < NP; q++) {
    int *o = perms[q], pos[MAXN], L[MAXN], rv[MAXN]; unsigned before = 0, bef[MAXN];
    for (int t = 0; t < N; t++) { pos[o[t]] = t; rv[t] = o[N - 1 - t]; bef[o[t]] = before; before |= 1u << o[t]; }
    for (int v = 0; v < N; v++) L[v] = __builtin_popcount(inm[v] & bef[v]);
    int f = extract(o, inm), r = extract(rv, inm); int V = deg[f] + (r != f ? deg[r] : 0); SV += V;
    for (int k = 0; k < np; k++) { int x = px[k], y = py[k], ZL = 0, ZR = 0;
      for (int z = 0; z < N; z++) if (z != x && z != y) { if (L[z] > ZL) ZL = L[z]; if (deg[z] - L[z] > ZR) ZR = deg[z] - L[z]; }
      int b = lbstar(D1, D2, L[x], L[y], ZL, ZR); if (V < b) { fprintf(stderr, "invalid bound\n"); exit(2); } S[k] += b; }
  }
  long best = 0; for (int k = 0; k < np; k++) if (S[k] > best) best = S[k];
  gbid = (double)SV / NP / (D1 + D2);
  return (double)best / NP / (D1 + D2);
}
static unsigned long long rs; static double rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (rs >> 11) * (1.0 / 9007199254740992.0); }
int main(int argc, char **argv) {
  if (argc < 10) { fprintf(stderr, "usage: ./lbanneal N D1 D2 yx xy k iters restarts seed [\"u>v ...\"]\n"); return 1; }
  N = atoi(argv[1]); TD1 = atoi(argv[2]); TD2 = atoi(argv[3]);
  if (N < 3 || N > MAXN) { fprintf(stderr, "need 3 <= N <= %d\n", MAXN); return 1; }
  int seeded = argc > 10, yx = seeded ? 0 : atoi(argv[4]), xy = seeded ? 0 : atoi(argv[5]), k = seeded ? 0 : atoi(argv[6]);
  unsigned seed[MAXN] = {0};
  long iters = atol(argv[7]); int restarts = atoi(argv[8]); rs = 88172645463325252ull ^ (unsigned long long)atoll(argv[9]) * 2654435761ull;
  int a[MAXN]; for (int i = 0; i < N; i++) a[i] = i; gen(a, 0);
  unsigned X = 0, Y = 0; int nxt = 2;
  if (yx) X |= 1u << 1; if (xy) Y |= 1u << 0;
  for (int i = 0; i < k; i++) { X |= 1u << nxt; Y |= 1u << nxt; nxt++; }
  for (int i = 0; i < TD1 - yx - k; i++) X |= 1u << nxt++;
  for (int i = 0; i < TD2 - xy - k; i++) Y |= 1u << nxt++;
  if (!seeded && nxt > N) { printf("N too small (need %d)\n", nxt); return 1; }
  if (seeded) {
    for (char *p = argv[10]; *p; ) { int u, v, c; if (sscanf(p, " %d>%d%n", &u, &v, &c) != 2) break; p += c;
      if (u < 0 || v < 0 || u >= N || v >= N || u == v) { fprintf(stderr, "bad arc\n"); return 1; } seed[v] |= 1u << u; }
    int d[MAXN]; for (int v = 0; v < N; v++) d[v] = __builtin_popcount(seed[v]);
    FX = -1; for (int x = 0; x < N && FX < 0; x++) if (d[x] == TD1) for (int y = 0; y < N; y++) if (y != x && d[y] == TD2) { FX = x; FY = y; break; }
    if (FX < 0 || eval(seed) > 1) { fprintf(stderr, "seed graph does not have (D1,D2)=(%d,%d)\n", TD1, TD2); return 1; }
    printf("seed (x,y)=(%d,%d) value %.6f\n", FX, FY, eval(seed));
  }
  double rec = seeded ? eval(seed) : 9;
  for (int rr = 0; rr < restarts; rr++) {
    unsigned inm[MAXN] = {0}; inm[0] = X; inm[1] = Y;
    double dens = 0.05 + 0.3 * rnd();
    if (seeded) memcpy(inm, seed, sizeof seed);
    else for (int v = 2; v < N; v++) for (int u = 0; u < N; u++) if (u != v && rnd() < dens && __builtin_popcount(inm[v]) < TD2) inm[v] |= 1u << u;
    double cur = eval(inm), temp = 0.01;
    for (long it = 0; it < iters; it++) {
      int u = (int)(rnd() * N), v = (int)(rnd() * N); if (u == v || v == FX || v == FY) continue;
      inm[v] ^= 1u << u;
      if (__builtin_popcount(inm[v]) > TD2) { inm[v] ^= 1u << u; continue; }
      double nv = eval(inm);
      if (nv < rec) { rec = nv; printf("record %.6f (D1,D2)=(%d,%d) bidir=%.4f arcs:", nv, gD1, gD2, gbid);
        for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) if (inm[y] >> x & 1) printf(" %d>%d", x, y); printf("\n"); fflush(stdout); }
      if (nv <= cur || rnd() < exp((cur - nv) / temp)) cur = nv; else inm[v] ^= 1u << u;
      temp *= 0.999; if (temp < 1e-5) temp = 0.01;
    }
  }
  if (seeded) printf("FINAL (%d,%d) seeded N=%d: min E[LB*]/(D1+D2) = %.6f  (B' %s)\n", TD1, TD2, N, rec, rec < 0.75 ? "REFUTED" : "survives");
  else printf("FINAL (%d,%d) config (%d,%d,%d) N=%d: min E[LB*]/(D1+D2) = %.6f  (B' %s)\n", TD1, TD2, yx, xy, k, N, rec, rec < 0.75 ? "REFUTED" : "survives");
  return 0;
}
