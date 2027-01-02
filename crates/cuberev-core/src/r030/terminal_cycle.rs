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
