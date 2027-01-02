//! Port of `scripts/cuberev-observation/dynamic_error_margin/margin_policy_dp.cpp`.
//! Exact worst case of read-min + common-coordinate finish in the
//! no-near-codeword abstraction (S2), N=24, for e=1..60.

use std::collections::HashMap;

const N: usize = 24;

fn v(m: Vec<i32>, r: i32, memo: &mut HashMap<(Vec<i32>, i32), i32>) -> i32 {
    if r < 0 {
        return -1_000_000;
    }
    let mut m = m;
    m.sort_unstable();
    if m[1] + m[2] > r {
        let p = r - m[0] - m[1];
        return if p < 0 { 0 } else { 2 * p + 1 };
    }
    let key = (m.clone(), r);
    if let Some(&cached) = memo.get(&key) {
        return cached;
    }
    let mut u = m.clone();
    u[0] += 1;
    let mut b = v(u, r, memo);
    if m[0] > 0 {
        let mut u = m.clone();
        u[0] -= 1;
        b = b.max(v(u, r - 1, memo));
    } else {
        b = b.max(v(m.clone(), r - 1, memo));
    }
    memo.insert(key, b + 1);
    b + 1
}

/// Stdout of the reference program and its exit code.
pub fn run() -> (String, i32) {
    let mut out = String::new();
    let mut bad = 0;
    for e in 1..=60 {
        let mut memo = HashMap::new();
        let x = v(vec![0; N], e, &mut memo);
        let l = 12 * (e + 1) + 5 * ((e + 1) % 2);
        let u = if e % 2 == 1 { 12 * e + 14 } else { 12 * e + 23 };
        let fail = x > u;
        if fail {
            bad |= 1;
        }
        out.push_str(&format!(
            "{}: {} L{} (+{}) U{}{}\n",
            e,
            x,
            l,
            x - l,
            u,
            if fail { " FAIL" } else { "" }
        ));
    }
    (out, bad)
}
