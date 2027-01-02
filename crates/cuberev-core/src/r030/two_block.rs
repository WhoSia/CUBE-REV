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
