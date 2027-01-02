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
            if !ok {
                continue;
            }
            let mut q: VecDeque<usize> = VecDeque::new();
            for i in 0..g.v {
                deg[i] = adj[i].len() as i32;
                if deg[i] == 1 {
                    q.push_back(i);
                }
            }
            while !q.is_empty() && ok {
                let u = q.pop_front().unwrap();
                if deg[u] != 1 {
                    continue;
                }
                for k in 0..adj[u].len() {
                    let (v, j) = adj[u][k];
                    if side[j] < 0 {
                        if rem[u] < 0 || rem[u] > 1 {
                            ok = false;
                            break;
                        }
                        let src = if rem[u] != 0 { u } else { v };
                        side[j] = (src == hgraph.e[j].1) as i32;
                        rem[src] -= 1;
                        deg[u] -= 1;
                        deg[v] -= 1;
                        if deg[v] == 1 {
                            q.push_back(v);
                        }
                        break;
                    }
                }
            }
            if !ok || rem.iter().any(|&k| k != 0) {
                continue;
            }
            assert!(side.iter().all(|&s| s >= 0));
            let mut flip = 0i32;
            let mut rows: Vec<Vec<usize>> = vec![Vec::new(); g.v];
            for j in 0..id.len() {
                let (u, v) = hgraph.e[j];
                let row = if side[j] != 0 { v } else { u };
                rows[row].push(id[j]);
                flip ^= side[j];
            }
            let mut order: Vec<usize> = Vec::new();
            for row in &rows {
                order.extend_from_slice(row);
            }
            if b != 0 {
                order.push(blank as usize);
            }
            let p = inversion_parity(&order);
            for r in 0..2i32 {
                if b == 0 && r != flip {
                    continue;
                }
                if mult > 1 {
                    result[(2 * r) as usize] += mult / 2;
                    result[(2 * r + 1) as usize] += mult / 2;
                } else {
                    result[(2 * r + p) as usize] += 1;
                }
            }
        }
    }
    result
}

fn mul(a: Pair, b: Pair) -> Pair {
    [a[0] * b[0] + a[1] * b[1], a[0] * b[1] + a[1] * b[0]]
}

fn add(a: Pair, b: Pair) -> Pair {
    [a[0] + b[0], a[1] + b[1]]
}

fn shift(mut a: Pair, bit: i32) -> Pair {
    if bit != 0 {
        a.swap(0, 1);
    }
    a
}

fn tree_dp(
    g: &Graph,
    adj: &[Vec<(usize, usize)>],
    u: usize,
    p: i32,
    seen: &mut [bool],
    rem: &Hist,
) -> [Pair; 2] {
    seen[u] = true;
    let ru = rem[u] as usize;
    let mut poly: Vec<Pair> = vec![[0, 0]; ru + 1];
    poly[0] = [1, 0];
    for &(v, j) in &adj[u] {
        if v as i32 != p {
            let child = tree_dp(g, adj, v, u as i32, seen, rem);
