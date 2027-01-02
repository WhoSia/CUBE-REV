//! Conditional adaptive and offline fixed-greedy policies on an exact ball.

use super::ball::Ball;
use super::targets::{corner_target, edge_target};
use std::fmt::Write as _;

#[derive(Clone)]
pub struct Outcome {
    pub local: [u64; 25],
    pub certified: [u64; 25],
    pub nodes: u64,
    pub pairs: u64,
}

impl Default for Outcome {
    fn default() -> Self {
        Outcome { local: [0; 25], certified: [0; 25], nodes: 0, pairs: 0 }
    }
}

pub fn leaf(b: &Ball, i: usize, t: usize, e: u32, c: u32, cert: &[u32], out: &mut Outcome) {
    assert!(t <= 24);
    out.local[t] += 1;
    let cost = t
        + (edge_target(cert, &b.nodes[i].s, e) & !e)
            .count_ones()
            .max((corner_target(c) & !c).count_ones()) as usize;
    assert!(cost <= 24);
    out.certified[cost] += 1;
}

pub fn choose(
    b: &Ball,
    gs: &[Vec<usize>],
    em: u32,
    cm: u32,
    out: &mut Outcome,
) -> (usize, usize) {
    let mut best = u64::MAX;
    let mut mx_best = u64::MAX;
    let mut q = (-1i32, -1i32);
    for e in 0..24usize {
        if em >> e & 1 != 0 {
            continue;
        }
        for c in 0..24usize {
            if cm >> c & 1 != 0 {
                continue;
            }
            let mut score = 0u64;
            let mut mx = 0u64;
            for g in gs {
                if g.len() <= 1 {
                    continue;
                }
                let mut f = [0u64; 36];
                for &i in g {
                    let n = &b.nodes[i];
                    f[6 * n.colors[e] as usize + n.colors[24 + c] as usize] += 1;
                }
                for w in f {
                    score += w * w;
                    if w > mx {
                        mx = w;
                    }
                }
            }
            out.pairs += 1;
            if score < best || (score == best && mx < mx_best) {
                best = score;
                mx_best = mx;
                q = (e as i32, c as i32);
            }
        }
    }
    assert!(q.0 >= 0);
    (q.0 as usize, q.1 as usize)
}

pub fn split(b: &Ball, g: &[usize], e: usize, c: usize) -> Vec<Vec<usize>> {
    let mut parts: Vec<Vec<usize>> = vec![Vec::new(); 36];
    for &i in g {
        let n = &b.nodes[i];
        parts[6 * n.colors[e] as usize + n.colors[24 + c] as usize].push(i);
    }
    parts.retain(|x| !x.is_empty());
    parts
}

pub fn adaptive(
    b: &Ball, g: Vec<usize>, em: u32, cm: u32, t: usize, cert: &[u32], out: &mut Outcome,
) {
    if g.len() == 1 {
        leaf(b, g[0], t, em, cm, cert, out);
        return;
    }
    assert!(t < 24);
    out.nodes += 1;
    let gs = vec![g];
    let (e, c) = choose(b, &gs, em, cm, out);
