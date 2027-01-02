//! Exact audit and CLI loop of the 0.30 online greedy planner.

use super::planner::{choose, enumerate, order, State, COLORS, FIRST_MASK};

pub fn factorial(n: u64) -> u64 {
    (2..=n).product::<u64>().max(1)
}
use std::fmt::Write as FmtWrite;
use std::io::{BufRead, Write};

pub struct Audit {
    pub hist: [u64; 25],
    pub candidates: u64,
    pub prefixes: u64,
    pub max_candidates: u64,
    pub nodes: u64,
}

fn walk(
    states: &[State],
    ids: &[usize],
    used: u32,
    t: usize,
    known: bool,
    ord: &[usize; 24],
    weight: u64,
    a: &mut Audit,
) {
    if ids.is_empty() {
        return;
    }
    if t >= 14 && !known {
        let mut parts: [Vec<usize>; 2] = Default::default();
        for &i in ids {
            parts[states[i].sign as usize].push(i);
        }
        for x in parts {
            walk(states, &x, used, t, true, ord, weight, a);
        }
        return;
    }
    if ids.len() == 1 {
        a.hist[t] += weight;
        return;
    }
    assert!(t < 24);
    a.nodes += 1;
    let q = choose(states, ids, used, t, ord);
    assert!(q >= 0);
    let mut parts: [Vec<usize>; 6] = Default::default();
    for &i in ids {
        parts[states[i].c[q as usize] as usize].push(i);
    }
    for x in parts {
        walk(states, &x, used | (1u32 << q), t + 1, known, ord, weight, a);
    }
}

fn gen(color: usize, left: u64, h: &mut [u64; 6], p: &mut [u8; 11], a: &mut Audit) {
    if color == 6 {
        if left != 0 {
            return;
        }
        let mut i = 0usize;
        let mut w = factorial(11);
        for c in 0..6 {
            w /= factorial(h[c]);
            for _ in 0..h[c] {
                p[i] = c as u8;
                i += 1;
            }
        }
        let st = enumerate(p);
        if st.is_empty() {
            return;
        }
        a.prefixes += 1;
        a.candidates += st.len() as u64;
        a.max_candidates = a.max_candidates.max(st.len() as u64);
        let ids: Vec<usize> = (0..st.len()).collect();
        walk(&st, &ids, FIRST_MASK, 11, false, &order(p), w, a);
        return;
    }
    for k in 0..=left.min(4) {
        h[color] = k;
        gen(color + 1, left - k, h, p, a);
    }
}

pub fn audit() -> String {
    let mut a = Audit {
        hist: [0; 25],
        candidates: 0,
        prefixes: 0,
        max_candidates: 0,
        nodes: 0,
    };
    let mut p = [0u8; 11];
    let mut h = [0u64; 6];
    gen(0, 11, &mut h, &mut p, &mut a);
