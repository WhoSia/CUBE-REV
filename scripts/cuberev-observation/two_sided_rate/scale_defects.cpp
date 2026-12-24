// Exact unit-cost elimination games: does 2 D(r) - D(2r) grow with the size of r?
// usage: scale_defects M R games maxhit seed. Compares its extremes over r <= R/2, R/4, ... (r > 0).
#include <algorithm>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using V = vector<int>;
int main(int, char** v) {
  int M = atoi(v[1]), R = atoi(v[2]), N = atoi(v[3]), U = atoi(v[4]);
  mt19937 g(atoi(v[5]));
  vector<long> p(M + 1, 1);
  for (int i = 0; i < M; i++) p[i + 1] = p[i] * (R + 1);
  int grew = 0, lo = 0, hi = 0;
  for (int done = 0; done < N;) {
    V f(M);
    for (int& x : f) x = g() % M;
    vector<vector<V>> q(2 + g() % 4);
    for (auto& a : q) {
      a.resize(2 + g() % 2);
      for (auto& u : a) { u.resize(M); for (int& x : u) x = (g() % 2) ? 0 : 1 + g() % U; }
    }
    auto open = [&](int m) {
      int x = -1;
      for (int i = 0; i < M; i++) if (m >> i & 1) { if (x < 0) x = f[i]; else if (x != f[i]) return true; }
      return false;
    };
    bool ok = open((1 << M) - 1);
    for (int m = 1; m < 1 << M && ok; m++) if (open(m)) {
      bool some = false;
      for (auto& a : q) {
        bool all = true;
        for (auto& u : a) { bool h = false; for (int i = 0; i < M; i++) h |= (m >> i & 1) && u[i]; all &= h; }
        some |= all;
      }
      ok = some;
    }
    if (!ok) continue;
    done++;
    vector<int> D(p[M], 0);
    V r(M);
    for (long z = 0; z < p[M]; z++) {
      int m = 0;
      for (int i = 0; i < M; i++) { r[i] = z / p[i] % (R + 1); if (r[i]) m |= 1 << i; }
      if (!open(m)) continue;
      int best = 1 << 29;
      for (auto& a : q) {
        int w = 0;
        for (auto& u : a) {
          long y = z;
          for (int i = 0; i < M; i++) y -= min(r[i], u[i]) * p[i];
          w = max(w, y == z ? 1 << 29 : 1 + D[y]);
        }
        best = min(best, w);
      }
      D[z] = best;
    }
    V mx, mn;
    for (int S = R / 2; S >= 4; S /= 2) {
      int a = -(1 << 29), b = 1 << 29;
      for (long z = 0; z < p[M]; z++) {
        long y = 0; bool in = true;
        for (int i = 0; i < M && in; i++) { int x = z / p[i] % (R + 1); in = x && x <= S; y += 2L * x * p[i]; }
        if (in) { int d = 2 * D[z] - D[y]; a = max(a, d); b = min(b, d); }
      }
      mx.push_back(a); mn.push_back(b);
    }
    grew += mx[0] > mx.back() || mn[0] < mn.back();
    lo = min(lo, mn[0]); hi = max(hi, mx[0]);
  }
  cout << "M " << M << " R " << R << " maxhit " << U << " games " << N << ": 2D(r)-D(2r) in [" << lo << "," << hi
       << "], games whose extremes grow with the range of r, up to " << R / 2 << ": " << grew << endl;
}
