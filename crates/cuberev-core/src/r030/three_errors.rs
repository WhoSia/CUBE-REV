//! Port of `scripts/cuberev-observation/exact_changing_errors/three_errors.cpp`.
//! Three changing errors: exhaustive adversary against the two-scan policy
//! (bound 2N) on small codes, plus the same policy on the 24-frame cube code
//! against random and targeted adversaries (bound 48).

use super::cube_adversary::{h as hd_w, near, Ctx};
use super::frame_rng::Mt19937;
use std::collections::BTreeSet;

/// Live word, errors left.
#[derive(Clone)]
struct L {
    x: Vec<i32>,
    r: i32,
}

fn hd(a: &[i32], b: &[i32]) -> i32 {
    (0..a.len()).filter(|&i| a[i] != b[i]).count() as i32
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

fn upd(l: &[L], i: usize, a: i32) -> Vec<L> {
    let mut o = Vec::new();
    for y in l {
        let r = y.r - i32::from(y.x[i] != a);
        if r >= 0 {
            o.push(L { x: y.x.clone(), r });
        }
    }
    o
}

enum Reply {
    None,
    Cube { wv: Vec<i32>, m: i32 },
}

struct Game {
    n: usize,
    reply: Reply,
}

impl Game {
    /// `-1`: a symbol shown by no live word. A set reply returns one symbol.
    fn opts(&mut self, g2: &mut Mt19937, l: &[L], i: usize) -> Vec<i32> {
        if let Reply::Cube { wv, m } = &self.reply {
            if *m < 4 {
                for y in l {
                    if y.x[i] == wv[i] {
                        return vec![wv[i]];
                    }
                }
            }
            let k = (g2.next_u32() as usize) % l.len();
            return vec![l[k].x[i]];
        }
        let mut s = BTreeSet::new();
        for y in l {
            s.insert(y.x[i]);
        }
        for y in l {
            if y.r > 0 {
                s.insert(-1);
                break;
            }
        }
        s.into_iter().collect()
    }

    fn duel(&mut self, g2: &mut Mt19937, l: &[L]) -> i32 {
        if l.len() <= 1 {
            return 0;
        }
        let mut i = 0usize;
        while l[0].x[i] == l[1].x[i] {
