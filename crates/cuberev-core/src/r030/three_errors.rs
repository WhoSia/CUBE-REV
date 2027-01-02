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
            i += 1;
        }
        let mut b = 0;
        for a in self.opts(g2, l, i) {
            let o = upd(l, i, a);
            if o.is_empty() {
                continue;
            }
            b = b.max(1 + self.duel(g2, &o));
        }
        b
    }

    fn scan(&mut self, g2: &mut Mt19937, l: &[L], mut c: Vec<i32>) -> i32 {
        if l.len() <= 1 {
            return 0;
        }
        if c.is_empty() {
            print!("scan left {}\n", l.len());
            std::process::exit(1);
        }
        let i = c.pop().unwrap() as usize;
        let mut b = 0;
        for a in self.opts(g2, l, i) {
            let o = upd(l, i, a);
            if o.is_empty() {
                continue;
            }
            let v = self.scan(g2, &o, c.clone());
            b = b.max(1 + v);
        }
        b
    }

    /// `w` is a codeword: read `c` (all but p,q and one more) while answers
    /// agree with `w`; at the first deviation confirm it twice, then scan the
    /// rest except p,q.
    #[allow(clippy::too_many_arguments)]
    fn legal(
        &mut self,
        g2: &mut Mt19937,
        l: &[L],
        w: &[i32],
        mut c: Vec<i32>,
        _p: i32,
        _q: i32,
        third: i32,
    ) -> i32 {
        if l.len() <= 1 {
            return 0;
        }
        if c.is_empty() {
            std::process::exit(2);
        }
        let i = c.pop().unwrap() as usize;
        let mut b = 0;
        for a in self.opts(g2, l, i) {
            let o = upd(l, i, a);
            if o.is_empty() {
                continue;
            }
            let v = if a == w[i] {
                self.legal(g2, &o, w, c.clone(), _p, _q, third)
            } else if o.len() <= 1 {
                0
            } else {
                let mut b2 = 0;
                for a2 in self.opts(g2, &o, i) {
                    let o2 = upd(&o, i, a2);
                    if o2.is_empty() {
                        continue;
                    }
                    let v2 = if a2 != a {
                        if o2.len() > 1 {
                            std::process::exit(3);
                        }
                        0
                    } else if o2.len() <= 1 {
                        0
                    } else {
                        let mut b3 = 0;
                        for a3 in self.opts(g2, &o2, i) {
                            let o3 = upd(&o2, i, a3);
                            if o3.is_empty() {
