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
            let no = add(child[0], shift(child[1], (g.e[j].1 == v) as i32));
            let yes = shift(child[0], (g.e[j].1 == u) as i32);
            let mut next: Vec<Pair> = vec![[0, 0]; poly.len()];
            for k in 0..poly.len() {
                next[k] = add(next[k], mul(poly[k], no));
                if k + 1 < poly.len() {
                    next[k + 1] = add(next[k + 1], mul(poly[k], yes));
                }
            }
            poly = next;
        }
    }
    [poly[ru], if ru > 0 { poly[ru - 1] } else { [0, 0] }]
}

fn chords_enum(
    f: &Forest,
    g: &Graph,
    i: usize,
    flip: i32,
    rem: &mut Hist,
    adj: &[Vec<(usize, usize)>],
    total: &mut Pair,
) {
    if i < f.chord.len() {
        let j = f.chord[i];
        let (u, v) = g.e[j];
        chords_enum(f, g, i + 1, flip, rem, adj, total);
        for s in 0..2 {
            let x = if s != 0 { v } else { u };
            if rem[x] > 0 {
                rem[x] -= 1;
                chords_enum(f, g, i + 1, flip ^ s, rem, adj, total);
                rem[x] += 1;
            }
        }
        return;
    }
    let mut seen = vec![false; g.v];
    let mut ans: Pair = [1, 0];
    for u in 0..g.v {
        if !seen[u] {
            ans = mul(ans, tree_dp(g, adj, u, -1, &mut seen, rem)[0]);
        }
    }
    *total = add(*total, shift(ans, flip));
}

/// Ternary chord enumeration and tree DP: count partially oriented edges by parity.
fn forest_coefficient(g: &Graph, h: &Hist) -> Pair {
    let f = forest_of(g);
    let mut adj: Vec<Vec<(usize, usize)>> = vec![Vec::new(); g.v];
    for &j in &f.tree {
        let (u, v) = g.e[j];
        adj[u].push((v, j));
        adj[v].push((u, j));
    }
    let mut total: Pair = [0, 0];
    let mut rem: Hist = h.clone();
    chords_enum(&f, g, 0, 0, &mut rem, &adj, &mut total);
    total
}

fn general_count(g: &Graph, h: &Hist, b: i32) -> Counts {
    let coeff = forest_coefficient(g, h);
    let mut m = fact(b);
    for &k in h {
        m *= fact(k);
    }
    if b <= 1 {
        let out = count_peel(g, h, b);
        for r in 0..2usize {
            let want = if b != 0 { (coeff[0] + coeff[1]) * m } else { coeff[r] * m };
            assert!(out[2 * r] + out[2 * r + 1] == want);
        }
        return out;
    }
    let z = (coeff[0] + coeff[1]) * m * (1u64 << (b - 2));
    [z, z, z, z]
}

/// Independent literal orientation + row permutation enumeration. For b=1 blank flip is
/// forced by each r.
fn raw_counts(g: &Graph, b: i32) -> BTreeMap<Hist, Counts> {
    let n = g.e.len();
    let mut p: Vec<usize> = (0..n).collect();
    let mut out: BTreeMap<Hist, Counts> = BTreeMap::new();
    loop {
        let parity = inversion_parity(&p);
        let nb = n as i32 - b;
        for m in 0u32..(1u32 << nb) {
            let mut h: Hist = vec![0; g.v];
            let mut prev: i32 = -1;
            let mut sorted = true;
            for i in 0..nb as usize {
                let (u, v) = g.e[p[i]];
                let c = if (m >> i) & 1 != 0 { v } else { u };
                if (c as i32) < prev {
                    sorted = false;
                    break;
                }
                prev = c as i32;
                h[c] += 1;
            }
            if !sorted {
                continue;
            }
            let a = out.entry(h).or_insert([0; 4]);
            if b != 0 {
                let z: I = 1u64 << (b - 1);
                a[parity as usize] += z;
                a[2 + parity as usize] += z;
            } else {
                a[2 * (m.count_ones() % 2) as usize + parity as usize] += 1;
            }
        }
        if !next_permutation(&mut p) {
            break;
        }
    }
    out
}

fn raw_certificates(g: &Graph) -> I {
    let n = g.e.len();
    let f = forest_of(g);
    let rank = f.chord.len();
    let full = (1u32 << (2 * n)) - 1;
    let mut any = vec![0u8; (full + 1) as usize];
    let mut same = vec![0u8; (full + 1) as usize];
    let mut p: Vec<usize> = (0..n).collect();
    let mut states: I = 0;
    loop {
        let parity = inversion_parity(&p);
        for m in 0u32..(1u32 << n) {
            if m.count_ones() % 2 == 0 {
                let mut diff = 0u32;
                for j in 0..n {
                    let (mut u, mut v) = g.e[p[j]];
                    if (m >> j) & 1 != 0 {
                        std::mem::swap(&mut u, &mut v);
                    }
                    diff |= ((u != g.e[j].0) as u32) << (2 * j);
                    diff |= ((v != g.e[j].1) as u32) << (2 * j + 1);
                }
                states += 1;
                if diff != 0 {
                    any[(full ^ diff) as usize] = 1;
                    if parity == 0 {
                        same[(full ^ diff) as usize] = 1;
                    }
                }
            }
        }
        if !next_permutation(&mut p) {
            break;
        }
    }
    for j in 0..2 * n {
        for m in 0u32..=full {
            if (m >> j) & 1 == 0 {
                any[m as usize] |= any[(m | (1u32 << j)) as usize];
                same[m as usize] |= same[(m | (1u32 << j)) as usize];
            }
        }
    }
    let mut cu = (2 * n) as i32;
    let mut ck = (2 * n) as i32;
    for m in 0u32..=full {
        if any[m as usize] == 0 {
            cu = cu.min(m.count_ones() as i32);
        }
        if same[m as usize] == 0 {
            ck = ck.min(m.count_ones() as i32);
        }
    }
    assert!(cu == n as i32 + rank as i32 - 1);
    assert!(ck == n as i32 + rank as i32 - 1 - (rank > 0) as i32);
    states
}

#[allow(clippy::too_many_arguments)]
fn hist_visit(
    i: usize,
    left: i32,
    deg: &[i32],
    h: &mut Hist,
    v: usize,
    g: &Graph,
    b: i32,
    raw: &BTreeMap<Hist, Counts>,
    keys: &mut I,
    zero_keys: &mut I,
) {
    if i == v {
        if left != 0 {
            return;
        }
        let want: Counts = match raw.get(&*h) {
            Some(w) => {
                *keys += 1;
                *w
            }
            None => {
                *zero_keys += 1;
                [0; 4]
            }
        };
        assert!(general_count(g, h, b) == want);
        return;
    }
    let lim = left.min(deg[i]);
    for k in 0..=lim {
        h[i] = k;
        hist_visit(i + 1, left - k, deg, h, v, g, b, raw, keys, zero_keys);
    }
}

pub fn run() -> String {
    let mut states: I = 0;
    let mut graphs: I = 0;
    let mut keys: I = 0;
    let mut zero_keys: I = 0;
    let mut counts_graphs: I = 0;
    let mut ranks = [0u64; 8];
    for v in 2..=6usize {
        let mut all: Vec<Edge> = Vec::new();
        for i in 0..v {
            for j in i + 1..v {
                all.push((i, j));
            }
        }
        for m in 1u32..(1u32 << all.len()) {
            let n = m.count_ones() as usize;
            if n > 7 {
                continue;
            }
            let mut g = Graph { v, e: Vec::new() };
            let mut deg = vec![0i32; v];
            for j in 0..all.len() {
                if (m >> j) & 1 == 1 {
                    g.e.push(all[j]);
                    deg[all[j].0] += 1;
                    deg[all[j].1] += 1;
                }
            }
            if deg.contains(&0) {
                continue;
            }
            let f = forest_of(&g);
            if f.c > 1 && !f.chord.is_empty() {
                states += raw_certificates(&g);
                graphs += 1;
                ranks[f.chord.len()] += 1;
            }
            // Independent mass control: all graphs through four vertices and all
            // disconnected cyclic graphs on five vertices, plus two triangles.
            if v <= 4
                || (v == 5 && f.c > 1 && !f.chord.is_empty())
                || (v == 6
                    && f.c == 2
                    && n == 6
                    && f.chord.len() == 2
                    && deg.iter().all(|&d| d == 2))
            {
                counts_graphs += 1;
                for b in 0..=n as i32 {
                    let raw = raw_counts(&g, b);
                    let mut h: Hist = vec![0; v];
                    hist_visit(
                        0,
                        n as i32 - b,
                        &deg,
                        &mut h,
                        v,
                        &g,
                        b,
                        &raw,
                        &mut keys,
                        &mut zero_keys,
                    );
                }
            }
        }
    }
    let mut out = String::new();
    out.push_str(&format!(
        "disconnected_cyclic_graphs={graphs} raw_states={states} rank_hist="
    ));
    for i in 1..8 {
        out.push_str(if i == 1 { "" } else { "," });
        out.push_str(&ranks[i].to_string());
    }
    out.push('\n');
    out.push_str(&format!(
        "mass_control_graphs={counts_graphs} positive_histograms={keys} zero_histograms={zero_keys}\n"
    ));
    out.push_str("PASS: disconnected certificate formula and chord enumeration mass agree with raw controls\n");
    out
}
