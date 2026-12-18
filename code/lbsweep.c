/* Exact sweep of the local bound LB* (docs/proofs.md 4.1) over digraph classes from nauty.

     nauty-geng -q N | nauty-directg -q -T | ./lbsweep [list] [open]

   For every class with an arc and every valid top pair (x, y) (delta_x = D1, delta_y = D2,
   x != y), it computes exactly, over all N! orders:
     S_LB*(x,y) = sum over orders of LB*(L_x, L_y, Z_L, Z_R),  Z = max over the outsiders
     S_V        = sum over orders of V (bidir's selected in-degree)
   It asserts V >= LB* on every order. Per (D1, D2) it prints the minimum over classes of
   max_pairs E[LB*]/(D1+D2), the same for bidir, and the number of non-star classes with
   max_pairs E[LB*] < 3/4 (D1+D2). With "list", it also prints those classes.
   With "open", it skips every class whose (D1, D2) is (1,1), (2,2), or proven by Theorem 4
   (D1 >= t(D2), docs/proofs.md); this is the range of the candidate statement C1.
   N <= 8. Integer arithmetic only; ratios are compared exactly by cross-multiplication. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 8
static int perms[40320][MAXN], NP = 0, N = 0;
static void gen(int *a, int k) {
  if (k == N) { memcpy(perms[NP++], a, sizeof(int) * N); return; }
  for (int i = k; i < N; i++) { int t = a[k]; a[k] = a[i]; a[i] = t; gen(a, k + 1); t = a[k]; a[k] = a[i]; a[i] = t; }
}
static int extract(const int *o, const unsigned *inm) {      /* BFK Algorithm 2 */
  int w = o[0], d = 0; unsigned pre = 1u << o[0];
  for (int j = 1; j < N; j++) {
    int i = o[j];
    if (__builtin_popcount(inm[i] & pre & ~(1u << w)) >= d) { w = i; d = __builtin_popcount(inm[i] & pre); }
    pre |= 1u << i;
  }
  return w;
}
/* admissible winners in one direction: bit 0 = x, bit 1 = y, bit 2 = outsider */
static int adm(int lx, int ly, int z) {
  int m = lx > ly ? lx : ly; if (z > m) m = z;
  return (lx == m) | ((ly == m) << 1) | ((z == m) << 2);
}
static int lbstar(int D1, int D2, int Lx, int Ly, int ZL, int ZR) {
  int a = adm(Lx, Ly, ZL), b = adm(D1 - Lx, D2 - Ly, ZR), best = 1 << 30;
  int vf[3] = {D1, D2, ZL}, vr[3] = {D1, D2, ZR};
  for (int f = 0; f < 3; f++) if (a >> f & 1)
    for (int r = 0; r < 3; r++) if (b >> r & 1) {
      int v = (f == r && f < 2) ? vf[f] : vf[f] + vr[r];
      if (v < best) best = v;
    }
  return best;
}
#define MD 8
int main(int argc, char **argv) {
  int list = 0, open = 0;
  for (int a = 1; a < argc; a++) { if (!strcmp(argv[a], "list")) list = 1; if (!strcmp(argv[a], "open")) open = 1; }
  static const int T[13] = {0, 2, 4, 6, 8, 9, 11, 13, 14, 16, 18, 19, 21};
  char line[4096]; int first = 1;
  long cnt[MD][MD] = {{0}}, low[MD][MD] = {{0}};
  long bnum[MD][MD], bden[MD][MD], vnum[MD][MD], vden[MD][MD];   /* min ratios as fractions */
  for (int i = 0; i < MD; i++) for (int j = 0; j < MD; j++) { bden[i][j] = vden[i][j] = 0; }
  long classes = 0;
  while (fgets(line, sizeof line, stdin)) {
    int n, m, off; char *p = line;
    if (sscanf(p, "%d %d%n", &n, &m, &off) < 2) continue;
    p += off;
    if (first) { N = n; int a[MAXN]; for (int i = 0; i < N; i++) a[i] = i; gen(a, 0); first = 0; }
    unsigned inm[MAXN] = {0}; int deg[MAXN], E[64][2];
    for (int e = 0; e < m; e++) { int u, v; sscanf(p, "%d %d%n", &u, &v, &off); p += off; inm[v] |= 1u << u; E[e][0] = u; E[e][1] = v; }
    int D1 = 0, D2 = 0;
    for (int v = 0; v < N; v++) { deg[v] = __builtin_popcount(inm[v]); if (deg[v] > D1) { D2 = D1; D1 = deg[v]; } else if (deg[v] > D2) D2 = deg[v]; }
    if (D1 + D2 == 0) continue;
    if (open && (D2 > 12 || D1 >= T[D2] || (D1 == 1 && D2 == 1) || (D1 == 2 && D2 == 2))) continue;
    classes++;
    int px[64], py[64], npair = 0;
    for (int x = 0; x < N; x++) if (deg[x] == D1) for (int y = 0; y < N; y++) if (y != x && deg[y] == D2) { px[npair] = x; py[npair] = y; npair++; }
    long S[64] = {0}, SV = 0;
    for (int q = 0; q < NP; q++) {
      int *o = perms[q], pos[MAXN], L[MAXN], rv[MAXN];
      for (int t = 0; t < N; t++) { pos[o[t]] = t; rv[t] = o[N - 1 - t]; }
      for (int v = 0; v < N; v++) { unsigned before = 0; for (int t = 0; t < pos[v]; t++) before |= 1u << o[t]; L[v] = __builtin_popcount(inm[v] & before); }
      int f = extract(o, inm), r = extract(rv, inm);
      int V = deg[f] + (r != f ? deg[r] : 0); SV += V;
      for (int k = 0; k < npair; k++) {
        int x = px[k], y = py[k], ZL = 0, ZR = 0;
        for (int z = 0; z < N; z++) if (z != x && z != y) { if (L[z] > ZL) ZL = L[z]; if (deg[z] - L[z] > ZR) ZR = deg[z] - L[z]; }
        int b = lbstar(D1, D2, L[x], L[y], ZL, ZR);
        if (V < b) { fprintf(stderr, "V < LB* : bound invalid\n"); return 2; }
        S[k] += b;
      }
    }
    long best = 0; for (int k = 0; k < npair; k++) if (S[k] > best) best = S[k];
    long den = (long)NP * (D1 + D2);
    cnt[D1][D2]++;
    if (bden[D1][D2] == 0 || best * bden[D1][D2] < bnum[D1][D2] * den) { bnum[D1][D2] = best; bden[D1][D2] = den; }
    if (vden[D1][D2] == 0 || SV * vden[D1][D2] < vnum[D1][D2] * den) { vnum[D1][D2] = SV; vden[D1][D2] = den; }
    int star = (m == 2 && E[0][0] == E[1][0]);
    if (!star && 4 * best < 3 * den) {
      low[D1][D2]++;
      if (list) {
        printf("LOW (D1,D2)=(%d,%d) E[LB*]/(D1+D2)=%.4f bidir=%.4f arcs:", D1, D2, (double)best / den, (double)SV / den);
        for (int e = 0; e < m; e++) printf(" %d>%d", E[e][0], E[e][1]);
        printf("\n");
      }
    }
  }
  printf("n=%d classes %s: %ld\n", N, open ? "in the open range of C1" : "with an arc", classes);
  printf("(D1,D2)  classes  min max_pairs E[LB*]/(D1+D2)  min bidir ratio  non-star classes with E[LB*] < 3/4\n");
  for (int i = 1; i < MD; i++) for (int j = 1; j <= i; j++) if (cnt[i][j])
    printf("(%d,%d)  %8ld  %.4f (%ld/%ld)  %.4f  %ld\n", i, j, cnt[i][j], (double)bnum[i][j] / bden[i][j], bnum[i][j], bden[i][j],
           (double)vnum[i][j] / vden[i][j], low[i][j]);
  return 0;
}
