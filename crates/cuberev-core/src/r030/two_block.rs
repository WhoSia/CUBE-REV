//! Port of `scripts/cuberev-observation/audit_r030_two_block.cpp`.
//! Exact two-block incidence aggregation over the fixed certificate family.

use super::fixed_certificate_masks::classify_mask;
use super::kernel_util::EDGES;
use std::collections::BTreeMap;

type H = [i32; 6];
type I = i64;

#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Debug)]
struct Action {
    completed: H,
    blank: i32,
}

#[derive(Clone, Copy)]
struct Rat {
    p: I,
    q: I,
}

impl Default for Rat {
    fn default() -> Self {
        Rat { p: 0, q: 1 }
    }
}

fn gcd_i64(mut a: I, mut b: I) -> I {
    a = a.abs();
    b = b.abs();
    while b != 0 {
        let t = a % b;
        a = b;
        b = t;
    }
    a
}

impl Rat {
    fn new(x: I, y: I) -> Rat {
        assert!(y > 0);
        let g = gcd_i64(x, y);
        Rat { p: x / g, q: y / g }
    }
    fn add(self, b: Rat) -> Rat {
        let g = gcd_i64(self.q, b.q);
        Rat::new(
            self.p * (b.q / g) + b.p * (self.q / g),
            self.q / g * b.q,
        )
    }
    fn lt(self, b: Rat) -> bool {
        self.p * b.q < b.p * self.q
    }
}

fn color(j: usize, s: i32) -> usize {
    if s != 0 {
        EDGES[j].1
    } else {
        EDGES[j].0
    }
}

fn choose(n: i32, k: i32) -> i32 {
    if k < 0 || k > n {
        return 0;
    }
    let mut r = 1i32;
    for i in 1..=k {
        r = r * (n - i + 1) / i;
    }
    r
}

/// C++ ostream default (`printf("%g")`, precision 6).
fn fmt_g6(x: f64) -> String {
    if x == 0.0 {
        return "0".to_string();
    }
    let exp = x.abs().log10().floor() as i32;
    if exp < -4 || exp >= 6 {
        let s = format!("{:.*e}", 5, x);
        let (mant, e) = s.split_once('e').unwrap();
        let ev: i32 = e.parse().unwrap();
        format!(
            "{}e{}{:02}",
            trim_zeros(mant),
            if ev < 0 { "-" } else { "+" },
            ev.abs()
        )
    } else {
        trim_zeros(&format!("{:.*}", (5 - exp) as usize, x))
    }
}

fn trim_zeros(s: &str) -> String {
    if s.contains('.') {
        s.trim_end_matches('0').trim_end_matches('.').to_string()
    } else {
        s.to_string()
    }
}

/// Independent conditional raw response partition: no certificate predicate or quotient.
fn raw_conditional(h: &H, a: &Action) -> (I, I) {
    let mut colors: Vec<i32> = Vec::new();
    let mut query: Vec<i32> = Vec::new();
    for c in 0..6 {
        for j in 0..h[c] {
            if j < a.completed[c] {
                query.push(2 * colors.len() as i32 + 1);
            }
            colors.push(c as i32);
        }
    }
    assert_eq!(colors.len(), 11);
    for side in 0..2 {
        if (a.blank >> side) & 1 != 0 {
            query.push(22 + side);
        }
    }
    assert_eq!(query.len(), 6);
    let mut labels = [0usize; 12];
    let mut sides = [0i32; 12];
    let mut counts: BTreeMap<u32, I> = BTreeMap::new();
    let mut total: I = 0;
    raw_conditional_visit(
        0, 0, 0, 0, &colors, &query, &mut labels, &mut sides, &mut counts, &mut total,
    );
    let mut good: I = 0;
    for &n in counts.values() {
        good += (n == 1) as I;
    }
    (good, total)
}

#[allow(clippy::too_many_arguments)]
fn raw_conditional_visit(
    row: usize,
    used: u32,
    flip: i32,
    sign: i32,
    colors: &[i32],
    query: &[i32],
    labels: &mut [usize; 12],
    sides: &mut [i32; 12],
    counts: &mut BTreeMap<u32, I>,
    total: &mut I,
) {
    if row == 11 {
        let j = (!used & 4095).trailing_zeros() as usize;
        labels[11] = j;
        sides[11] = flip;
        let sign = sign ^ ((used >> (j + 1)).count_ones() & 1) as i32;
        let mut key = sign as u32;
        for &q in query {
            let qi = q as usize;
            key = 6 * key
                + color(labels[qi / 2], sides[qi / 2] ^ (qi as i32 % 2)) as u32;
        }
        *counts.entry(key).or_insert(0) += 1;
        *total += 1;
        return;
    }
    for j in 0..12 {
        if (used >> j) & 1 == 0 {
            for side in 0..2 {
                if color(j, side) == colors[row] as usize {
                    labels[row] = j;
                    sides[row] = side;
                    let next_sign = sign ^ ((used >> (j + 1)).count_ones() & 1) as i32;
                    raw_conditional_visit(
                        row + 1,
                        used | (1 << j),
                        flip ^ side,
                        next_sign,
                        colors,
                        query,
                        labels,
                        sides,
                        counts,
                        total,
                    );
                }
            }
        }
    }
}

#[allow(clippy::too_many_arguments)]
fn incidence_visit(
    j: usize,
    parity: i32,
    h: &mut H,
    k: &mut H,
    m: u32,
    blank: usize,
    t: i32,
