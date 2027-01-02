//! Port of `scripts/cuberev-observation/exact_changing_errors/exhaustive_switch_codes.cpp`.
//! Every adversarial reply sequence against the switched policy on small
//! explicit codes, with latched S1/S2 finishes. `argv[1]` selects
//! `reevaluate`, `distance2` or `shorttail`.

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
    k: i32,
    short_tail: bool,
    latched: bool,
    code: Vec<Vec<i32>>,
    memo: HashMap<Vec<i32>, i32>,
    nodes: i64,
    sw: i64,
    bad: bool,
    tau_max: i32,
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

/// Smallest `t = n - best` such that `best` mask contains all but at most one
/// support; `u` is the first (lowest) maximal mask of that size.
fn tau(n: usize, sup: &[u32], u_out: &mut u32) -> i32 {
    let mut best = -1i32;
    let mut best_u = 0u32;
    for u in 0..(1u32 << n) {
        let mut c = 0;
        for &s in sup {
            if s & !u == 0 {
                c += 1;
            }
        }
        let pc = u.count_ones() as i32;
        if c <= 1 && pc > best {
            best = pc;
            best_u = u;
        }
    }
    *u_out = best_u;
    n as i32 - best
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

    /// Zero-residual closing tail: read outside `u`; truthful replies, every
    /// live word tried as the truth. Returns the number of tail reads.
    fn zero_tail(&mut self, s: &State, al: &[usize]) -> i32 {
        let mut sup = Vec::new();
        for &i in al {
            let mut m = 0u32;
            for j in 0..self.n {
                if self.code[i][j] != s.w[j] {
                    m |= 1 << j;
                }
            }
            if m.count_ones() != 2 {
                self.bad = true;
            }
            sup.push(m);
        }
        let mut u = 0u32;
        let mut t = tau(self.n, &sup, &mut u);
        if self.short_tail && t > 0 {
            for j in 0..self.n {
                if (u >> j) & 1 == 0 {
                    u |= 1 << j;
                    t -= 1;
                    break;
                }
            }
        }
        for a in 0..al.len() {
            let mut l: Vec<usize> = al.to_vec();
            let mut j = 0;
            while j < self.n && l.len() > 1 {
                if (u >> j) & 1 == 0 {
                    l = l
                        .into_iter()
                        .filter(|&i| self.code[i][j] == self.code[al[a]][j])
                        .collect();
                }
                j += 1;
            }
            if l.len() != 1 {
                self.bad = true;
            }
        }
        self.tau_max = self.tau_max.max(t);
        t
    }

    /// `phase`: -2 margin rule, -1 latched S1 finish, >= 0 latched S2 finish
    /// at coordinate `phase`.
    fn go(&mut self, s: &mut State, phase: i32) -> i32 {
        let mut phase = phase;
        let mut key = Vec::with_capacity(1 + self.n * (self.q + 1));
        key.push(phase);
        for i in 0..self.n {
            key.extend_from_slice(&s.c[i]);
            key.push(s.w[i]);
        }
        if let Some(&cached) = self.memo.get(&key) {
            return cached;
        }
        self.nodes += 1;

        let mut al = Vec::new();
        for j in 0..self.code.len() {
            if self.err(s, &self.code[j]) <= self.e {
                al.push(j);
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

        if phase >= 0 {
            qy = phase as usize;
        } else if phase == -1 {
            for i in 0..self.n {
                if self.code[al[0]][i] != self.code[al[1]][i] {
                    qy = i;
                    break;
                }
            }
        } else if near && m[0].0 + m[1].0 + m[2].0 > r {
            if self.latched {
                phase = -1;
            }
            for i in 0..self.n {
                if self.code[al[0]][i] != self.code[al[1]][i] {
                    qy = i;
                    break;
                }
            }
        } else if m[1].0 + m[2].0 > r {
            if self.latched {
                phase = qy as i32;
