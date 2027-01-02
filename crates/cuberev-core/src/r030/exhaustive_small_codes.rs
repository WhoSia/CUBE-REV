//! Port of `scripts/cuberev-observation/dynamic_error_margin/exhaustive_small_codes.cpp`.
//! Exhaustive adversary against the common-coordinate (S2) policy on small
//! explicit codes. Any argument switches to the minimum-distance-2 control.

use super::frame_rng::Mt19937;
use std::collections::{BTreeSet, HashMap};

struct State {
    c: Vec<Vec<i32>>,
    w: Vec<i32>,
}

struct Search {
    n: usize,
    q: usize,
    e: i32,
    code: Vec<Vec<i32>>,
    memo: HashMap<Vec<i32>, i32>,
    nodes: i64,
    bad: bool,
    lam_seen: i32,
}

fn dist(a: &[i32], b: &[i32]) -> i32 {
    a.iter().zip(b).filter(|(x, y)| x != y).count() as i32
}

fn word(v: usize, n: usize, q: usize) -> Vec<i32> {
    let mut x = vec![0i32; n];
    let mut u = v;
    for xi in x.iter_mut() {
        *xi = (u % q) as i32;
        u /= q;
    }
    x
}

impl Search {
    fn err(&self, s: &State, x: &[i32]) -> i32 {
        let mut r = 0;
        for i in 0..self.n {
            for a in 0..self.q {
                if a as i32 != x[i] {
                    r += s.c[i][a];
                }
            }
        }
        r
    }

    /// Worst remaining reads from state `s`; `-1000000` marks a dead branch.
    fn go(&mut self, s: &mut State) -> i32 {
        let mut key = Vec::with_capacity(self.n * (self.q + 1));
        for i in 0..self.n {
            key.extend_from_slice(&s.c[i]);
            key.push(s.w[i]);
        }
        if let Some(&cached) = self.memo.get(&key) {
            return cached;
        }
        self.nodes += 1;

        let mut al = Vec::new();
        for k in 0..self.code.len() {
            if self.err(s, &self.code[k]) <= self.e {
                al.push(k);
            }
        }
        if al.is_empty() {
            self.memo.insert(key, -1_000_000);
            return -1_000_000;
        }
        if al.len() == 1 {
            self.memo.insert(key, 0);
            return 0;
        }

        let mut m = Vec::with_capacity(self.n);
        let mut b_sum = 0i32;
        for i in 0..self.n {
            let mut t = 0;
            let a = s.c[i][s.w[i] as usize];
            let mut o = 0;
            for b in 0..self.q {
                t += s.c[i][b];
                if b as i32 != s.w[i] {
                    o = o.max(s.c[i][b]);
                }
            }
            b_sum += t - a;
            m.push((a - o, i as i32));
        }
        m.sort_unstable();
        let r = self.e - b_sum;
        let near = self.code.iter().any(|x| dist(x, &s.w) <= 1);
        let mut qy = m[0].1 as usize;

        if near && m[0].0 + m[1].0 + m[2].0 > r {
            let mut cnt = 0;
            for &k in &al {
                let d = dist(&self.code[k], &s.w);
                if d > 2 {
                    self.bad = true;
                }
                if d == 2 {
                    cnt += 1;
                }
            }
            self.lam_seen = self.lam_seen.max(cnt);
            for i in 0..self.n {
                if self.code[al[0]][i] != self.code[al[1]][i] {
                    qy = i;
                    break;
                }
            }
        } else if m[1].0 + m[2].0 > r {
            let mut z = BTreeSet::new();
            for &k in &al {
                if dist(&self.code[k], &s.w) != 2
                    || self.code[k][qy] == s.w[qy]
                    || !z.insert(self.code[k][qy])
                {
                    self.bad = true;
                }
            }
        }

        let mut best = -1_000_000;
        let keep = s.w[qy];
        for a in 0..self.q {
            s.c[qy][a] += 1;
            if s.c[qy][a] > s.c[qy][s.w[qy] as usize] {
                s.w[qy] = a as i32;
            }
            let v = self.go(s);
            s.c[qy][a] -= 1;
            s.w[qy] = keep;
            if v > -900_000 {
                best = best.max(v + 1);
            }
        }
        self.memo.insert(key, best);
        best
    }
}

/// Stdout of the reference program and its exit code.
pub fn run(arg: Option<&str>) -> (String, i32) {
    let dmin = if arg.is_some() { 2 } else { 3 };
    let mut g = Mt19937::new(20_261_223);
    let mut out = String::new();
    let mut tests = 0;
    let configs: [[usize; 3]; 7] = [
        [6, 2, 4],
        [6, 2, 5],
        [7, 2, 4],
        [6, 3, 3],
        [7, 3, 2],
        [6, 3, 4],
        [8, 2, 3],
    ];
    for cfg in configs {
        for t in 0..6 {
            let (n, q, e) = (cfg[0], cfg[1], cfg[2] as i32);
            let big_n = q.pow(n as u32);
            let mut order: Vec<usize> = (0..big_n).collect();
