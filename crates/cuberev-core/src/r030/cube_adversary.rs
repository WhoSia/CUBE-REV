//! Port of `scripts/cuberev-observation/dynamic_error_margin/cube_adversary.cpp`.
//! Structural check and end-to-end adversarial runs on the 24-frame paired
//! cube code (edges and corners). The shared `Ctx` is reused by
//! `cube_switch_runs` and `three_errors`, which include this file in C++.

use super::frame_rng::Mt19937;
use std::collections::{BTreeMap, HashMap};

pub type W = [i32; 24];

pub const COL: &str = "URFDLB";
pub const EN: [&str; 12] = [
    "UF", "UR", "UB", "UL", "DF", "DR", "DB", "DL", "FR", "FL", "BR", "BL",
];
pub const CN: [&str; 8] = ["UFR", "URB", "ULF", "UBL", "DRF", "DBR", "DFL", "DLB"];

/// `COL.find(EN[i][j])` for the twelve edge addresses.
pub const EL: [[i32; 2]; 12] = [
    [0, 2],
    [0, 1],
    [0, 5],
    [0, 4],
    [3, 2],
    [3, 1],
    [3, 5],
    [3, 4],
    [2, 1],
    [2, 4],
    [5, 1],
    [5, 4],
];

/// `COL.find(CN[i][j])` for the eight corner addresses.
pub const CL: [[i32; 3]; 8] = [
    [0, 2, 1],
    [0, 1, 5],
    [0, 4, 2],
    [0, 5, 4],
    [3, 1, 2],
    [3, 5, 1],
    [3, 2, 4],
    [3, 4, 5],
];

pub struct Half {
    pub s: W,
    pub sign: i32,
    pub mask: u32,
}

#[allow(clippy::too_many_arguments)]
fn rec(
    edge: bool,
    y: &W,
    rad: u32,
    row: usize,
    used: u32,
    par: i32,
    ori: usize,
    mask: u32,
    cur: &mut W,
    out: &mut Vec<Half>,
) {
    let r = if edge { 12 } else { 8 };
    let k = if edge { 2 } else { 3 };
    if row == r {
        if ori == 0 {
            out.push(Half {
                s: *cur,
                sign: par,
                mask,
            });
        }
        return;
    }
    for l in 0..r {
        if (used >> l) & 1 == 0 {
            let inv = ((used >> (l + 1)).count_ones() & 1) as i32;
            for o in 0..k {
                let mut m = mask;
                for j in 0..k {
                    let c = if edge {
                        EL[l][(j + o) % k]
                    } else {
                        CL[l][(j + o) % k]
                    };
                    cur[row * k + j] = c;
                    if c != y[row * k + j] {
                        m |= 1 << (row * k + j);
                    }
                }
                if m.count_ones() <= rad {
                    rec(
                        edge,
                        y,
                        rad,
                        row + 1,
                        used | (1 << l),
                        par ^ inv,
                        (ori + o) % k,
                        m,
                        cur,
                        out,
                    );
                }
            }
        }
    }
}

/// Words of one sector within radius `rad` of report `y`; branch-and-bound
/// over rows (the `rec` recursion above).
pub fn near(w: &W, rad: u32) -> Vec<W> {
    let mut ye = [0i32; 24];
    let mut yc = [0i32; 24];
    for i in 0..24 {
        ye[i] = w[i] / 6;
        yc[i] = w[i] % 6;
    }
    let mut e: Vec<Half> = Vec::new();
    let mut c: Vec<Half> = Vec::new();
    let mut t = [0i32; 24];
    rec(true, &ye, rad, 0, 0, 0, 0, 0, &mut t, &mut e);
    rec(false, &yc, rad, 0, 0, 0, 0, 0, &mut t, &mut c);
    let mut r: Vec<W> = Vec::new();
    for a in &e {
        for b in &c {
            if a.sign == b.sign && (a.mask | b.mask).count_ones() <= rad {
                let mut x = [0i32; 24];
                for i in 0..24 {
                    x[i] = a.s[i] * 6 + b.s[i];
                }
                r.push(x);
            }
        }
    }
    r
}

/// Hamming distance between two 24-frame words.
pub fn h(a: &W, b: &W) -> i32 {
    (0..24).filter(|&i| a[i] != b[i]).count() as i32
}

fn inv(a: &[i32]) -> i32 {
    let mut s = 0;
    for i in 0..a.len() {
        for j in 0..i {
            s ^= (a[j] > a[i]) as i32;
        }
    }
    s
}

fn err_cnt(cnt: &[BTreeMap<i32, i32>; 24], c: &W) -> i32 {
    let mut r = 0;
    for i in 0..24 {
        for (k, v) in &cnt[i] {
            if *k != c[i] {
                r += *v;
            }
        }
    }
    r
}

/// Shared generator, `near(.,2)` cache, strategy counters and the counters of
/// the two latched finishes.
pub struct Ctx {
    pub rng: Mt19937,
    pub cache: HashMap<W, Vec<W>>,
    pub s1: i64,
    pub s2: i64,
    pub maxriv: i32,
}

impl Default for Ctx {
    fn default() -> Self {
        Self::new()
    }
}

impl Ctx {
    pub fn new() -> Self {
