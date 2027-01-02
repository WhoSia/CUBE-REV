//! Port of `scripts/cuberev-observation/audit_r030_binary_conflict.cpp`.
//! Raw binary response partitions: independent of the cube and JS quotient.

use std::collections::HashMap;

const INF: i32 = 100_000_000;

struct Audit {
    k: i32,
    n: i32,
    dummy: u64,
    full: u64,
    favored: u64,
    ones: Vec<u64>,
    memo: Vec<Vec<HashMap<u64, i32>>>,
    feasible_memo: Vec<HashMap<u64, bool>>,
}

impl Audit {
    fn new(bits: i32) -> Self {
        let k = bits;
        let n = 1i32 << k;
        let dummy = 1u64 << n;
        let full = (dummy << 1) - 1;
        let favored = (dummy - 1) & !1u64;
        let mut ones = Vec::new();
        for a in 1..n {
            let mut b = dummy;
            for x in 0..n {
                if (a & x).count_ones() % 2 == 1 {
                    b |= 1u64 << x;
                }
            }
            ones.push(b);
        }
        Self {
            k,
            n,
            dummy,
            full,
            favored,
            ones,
            memo: (0..7).map(|_| (0..8).map(|_| HashMap::new()).collect()).collect(),
            feasible_memo: (0..7).map(|_| HashMap::new()).collect(),
        }
    }

    /// `d` = exact remaining length of dummy path; `-1` = unconstrained.
    fn cost(&mut self, b: u64, h: i32, d: i32) -> i32 {
        let mut d = d;
        if b & self.dummy == 0 {
            d = -1;
        }
        if b.count_ones() <= 1 {
            return if d <= 0 { 0 } else { INF };
        }
        if h == 0 || d == 0 || d > h {
            return INF;
        }
        let key = (d + 1) as usize;
        if let Some(v) = self.memo[h as usize][key].get(&b) {
            return *v;
        }
        let mut best = INF;
        for qi in 0..self.ones.len() {
            let q = self.ones[qi];
            let yes = b & q;
            let no = b & !q;
            if yes == 0 || no == 0 {
                continue;
            }
            let c = b.count_ones() as i32
                + self.cost(no, h - 1, -1)
                + self.cost(yes, h - 1, if d < 0 { -1 } else { d - 1 });
            if c < best {
                best = c;
            }
        }
        self.memo[h as usize][key].insert(b, best);
        best
    }

    fn feasible(&mut self, b: u64, t: i32) -> bool {
        if b.count_ones() <= 1 {
            return (b & self.favored) == 0 || t <= self.k;
        }
        if t == self.k + 1 || (t >= self.k && (b & self.favored) != 0) {
            return false;
        }
        if let Some(v) = self.feasible_memo[t as usize].get(&b) {
            return *v;
        }
        for qi in 0..self.ones.len() {
            let q = self.ones[qi];
            let yes = b & q;
            let no = b & !q;
            if yes == 0 || no == 0 {
                continue;
            }
            if self.feasible(no, t + 1) && self.feasible(yes, t + 1) {
