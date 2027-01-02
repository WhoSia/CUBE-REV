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
        Self {
            rng: Mt19937::new(1223),
            cache: HashMap::new(),
            s1: 0,
            s2: 0,
            maxriv: 0,
        }
    }

    /// A uniformly sampled legal paired frame: edge and corner permutations of
    /// equal sign with zero orientation sum in each sector.
    pub fn legal(&mut self) -> W {
        let mut p: Vec<i32> = (0..12).collect();
        let mut c: Vec<i32> = (0..8).collect();
        self.rng.shuffle_libstdcxx(&mut p);
        self.rng.shuffle_libstdcxx(&mut c);
        if inv(&p) != inv(&c) {
            c.swap(0, 1);
        }
        let mut w = [0i32; 24];
        let mut e = [0i32; 24];
        let mut k = [0i32; 24];
        let mut s = 0i32;
        for i in 0..12 {
            let u = if i < 11 {
                (self.rng.next_u32() % 2) as i32
            } else {
                s % 2
            };
            s += u;
            for j in 0..2 {
                e[2 * i + j] = EL[p[i] as usize][((j as i32 + u) % 2) as usize];
            }
        }
        s = 0;
        for i in 0..8 {
            let u = if i < 7 {
                (self.rng.next_u32() % 3) as i32
            } else {
                (3 - s % 3) % 3
            };
            s += u;
            for j in 0..3 {
                k[3 * i + j] = CL[c[i] as usize][((j as i32 + u) % 3) as usize];
            }
        }
        for i in 0..24 {
            w[i] = e[i] * 6 + k[i];
        }
        w
    }

    /// `N2(w)`: `near(w, 2)` behind the bounded cache.
    pub fn n2(&mut self, w: &W) -> Vec<W> {
        if let Some(v) = self.cache.get(w) {
            return v.clone();
        }
        if self.cache.len() > 20000 {
            self.cache.clear();
        }
        let v = near(w, 2);
        self.cache.insert(*w, v.clone());
        v
    }

    /// Strategy: target report `z`; the adversary answers `z` where some
    /// surviving candidate still permits it, else truth. Returns the reads `T`.
    pub fn run(&mut self, x: &W, e: i32, mode: i32) -> i32 {
        let mut cnt: [BTreeMap<i32, i32>; 24] = std::array::from_fn(|_| BTreeMap::new());
        let mut w: W = [0; 24];
        let mut init = [false; 24];
        let mut spent = 0;
        let mut t = 0;
        let mut z = *x;
        if mode == 0 {
            let mut p: Vec<(usize, usize)> = Vec::new();
            for i in 0..24 {
                for j in i + 1..24 {
                    if i / 2 != j / 2 && x[i ^ 1] / 6 == x[j ^ 1] / 6 {
                        p.push((i, j));
                    }
                }
            }
            let (i, j) = p[(self.rng.next_u32() as usize) % p.len()];
            let a = z[i] / 6;
            let b = z[j] / 6;
            z[i] = b * 6 + z[i] % 6;
            z[j] = a * 6 + z[j] % 6;
        } else if mode == 1 {
            let i = (self.rng.next_u32() % 24) as usize;
            z[i] = (self.rng.next_u32() % 6) as i32 * 6 + z[i] % 6;
        } else if mode == 2 {
            for _ in 0..3 {
                let i = (self.rng.next_u32() % 24) as usize;
                z[i] = (self.rng.next_u32() % 36) as i32;
            }
        }
        loop {
            let mut b = 0i32;
            let mut m: Vec<(i32, usize)> = Vec::with_capacity(24);
            let mut full = true;
            for i in 0..24 {
                let mut tot = 0;
                let a = if init[i] {
                    *cnt[i].get(&w[i]).unwrap_or(&0)
                } else {
                    0
                };
                let mut o = 0;
                if !init[i] {
                    full = false;
                }
                for (k, v) in &cnt[i] {
                    tot += *v;
                    if *k != w[i] {
                        o = o.max(*v);
                    }
                }
                b += tot - a;
                m.push((a - o, i));
            }
            m.sort_unstable();
            let r = e - b;
            let mut qy = m[0].1;
            if full {
                let v = self.n2(&w);
                let mut al: Vec<W> = Vec::new();
                let mut nr = false;
                for c in &v {
                    if h(c, &w) <= 1 {
                        nr = true;
                    }
                    if err_cnt(&cnt, c) <= e {
                        al.push(*c);
                    }
                }
                if nr && m[0].0 + m[1].0 + m[2].0 > r {
                    self.s1 += 1;
                    let mut far = 0;
                    for c in &v {
                        if h(c, &w) == 2 {
                            far += 1;
                        }
                    }
                    self.maxriv = self.maxriv.max(far);
                    if al.len() == 1 {
                        assert_eq!(al[0], *x);
                        return t;
                    }
                    if al.is_empty() {
                        panic!("abort: empty live set");
                    }
                    for i in 0..24 {
                        if al[0][i] != al[1][i] {
                            qy = i;
                            break;
                        }
                    }
                } else if m[1].0 + m[2].0 > r {
                    self.s2 += 1;
                    for c in &al {
                        if c[qy] == w[qy] {
                            panic!("abort: live word agrees at qy");
                        }
                    }
                    if al.len() == 1 {
                        assert_eq!(al[0], *x);
                        return t;
                    }
                    if al.is_empty() {
                        panic!("abort: empty live set");
                    }
                }
            }
            let mut a = x[qy];
            let left = e - spent;
            if left > 0 {
                let mut lie;
                let mut alt = z[qy];
                if mode <= 1 {
                    lie = alt != a;
                } else {
                    lie = alt != a && self.rng.next_u32() % 2 != 0;
                }
                if mode == 3 {
                    alt = (self.rng.next_u32() % 36) as i32;
                    lie = self.rng.next_u32() % 4 == 0;
                }
                if mode == 4 && init[qy] && m[0].0 >= e / 2 - 1 {
                    alt = (a + 6) % 36;
                    lie = true;
                }
                if mode == 1 && init[qy] && self.rng.next_u32() % 5 == 0 {
                    alt = (a + 6) % 36;
                    lie = true;
                }
                if lie && alt != a {
                    a = alt;
                    spent += 1;
                }
            }
            *cnt[qy].entry(a).or_insert(0) += 1;
            t += 1;
            if !init[qy] || *cnt[qy].get(&a).unwrap_or(&0) > *cnt[qy].get(&w[qy]).unwrap_or(&0) {
                w[qy] = a;
                init[qy] = true;
            }
        }
    }

    /// The `main` body of `cube_adversary.cpp` (called `margin_main` when the
    /// file is included by the other two kernels).
    pub fn protocol(&mut self) -> (String, i32) {
        let mut out = String::new();
        let x = self.legal();
        let v = near(&x, 3);
        let mut hd: BTreeMap<i32, i32> = BTreeMap::new();
        let mut mult: BTreeMap<(usize, i32), i32> = BTreeMap::new();
        for y in &v {
            let d = h(&x, y);
            *hd.entry(d).or_insert(0) += 1;
            if d == 3 {
                for i in 0..24 {
                    if x[i] != y[i] {
                        *mult.entry((i, y[i])).or_insert(0) += 1;
                    }
                }
            }
        }
        let mut l = 0;
        for c in mult.values() {
            l = l.max(*c);
        }
        out.push_str("ball3:");
        for (k, c) in hd.iter() {
            out.push_str(&format!(" d{}={}", k, c));
        }
        out.push_str(&format!(
            "  max distance-3 neighbours per (address,symbol)={}\n",
            l
        ));
        if l > 2 || *hd.get(&1).unwrap_or(&0) != 0 || *hd.get(&2).unwrap_or(&0) != 0 {
            return (out, 1);
        }
        for e in [4, 5, 6, 7, 8, 9, 10, 11, 16, 17] {
            let u = if e % 2 == 1 { 12 * e + 14 } else { 12 * e + 23 };
            let lb = 12 * (e + 1) + 5 * ((e + 1) % 2);
            out.push_str(&format!("e={} lower {} upper {} observed", e, lb, u));
            for mode in 0..5 {
                let mut mx = 0;
                for _ in 0..60 {
                    let x = self.legal();
                    mx = mx.max(self.run(&x, e, mode));
                }
                out.push_str(&format!(" m{}:{}", mode, mx));
                if mx > u {
                    out.push_str(" FAIL\n");
                    return (out, 1);
                }
            }
            out.push('\n');
        }
        out.push_str(&format!(
            "PASS runs=3000 finishS1={} finishS2={} maxRivals={}\n",
            self.s1, self.s2, self.maxriv
        ));
        let code = i32::from(self.maxriv > 2);
        (out, code)
    }
}

/// Stdout of the reference program and its exit code.
pub fn run() -> (String, i32) {
    Ctx::new().protocol()
}
