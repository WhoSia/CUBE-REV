//! Port of `scripts/cuberev-observation/audit_r030_connected_graph.cpp`.
//! Literal signed state enumeration and spanning-tree certificate witnesses.

use super::kernel_util::next_permutation;
use std::collections::VecDeque;

type Edge = (usize, usize);

struct Graph {
    v: usize,
    e: Vec<Edge>,
    a: Vec<Vec<(usize, usize)>>,
}

impl Graph {
    fn new(vertices: usize, edges: Vec<Edge>) -> Self {
        let mut a: Vec<Vec<(usize, usize)>> = vec![Vec::new(); vertices];
        for (i, &(u, w)) in edges.iter().enumerate() {
            a[u].push((w, i));
            a[w].push((u, i));
        }
        Self { v: vertices, e: edges, a }
    }
}

struct Tree {
    parent: Vec<i32>,
    component: Vec<i32>,
    used: Vec<bool>,
    comps: i32,
}

fn spanning(g: &Graph) -> Tree {
    let mut parent = vec![-1i32; g.v];
    let mut component = vec![-1i32; g.v];
    let mut used = vec![false; g.e.len()];
    let mut comps = 0i32;
    for u in 0..g.v {
        if component[u] < 0 {
            let c = comps;
            comps += 1;
            let mut q: VecDeque<usize> = VecDeque::new();
            q.push_back(u);
            component[u] = c;
            while let Some(x) = q.pop_front() {
                for &(y, i) in &g.a[x] {
                    if component[y] < 0 {
                        component[y] = c;
                        parent[y] = x as i32;
                        used[i] = true;
                        q.push_back(y);
                    }
                }
            }
        }
    }
    Tree { parent, component, used, comps }
}

fn orient(g: &Graph, i: usize, from: usize, m: &mut u32) {
    let (x, y) = g.e[i];
    assert!(from == x || from == y);
    *m &= !(3u32 << (2 * i));
    *m |= 1u32 << (2 * i + (from == y) as usize);
}

fn root(x: usize, seen: &mut [bool], q: &mut VecDeque<usize>) {
    if !seen[x] {
        seen[x] = true;
        q.push_back(x);
    }
}

/// Mask on reference placement: bit 2*i means first endpoint read, 2*i+1 second.
/// Non-tree labels are fully read. A blank edge plus a two-root forest is
/// sufficient without permutation parity. In a connected cyclic graph,
/// blank a non-tree edge and direct its tree path out of one interior vertex.
fn witness(g: &Graph, t: &Tree, use_cycle: bool) -> u32 {
    let n = g.e.len();
    let mut m: u32 = (1u32 << (2 * n)) - 1;
    let mut a: Vec<Vec<(usize, usize)>> = vec![Vec::new(); g.v];
    for i in 0..n {
        if t.used[i] {
            let (u, v) = g.e[i];
            a[u].push((v, i));
            a[v].push((u, i));
        }
    }
    let blank = t
        .used
        .iter()
        .position(|&z| z == !use_cycle)
        .expect("blank edge");
    m &= !(3u32 << (2 * blank));
    let (u, v) = g.e[blank];
    let mut seen = vec![false; g.v];
    let mut q: VecDeque<usize> = VecDeque::new();
    if use_cycle {
        assert!(t.comps == 1);
        let mut prev = vec![-1i32; g.v];
