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
