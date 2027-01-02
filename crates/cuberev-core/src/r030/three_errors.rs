//! Port of `scripts/cuberev-observation/exact_changing_errors/three_errors.cpp`.
//! Three changing errors: exhaustive adversary against the two-scan policy
//! (bound 2N) on small codes, plus the same policy on the 24-frame cube code
//! against random and targeted adversaries (bound 48).

use super::cube_adversary::{h as hd_w, near, Ctx};
use super::frame_rng::Mt19937;
use std::collections::BTreeSet;

/// Live word, errors left.
#[derive(Clone)]
struct L {
    x: Vec<i32>,
    r: i32,
}

fn hd(a: &[i32], b: &[i32]) -> i32 {
    (0..a.len()).filter(|&i| a[i] != b[i]).count() as i32
}

fn word(v: usize, n: usize, q: usize) -> Vec<i32> {
    let mut x = vec![0i32; n];
    let mut u = v;
    for xi in x.iter_mut() {
        *xi = (u % q) as i32;
        u /= q;
    }
    x
}

fn upd(l: &[L], i: usize, a: i32) -> Vec<L> {
    let mut o = Vec::new();
    for y in l {
        let r = y.r - i32::from(y.x[i] != a);
        if r >= 0 {
            o.push(L { x: y.x.clone(), r });
        }
    }
    o
}

enum Reply {
    None,
    Cube { wv: Vec<i32>, m: i32 },
}

struct Game {
    n: usize,
    reply: Reply,
}

impl Game {
    /// `-1`: a symbol shown by no live word. A set reply returns one symbol.
    fn opts(&mut self, g2: &mut Mt19937, l: &[L], i: usize) -> Vec<i32> {
        if let Reply::Cube { wv, m } = &self.reply {
            if *m < 4 {
                for y in l {
                    if y.x[i] == wv[i] {
                        return vec![wv[i]];
                    }
                }
            }
            let k = (g2.next_u32() as usize) % l.len();
            return vec![l[k].x[i]];
        }
        let mut s = BTreeSet::new();
        for y in l {
            s.insert(y.x[i]);
        }
        for y in l {
            if y.r > 0 {
                s.insert(-1);
                break;
            }
        }
        s.into_iter().collect()
    }

    fn duel(&mut self, g2: &mut Mt19937, l: &[L]) -> i32 {
        if l.len() <= 1 {
            return 0;
        }
        let mut i = 0usize;
        while l[0].x[i] == l[1].x[i] {
            i += 1;
        }
        let mut b = 0;
        for a in self.opts(g2, l, i) {
            let o = upd(l, i, a);
            if o.is_empty() {
                continue;
            }
            b = b.max(1 + self.duel(g2, &o));
        }
        b
    }

    fn scan(&mut self, g2: &mut Mt19937, l: &[L], mut c: Vec<i32>) -> i32 {
        if l.len() <= 1 {
            return 0;
        }
        if c.is_empty() {
            print!("scan left {}\n", l.len());
            std::process::exit(1);
        }
        let i = c.pop().unwrap() as usize;
        let mut b = 0;
        for a in self.opts(g2, l, i) {
            let o = upd(l, i, a);
            if o.is_empty() {
                continue;
            }
            let v = self.scan(g2, &o, c.clone());
            b = b.max(1 + v);
        }
        b
    }

    /// `w` is a codeword: read `c` (all but p,q and one more) while answers
    /// agree with `w`; at the first deviation confirm it twice, then scan the
    /// rest except p,q.
    #[allow(clippy::too_many_arguments)]
    fn legal(
        &mut self,
        g2: &mut Mt19937,
        l: &[L],
        w: &[i32],
        mut c: Vec<i32>,
        _p: i32,
        _q: i32,
        third: i32,
    ) -> i32 {
        if l.len() <= 1 {
            return 0;
        }
        if c.is_empty() {
            std::process::exit(2);
        }
        let i = c.pop().unwrap() as usize;
        let mut b = 0;
        for a in self.opts(g2, l, i) {
            let o = upd(l, i, a);
            if o.is_empty() {
                continue;
            }
            let v = if a == w[i] {
                self.legal(g2, &o, w, c.clone(), _p, _q, third)
            } else if o.len() <= 1 {
                0
            } else {
                let mut b2 = 0;
                for a2 in self.opts(g2, &o, i) {
                    let o2 = upd(&o, i, a2);
                    if o2.is_empty() {
                        continue;
                    }
                    let v2 = if a2 != a {
                        if o2.len() > 1 {
                            std::process::exit(3);
                        }
                        0
                    } else if o2.len() <= 1 {
                        0
                    } else {
                        let mut b3 = 0;
                        for a3 in self.opts(g2, &o2, i) {
                            let o3 = upd(&o2, i, a3);
                            if o3.is_empty() {
                                continue;
                            }
                            let v3 = if a3 != a {
                                if o3.len() > 1 {
                                    std::process::exit(3);
                                }
                                0
                            } else {
                                let mut r = c.clone();
                                r.push(third);
                                self.scan(g2, &o3, r)
                            };
                            b3 = b3.max(1 + v3);
                        }
                        b3
                    };
                    b2 = b2.max(1 + v2);
                }
                b2
            };
            b = b.max(1 + v);
        }
        b
    }

    /// After the first scan `w`.
    fn second(&mut self, g2: &mut Mt19937, l: &[L], w: &[i32]) -> i32 {
        if l.len() <= 1 {
            return 0;
        }
        let mut xi: Option<usize> = None;
        for (idx, y) in l.iter().enumerate() {
            if hd(&y.x, w) <= 1 {
                xi = Some(idx);
            }
        }
        let all: Vec<i32> = (0..self.n as i32).collect();
        let xi = match xi {
            None => return self.scan(g2, l, all),
            Some(i) => i,
        };
        if l[xi].x[..] == *w {
            for a in 0..self.n {
                for b in a + 1..self.n {
                    let mut sup = false;
                    for y in l {
                        if hd(&y.x, w) == 3 && y.x[a] != w[a] && y.x[b] != w[b] {
                            sup = true;
                        }
                    }
                    if !sup {
                        let mut r = Vec::new();
                        let mut third = -1;
                        for i in 0..self.n {
                            if i != a && i != b {
                                if third < 0 {
                                    third = i as i32;
                                } else {
                                    r.push(i as i32);
                                }
                            }
                        }
                        return self.legal(g2, l, w, r, a as i32, b as i32, third);
                    }
                }
            }
            return 1000;
        }
        let mut j = 0usize;
        while l[xi].x[j] == w[j] {
            j += 1;
        }
        let mut bj = 0;
        for a in self.opts(g2, l, j) {
            let o = upd(l, j, a);
            if o.is_empty() {
                continue;
            }
            let v = if a != w[j] {
                self.duel(g2, &o)
            } else {
                let mut bo = 0;
                for bb in self.opts(g2, &o, j) {
                    let p = upd(&o, j, bb);
                    if p.is_empty() {
                        continue;
                    }
                    let v2 = if bb != w[j] {
                        self.duel(g2, &p)
                    } else {
                        let mut i: i32 = -1;
                        for t in 0..self.n as i32 {
                            if i < 0 && t != j as i32 {
                                let mut ok = true;
                                for y in &p {
                                    if hd(&y.x, w) == 2 && y.x[t as usize] != w[t as usize] {
                                        ok = false;
                                    }
                                }
                                if ok {
                                    i = t;
                                }
                            }
                        }
                        if i < 0 {
                            1000
                        } else {
                            let mut r = Vec::new();
                            for t in 0..self.n as i32 {
                                if t != j as i32 && t != i {
                                    r.push(t);
                                }
                            }
                            self.scan(g2, &p, r)
                        }
                    };
                    bo = bo.max(1 + v2);
                }
                bo
            };
            bj = bj.max(1 + v);
        }
        bj
    }
}

/// Stdout of the reference program and its exit code.
pub fn run() -> (String, i32) {
    let mut g2 = Mt19937::new(33);
    let mut out = String::new();
    let mut tests = 0;
    let mut skipped = 0;
    let configs: [[usize; 2]; 9] = [
        [6, 2],
        [7, 2],
        [8, 2],
        [9, 2],
        [6, 3],
        [7, 3],
        [8, 3],
        [6, 4],
        [6, 5],
    ];
    for cfg in configs {
        for t in 0..8 {
            let (n, q) = (cfg[0], cfg[1]);
            let tmax = q.pow(n as u32);
            let mut order: Vec<usize> = (0..tmax).collect();
            g2.shuffle_libstdcxx(&mut order);
            let cap: usize = if t < 2 {
                1 << 20
            } else {
                3 + (g2.next_u32() % 8) as usize
            };
            let mut code: Vec<Vec<i32>> = Vec::new();
            for v in order {
                let x = word(v, n, q);
                let ok = code.iter().all(|y| hd(&x, y) >= 3);
                if ok {
                    code.push(x);
                }
                if code.len() >= cap {
                    break;
                }
            }
            let (mut lam, mut worst) = (0i32, 0i32);
            let mut lives: Vec<Vec<L>> = Vec::new();
            let mut ws: Vec<Vec<i32>> = Vec::new();
            for v in 0..tmax {
                let w = word(v, n, q);
                let mut l: Vec<L> = Vec::new();
                let (mut nr, mut two) = (0, 0);
                for y in &code {
                    let d = hd(y, &w);
                    if d <= 1 {
                        nr += 1;
                    }
                    if d == 2 {
                        two += 1;
                    }
                    if d <= 3 {
                        l.push(L {
                            x: y.clone(),
                            r: 3 - d,
                        });
                    }
                }
                if nr > 0 {
                    lam = lam.max(two);
                }
                lives.push(l);
                ws.push(w);
            }
            let mut pairs = true;
            for x in &code {
                let mut free = false;
                let mut a = 0;
                while a < n && !free {
                    let mut b = a + 1;
                    while b < n && !free {
                        let mut sup = false;
                        for y in &code {
                            if hd(x, y) == 3 && x[a] != y[a] && x[b] != y[b] {
                                sup = true;
                            }
                        }
                        free = !sup;
                        b += 1;
                    }
                    a += 1;
                }
                pairs &= free;
            }
            if 2 * lam + 2 > n as i32 || !pairs {
                skipped += 1;
                continue;
            }
            let mut game = Game {
                n,
                reply: Reply::None,
            };
            for i in 0..ws.len() {
                worst = worst.max(game.second(&mut g2, &lives[i], &ws[i]));
            }
            let ok = worst <= n as i32;
            out.push_str(&format!(
                "n{} q{} |C|{} Lam{} second-stage worst {} bound {} {}\n",
                n,
                q,
                code.len(),
                lam,
                worst,
                n,
                if ok { "ok" } else { "FAIL" }
            ));
            if !ok {
                return (out, 1);
            }
            tests += 1;
        }
    }
    out.push_str(&format!(
        "small codes PASS {} (outside the hypotheses: {})\n",
        tests, skipped
    ));
    {
        let c: Vec<Vec<i32>> = vec![
            vec![0, 0, 0, 0, 0, 0, 0, 0],
            vec![0, 0, 0, 0, 1, 1, 1, 0],
            vec![0, 0, 0, 0, 1, 2, 0, 1],
            vec![0, 0, 0, 0, 1, 0, 2, 2],
        ];
        let mut game = Game {
            n: 8,
            reply: Reply::None,
        };
        let l: Vec<L> = c
            .iter()
            .map(|y| L {
                x: y.clone(),
                r: 3 - hd(y, &c[0]),
            })
            .collect();
        let v = game.second(&mut g2, &l, &c[0]);
        out.push_str(&format!(
            "ternary regression code: second-stage worst {} bound 8 {}\n",
            v,
            if v <= 8 { "ok" } else { "FAIL" }
        ));
        if v > 8 {
            return (out, 1);
        }
    }
    let mut mx = 0;
    let mut kinds: [i64; 4] = [0; 4];
    let mut cctx = Ctx::new();
    for t in 0..900 {
        let x = cctx.legal();
        let mut w = x;
        let d = t % 4;
        let mut p: Vec<usize> = (0..24).collect();
        g2.shuffle_libstdcxx(&mut p);
        if d == 2 && t % 8 < 4 {
            for i in 0..24 {
                for k in 0..i {
                    if i / 2 != k / 2 && x[i ^ 1] / 6 == x[k ^ 1] / 6 && g2.next_u32() % 20 == 0 {
                        w = x;
                        w.swap(i, k);
                        w[i] = w[i] / 6 * 6 + x[i] % 6;
                        w[k] = w[k] / 6 * 6 + x[k] % 6;
                    }
                }
            }
        } else {
            for i in 0..d {
                let idx = p[i];
                w[idx] = (x[idx] + 1 + (g2.next_u32() % 35) as i32) % 36;
            }
        }
        let l: Vec<L> = near(&w, 3)
            .into_iter()
            .map(|y| {
                let d = hd_w(&y, &w);
                L {
                    x: y.to_vec(),
                    r: 3 - d,
                }
            })
            .collect();
        let wv: Vec<i32> = w.to_vec();
        let mut nr = false;
        for y in &l {
            nr |= y.r >= 2;
        }
        kinds[usize::from(!nr)] += 1;
        for m in 0..12 {
            let mut game = Game {
                n: 24,
                reply: Reply::Cube { wv: wv.clone(), m },
            };
            mx = mx.max(game.second(&mut g2, &l, &wv));
        }
    }
    let pass = mx <= 24;
    out.push_str(&format!(
        "cube: 900 first scans ({} with a codeword within distance 1), 12 adversaries each, worst total {} bound 48 {}\n",
        kinds[0],
        24 + mx,
        if pass { "PASS" } else { "FAIL" }
    ));
    let code = i32::from(mx > 24);
    (out, code)
}
