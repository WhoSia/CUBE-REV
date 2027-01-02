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
