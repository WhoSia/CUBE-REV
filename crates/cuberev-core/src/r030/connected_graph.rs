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
        let mut pe = vec![0usize; g.v];
        let mut p: VecDeque<usize> = VecDeque::new();
        p.push_back(u);
        prev[u] = u as i32;
        while let Some(x) = p.pop_front() {
            for &(y, i) in &a[x] {
                if prev[y] < 0 {
                    prev[y] = x as i32;
                    pe[y] = i;
                    p.push_back(y);
                }
            }
        }
        let mut path: Vec<usize> = Vec::new();
        let mut x = v;
        loop {
            path.push(x);
            if x == u {
                break;
            }
            x = prev[x] as usize;
        }
        path.reverse();
        assert!(path.len() >= 3);
        for i in 1..path.len() {
            let from = if i == 1 { path[i] } else { path[i - 1] };
            orient(g, pe[path[i]], from, &mut m);
        }
        for &x in &path {
            root(x, &mut seen, &mut q);
        }
    } else {
        root(u, &mut seen, &mut q);
        root(v, &mut seen, &mut q);
        for x in 0..g.v {
            if t.parent[x] < 0 && t.component[x] != t.component[u] {
                root(x, &mut seen, &mut q);
            }
        }
    }
    while let Some(x) = q.pop_front() {
        for &(y, i) in &a[x] {
            if i != blank && !seen[y] {
                orient(g, i, y, &mut m);
                root(y, &mut seen, &mut q);
            }
        }
    }
    assert!(seen.iter().all(|&z| z));
    m
}

struct AuditResult {
    states: u64,
    k_known: i32,
    k_unknown: i32,
}

fn audit(g: &Graph, t: &Tree) -> AuditResult {
    let n = g.e.len();
    let full = (1u32 << (2 * n)) - 1;
    let mut any = vec![0u8; (full + 1) as usize];
    let mut same = vec![0u8; (full + 1) as usize];
    let mut p: Vec<usize> = (0..n).collect();
    let mut a = AuditResult { states: 0, k_known: 0, k_unknown: 0 };
    loop {
        let mut sign = 0i32;
        for i in 0..n {
            for j in i + 1..n {
                sign ^= (p[i] > p[j]) as i32;
            }
        }
        for f in 0u32..(1u32 << n) {
            if f.count_ones() % 2 == 0 {
                let mut diff = 0u32;
                for i in 0..n {
                    let (mut x, mut y) = g.e[p[i]];
                    if (f >> i) & 1 == 1 {
                        std::mem::swap(&mut x, &mut y);
                    }
                    diff |= ((x != g.e[i].0) as u32) << (2 * i);
                    diff |= ((y != g.e[i].1) as u32) << (2 * i + 1);
                }
                a.states += 1;
                if diff != 0 {
                    any[(full ^ diff) as usize] = 1;
                    if sign == 0 {
                        same[(full ^ diff) as usize] = 1;
                    }
                }
            }
        }
        if !next_permutation(&mut p) {
            break;
        }
    }
    for bit in 0..2 * n {
        for m in 0u32..=full {
            if (m >> bit) & 1 == 0 {
                any[m as usize] |= any[(m | (1u32 << bit)) as usize];
                same[m as usize] |= same[(m | (1u32 << bit)) as usize];
            }
        }
    }
    a.k_known = (2 * n) as i32;
    a.k_unknown = (2 * n) as i32;
    for m in 0u32..=full {
        if same[m as usize] == 0 {
            a.k_known = a.k_known.min(m.count_ones() as i32);
        }
        if any[m as usize] == 0 {
            a.k_unknown = a.k_unknown.min(m.count_ones() as i32);
        }
    }
    let forest = n as i32 == g.v as i32 - t.comps;
    if t.comps == 1 || forest {
        let expected_u = if forest { n as i32 - 1 } else { 2 * n as i32 - g.v as i32 };
        let expected_k = expected_u - (!forest) as i32;
        assert!(a.k_known == expected_k && a.k_unknown == expected_u);
        let mut w = witness(g, t, false);
        assert!(
            any[w as usize] == 0
                && same[w as usize] == 0
                && w.count_ones() as i32 == expected_u
        );
        if !forest {
            w = witness(g, t, true);
            assert!(same[w as usize] == 0 && w.count_ones() as i32 == expected_k);
        }
    }
    a
}

pub fn run() -> String {
    let mut out = String::new();
    let mut states: u64 = 0;
    let mut connected = 0i32;
    let mut forests = 0i32;
    let mut cyclic = 0i32;
    let mut disconnected = 0i32;
    let mut all = 0i32;
    for v in 2..=5usize {
        let mut edges: Vec<Edge> = Vec::new();
        for i in 0..v {
            for j in i + 1..v {
                edges.push((i, j));
            }
        }
        let mut cv = 0i32;
        let mut fv = 0i32;
        let mut dv = 0i32;
        let mut sv: u64 = 0;
        for mask in 1u32..(1u32 << edges.len()) {
            if mask.count_ones() > 7 {
                continue;
            }
            let mut e: Vec<Edge> = Vec::new();
            for j in 0..edges.len() {
                if (mask >> j) & 1 == 1 {
                    e.push(edges[j]);
                }
            }
            let g = Graph::new(v, e);
            if g.a.iter().any(|x| x.is_empty()) {
                continue;
            }
            let t = spanning(&g);
            let f = g.e.len() as i32 == v as i32 - t.comps;
            if t.comps != 1 && !f {
                continue;
            }
            let a = audit(&g, &t);
            all += 1;
            states += a.states;
            sv += a.states;
            if t.comps == 1 {
                connected += 1;
                cv += 1;
                if !f {
                    cyclic += 1;
                }
            } else {
                disconnected += 1;
                dv += 1;
            }
            if f {
                forests += 1;
                fv += 1;
            }
        }
        out.push_str(&format!(
            "vertices={v} connected={cv} forests={fv} disconnected_forests={dv} raw_states={sv}\n"
        ));
    }
    out.push_str(&format!(
        "graphs={all} connected={connected} cyclic_connected={cyclic} forests={forests} disconnected_forests={disconnected} raw_states={states}\n"
    ));
    out.push_str("PASS: raw signed observations and constructive masks agree\n");
    out
}
