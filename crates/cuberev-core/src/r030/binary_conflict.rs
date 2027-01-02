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
                self.feasible_memo[t as usize].insert(b, true);
                return true;
            }
        }
        self.feasible_memo[t as usize].insert(b, false);
        false
    }

    fn basis_witness(&self, y: i32) {
        let k = self.k;
        let n = self.n;
        let mut basis: Vec<i32> = Vec::new();
        let mut piv = vec![0i32; k as usize];
        for a in 1..n {
            if (a & y).count_ones() % 2 == 1 {
                let mut v = a;
                for j in (0..k).rev() {
                    if v & (1 << j) != 0 {
                        if piv[j as usize] != 0 {
                            v ^= piv[j as usize];
                        } else {
                            piv[j as usize] = v;
                            basis.push(a);
                            break;
                        }
                    }
                }
            }
        }
        assert_eq!(basis.len() as i32, k);
        let mut buckets = vec![0u64; n as usize];
        for x in 0..=n {
            let mut r = 0;
            for j in 0..k {
                if x == n || (basis[j as usize] & x).count_ones() % 2 == 1 {
                    r |= 1 << j;
                }
            }
            buckets[r as usize] |= 1u64 << x;
        }
        for r in 0..n - 1 {
            assert_eq!(buckets[r as usize].count_ones(), 1);
        }
        assert_eq!(buckets[(n - 1) as usize], self.dummy | (1u64 << y));
        let mut split = false;
        for q in &self.ones {
            if (*q & buckets[(n - 1) as usize]).count_ones() == 1 {
                split = true;
            }
        }
        assert!(split);
    }
}

pub fn run() -> String {
    let mut out = String::new();
    let mut witnesses = 0;
    let mut deadlines = 0;
    for k in 2..=5 {
        let n = 1i32 << k;
        let mut a = Audit::new(k);
        let base = k * (n + 1);
        assert_eq!(a.cost(a.full, k, -1), INF);
        assert_eq!(a.cost(a.full, k + 1, -1), base + 2);
        assert!(!a.feasible(a.full, 0));
        for y in 1..n {
            a.basis_witness(y);
            witnesses += 1;
        }
        out.push_str(&format!(
            "k={k} states={} forbidden={} optimum={} forced_dummy_costs=",
            n + 1,
            n - 1,
            base + 2
        ));
        assert!(a.cost(a.full, k + 1, 1) == INF && a.cost(a.full, k + 1, 2) == INF);
        for d in 3..=k + 1 {
            let expected = base + d - k + (1 << (k - d + 1));
            assert_eq!(a.cost(a.full, k + 1, d), expected);
            deadlines += 1;
            out.push_str(&format!("{d}:{expected} "));
        }
        out.push('\n');
    }
    out.push_str(&format!(
        "PASS: {witnesses} omitted-target witnesses; {deadlines} exact dummy-depth costs\n"
    ));
    out
}
