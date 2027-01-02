//! Port of `scripts/cuberev-observation/audit_r030_terminal_cycle_structure.cpp`.
//! Direct raw row assignment against the terminal matching-cycle certificate.

use super::kernel_util::{inversion_parity, next_permutation, EDGES};
use std::collections::{BTreeMap, BTreeSet};

type Hist = [i32; 6];
type Key = (Hist, i32, i32);

#[derive(Clone, Copy)]
struct Rec {
    count: i64,
    flip: i32,
    blank: i32,
}

impl Default for Rec {
    fn default() -> Self {
        Self { count: 0, flip: 0, blank: -1 }
    }
}

#[derive(Default)]
pub struct Stats {
    sectors: i64,
    singles: i64,
    b0: i64,
    b1dup: i64,
    b1distinct: i64,
    raw: i64,
}

struct Recorder<'a> {
    rec: &'a mut BTreeMap<Key, Rec>,
    st: &'a mut Stats,
    rows: Vec<usize>,
    labels: &'a [usize],
    flip: i32,
    blank: i32,
    buckets: [Vec<usize>; 6],
    h: Hist,
}

impl Recorder<'_> {
    fn visit(&mut self, c: usize) {
        if c == 6 {
            if self.blank >= 0 {
                self.rows.push(self.labels[self.blank as usize]);
            }
            let p = inversion_parity(&self.rows);
            let r = if self.blank < 0 { self.flip.count_ones() as i32 % 2 } else { 0 };
            {
                let v = self.rec.entry((self.h, r, p)).or_default();
                v.count += 1;
                v.flip = self.flip;
                v.blank = self.blank;
            }
            self.st.raw += 1;
            if self.blank >= 0 {
                self.rows.pop();
            }
            return;
        }
        let mut a = std::mem::take(&mut self.buckets[c]);
        a.sort();
        loop {
            let n = self.rows.len();
            self.rows.extend(a.iter().copied());
            self.visit(c + 1);
            self.rows.truncate(n);
            if !next_permutation(&mut a) {
                break;
            }
        }
        self.buckets[c] = a;
    }
}

fn record(
    labels: &[usize],
    flip: i32,
    blank: i32,
    rec: &mut BTreeMap<Key, Rec>,
    st: &mut Stats,
) {
    let mut h: Hist = [0; 6];
    let mut buckets: [Vec<usize>; 6] = Default::default();
    for (j, &lab) in labels.iter().enumerate() {
        if j as i32 != blank {
            let (u, v) = EDGES[lab];
            let c = if (flip >> j) & 1 == 1 { v } else { u };
            h[c] += 1;
            buckets[c].push(lab);
        }
    }
    let mut r = Recorder { rec, st, rows: Vec::new(), labels, flip, blank, buckets, h };
    r.visit(0);
}

fn cycle_dfs(
    adj: &[Vec<(usize, usize)>; 6],
    start: usize,
    u: usize,
    vertices: u32,
    edges: u32,
    masks: &mut BTreeSet<u32>,
) {
    for &(v, j) in &adj[u] {
        let e = edges | (1u32 << j);
        if v == start {
            masks.insert(e);
            continue;
        }
        if (vertices >> v) & 1 == 0 {
            cycle_dfs(adj, start, v, vertices | (1 << v), e, masks);
        }
    }
}

fn cycles(labels: &[usize], flip: i32, blank: i32) -> Vec<u32> {
    let mut adj: [Vec<(usize, usize)>; 6] = Default::default();
    for (j, &lab) in labels.iter().enumerate() {
        if j as i32 != blank {
            let (mut u, mut v) = EDGES[lab];
            if (flip >> j) & 1 == 1 {
                std::mem::swap(&mut u, &mut v);
            }
            adj[u].push((v, j));
        }
    }
    let mut masks: BTreeSet<u32> = BTreeSet::new();
    for start in 0..6 {
        cycle_dfs(&adj, start, start, 1u32 << start, 0, &mut masks);
    }
    masks.into_iter().collect()
}

fn predict(labels: &[usize], h: &Hist, flip: i32, blank: i32) -> i32 {
    let mut dup = 0;
    for &c in h {
        if c >= 3 {
            return 0;
        }
        dup += (c == 2) as i32;
    }
    if dup >= 2 {
        return 0;
    }
    let cs = cycles(labels, flip, blank);
    if blank < 0 {
        assert_eq!(dup, 1);
        for &c in &cs {
            if c.count_ones() % 2 == 0 {
                return 0;
            }
        }
        for i in 0..cs.len() {
            for j in i + 1..cs.len() {
                if cs[i] & cs[j] == 0 {
                    return 0;
                }
            }
        }
        return 1;
    }
    if !cs.is_empty() {
        return 0;
    }
    let (u, v) = EDGES[labels[blank as usize]];
    if dup != 0 {
        return if h[u] == 0 && h[v] == 0 { 2 } else { 0 };
    }
    if h[u] == 0 || h[v] == 0 {
        return 0;
    }
    let missing = h.iter().position(|&x| x == 0).unwrap_or(6);
    assert!(missing < 6);
    let mut a = false;
    let mut b = false;
    for (j, &lab) in labels.iter().enumerate() {
        if j as i32 != blank {
            let (mut x, mut y) = EDGES[lab];
            if (flip >> j) & 1 == 1 {
                std::mem::swap(&mut x, &mut y);
            }
            a |= x == u && y == missing;
            b |= x == v && y == missing;
        }
    }
    if a && b {
        3
    } else {
        0
    }
}

pub fn run() -> String {
    let mut out = String::new();
    for t in [16, 17] {
        for b in [0, 1] {
            let n = 24 - t - b;
            let mut st = Stats::default();
            for m in 0u32..(1 << 12) {
                if m.count_ones() as i32 == n {
                    let labels: Vec<usize> =
                        (0..12).filter(|j| (m >> j) & 1 == 1).collect();
                    let mut rec: BTreeMap<Key, Rec> = BTreeMap::new();
                    if b == 0 {
                        for f in 0..(1i32 << n) {
                            record(&labels, f, -1, &mut rec, &mut st);
                        }
                    } else {
                        for blank in 0..n {
                            for f in 0..(1i32 << n) {
                                if (f >> blank) & 1 == 0 {
                                    record(&labels, f, blank, &mut rec, &mut st);
                                }
                            }
                        }
                    }
                    for (key, v) in &rec {
                        let (h, _r, _p) = key;
                        st.sectors += 1;
                        if v.count == 1 {
                            st.singles += 1;
                        }
                        if t == 16 {
                            assert!(v.count > 1);
                            continue;
                        }
                        let c = predict(&labels, h, v.flip, v.blank);
                        assert_eq!(c != 0, v.count == 1);
                        if c == 1 {
                            st.b0 += 1;
                        }
                        if c == 2 {
                            st.b1dup += 1;
                        }
                        if c == 3 {
                            st.b1distinct += 1;
                        }
                    }
                }
            }
            out.push_str(&format!(
                "t={t} b={b} sectors={} raw={} singleton={} b0={} b1dup={} b1distinct={}\n",
                st.sectors, st.raw, st.singles, st.b0, st.b1dup, st.b1distinct
            ));
        }
    }
    out.push_str("PASS: raw row assignments agree with cycle criteria\n");
    out
}
