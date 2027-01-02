//! Port of `scripts/cuberev-observation/audit_r030_disconnected_cycle_rank.cpp`.
//! Disconnected cycle-rank certificate counts, chord enumeration mass and raw controls.

use super::kernel_util::{inversion_parity, next_permutation};
use std::collections::{BTreeMap, VecDeque};

type I = u64;
type Edge = (usize, usize);
type Hist = Vec<i32>;
type Counts = [I; 4];
type Pair = [I; 2];

struct Graph {
    v: usize,
    e: Vec<Edge>,
}

struct Forest {
    tree: Vec<usize>,
    chord: Vec<usize>,
    c: i32,
}

fn root(p: &[usize], mut x: usize) -> usize {
    while p[x] != x {
        x = p[x];
    }
    x
}

fn forest_of(g: &Graph) -> Forest {
    let mut p: Vec<usize> = (0..g.v).collect();
    let mut f = Forest { tree: Vec::new(), chord: Vec::new(), c: g.v as i32 };
    for j in 0..g.e.len() {
        let (u, v) = g.e[j];
        let a = root(&p, u);
        let b = root(&p, v);
        if a == b {
            f.chord.push(j);
        } else {
            p[a] = b;
            f.c -= 1;
            f.tree.push(j);
        }
    }
    f
}

fn fact(x: i32) -> I {
    let mut z: I = 1;
    for i in 2..=x {
        z *= i as I;
    }
    z
}

/// Enumerate chord orientations, then uniquely peel each tree with prescribed outdegrees.
fn count_peel(g: &Graph, h: &Hist, b: i32) -> Counts {
    let n = g.e.len();
    let mut result: Counts = [0; 4];
    let mut mult: I = 1;
    for &k in h {
        mult *= fact(k);
    }
    for blank in -1i32..n as i32 {
        if (blank >= 0) != (b != 0) {
            continue;
        }
        let mut he: Vec<Edge> = Vec::new();
        let mut id: Vec<usize> = Vec::new();
        for j in 0..n {
            if j as i32 != blank {
                id.push(j);
                he.push(g.e[j]);
            }
        }
        let hgraph = Graph { v: g.v, e: he };
        let f = forest_of(&hgraph);
        let mut adj: Vec<Vec<(usize, usize)>> = vec![Vec::new(); g.v];
        for &j in &f.tree {
            let (u, v) = hgraph.e[j];
            adj[u].push((v, j));
            adj[v].push((u, j));
        }
        for mask in 0u32..(1u32 << f.chord.len()) {
            let mut rem: Hist = h.clone();
            let mut side: Vec<i32> = vec![-1; hgraph.e.len()];
            let mut deg: Vec<i32> = vec![0; g.v];
            let mut ok = true;
            for i in 0..f.chord.len() {
                let j = f.chord[i];
                let s = (mask >> i) & 1;
                side[j] = s as i32;
                let (u, v) = hgraph.e[j];
                let src = if s != 0 { v } else { u };
                rem[src] -= 1;
                if rem[src] < 0 {
                    ok = false;
                }
            }
