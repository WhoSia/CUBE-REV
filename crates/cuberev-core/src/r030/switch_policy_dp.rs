//! Port of `scripts/cuberev-observation/exact_changing_errors/switch_policy_dp.cpp`.
//! Exact worst case of the switched margin policy in the no-near-codeword
//! abstraction, N=24, with cube tail 17, for e=2..80.

use std::collections::HashMap;

const N: usize = 24;
const TAU: i32 = 17;

struct Switch {
    k: i32,
    odd: i32,
    e: i32,
    memo: HashMap<(Vec<i32>, i32), i32>,
}

impl Switch {
    fn v(&mut self, m: Vec<i32>, r: i32) -> i32 {
        if r < 0 {
            return -1_000_000;
        }
        let mut m = m;
        m.sort_unstable();
        if m[1] + m[2] > r {
            let p = r - m[0] - m[1];
            return if p < 0 { 0 } else { 2 * p + 1 };
        }
        if m[0] == self.k && m[N - 1] == self.k {
            let b = self.e - r;
            if b == 0 {
                return if self.odd != 0 { N as i32 } else { TAU };
            }
            if b == 1 && self.odd != 0 {
                return TAU;
            }
            panic!("abort: unexpected switch state");
        }
        if m[N - 1] > self.k {
            panic!("abort: margin above k before the switch");
        }
        let key = (m.clone(), r);
        if let Some(&cached) = self.memo.get(&key) {
            return cached;
        }
        let mut u = m.clone();
        u[0] += 1;
        let mut best = self.v(u, r);
        if m[0] > 0 {
            let mut u = m.clone();
            u[0] -= 1;
            best = best.max(self.v(u, r - 1));
        } else {
            best = best.max(self.v(m.clone(), r - 1));
        }
        self.memo.insert(key, best + 1);
        best + 1
    }
}

/// Stdout of the reference program and its exit code.
pub fn run() -> (String, i32) {
    let mut out = String::new();
    let mut bad = 0;
    for e in 2..=80 {
        let mut sw = Switch {
            k: e / 2,
            odd: e % 2,
            e,
            memo: HashMap::new(),
        };
        let x = sw.v(vec![0; N], e);
        let l = 12 * (e + 1) + 5 * ((e + 1) % 2);
        if x != l {
            bad += 1;
            out.push_str(&format!("e={} value {} L {} FAIL\n", e, x, l));
        }
    }
    out.push_str(&format!(
        "e=2..80 value equals L(e): {}\n",
        if bad != 0 { "FAIL" } else { "PASS" }
    ));
    (out, bad)
}
