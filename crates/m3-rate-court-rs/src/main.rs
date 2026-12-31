//! Rust accelerator for the CUBE-REV three-hypothesis elimination-rate court.
//!
//! Mirrors `scripts/cuberev-observation/bounded_rate_error/m3_rate_court.py`
//! (`cost_table`, `pair_points`, `G_pair`, `Gmax`, `court_game`) with exact
//! rational arithmetic. Reads one game per stdin line and answers one line:
//!   input : N U Q  [cost R a1 b1 c1 ... ] * Q
//!   output: "REJECT" or
//!           OK t1_viol t1_checked f1_viol f1_lines f1_worst f2_viol f2_rays f2_worst def_min def_max
//! Fractions print like Python's str(Fraction): "n" when the denominator is 1.
use std::cmp::Ordering;
use std::io::{self, BufRead, Write};

const PAIRS: [(usize, usize); 3] = [(0, 1), (0, 2), (1, 2)];
const STEPS: [(i64, i64, i64); 10] = [
    (1, 0, 0),
    (0, 1, 0),
    (0, 0, 1),
    (1, 1, 0),
    (1, 0, 1),
    (0, 1, 1),
    (1, 1, 1),
    (1, -1, 0),
    (1, 0, -1),
    (0, 1, -1),
];
const MULTS: [i64; 4] = [1, 2, 4, 8];
const INF: i64 = i64::MAX / 4;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
struct Rat {
    n: i128,
    d: i128,
}

fn gcd(mut a: i128, mut b: i128) -> i128 {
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
    fn new(n: i128, d: i128) -> Rat {
        assert!(d != 0, "zero denominator");
        let (mut n, mut d) = if d < 0 { (-n, -d) } else { (n, d) };
        let g = gcd(n, d);
        if g == 0 {
            Rat { n: 0, d: 1 }
        } else {
            n /= g;
            d /= g;
            Rat { n, d }
        }
    }
    fn from(n: i128) -> Rat {
        Rat { n, d: 1 }
    }
    fn add(self, o: Rat) -> Rat {
        Rat::new(self.n * o.d + o.n * self.d, self.d * o.d)
    }
    fn sub(self, o: Rat) -> Rat {
        Rat::new(self.n * o.d - o.n * self.d, self.d * o.d)
    }
    fn mul(self, o: Rat) -> Rat {
        Rat::new(self.n * o.n, self.d * o.d)
    }
    fn div(self, o: Rat) -> Rat {
        Rat::new(self.n * o.d, self.d * o.n)
    }
    fn abs(self) -> Rat {
        Rat { n: self.n.abs(), d: self.d }
    }
    fn cmp(&self, o: &Rat) -> Ordering {
        (self.n * o.d).cmp(&(o.n * self.d))
    }
    fn to_str(&self) -> String {
        if self.d == 1 {
            self.n.to_string()
        } else {
            format!("{}/{}", self.n, self.d)
        }
    }
}

struct Q {
    cost: i64,
    replies: Vec<(i64, i64, i64)>,
}

fn idx3(i: usize, j: usize, k: usize, top: usize) -> usize {
    let s1 = top + 1;
    let s2 = s1 * s1;
    i * s2 + j * s1 + k
}

/// D on {0..top}^3 as a flat array; INF where the adversary can avoid the end.
fn cost_table(game: &[Q], top: usize) -> Vec<i64> {
    let s1 = top + 1;
    let n = s1 * s1 * s1;
    let mut d = vec![0i64; n];
    for i in 0..=top {
        for j in 0..=top {
            for k in 0..=top {
                if (i > 0) as u32 + (j > 0) as u32 + (k > 0) as u32 <= 1 {
                    continue;
                }
                let mut best = INF;
                for q in game {
                    let mut worst = 0i64;
                    for &(a, b, c) in &q.replies {
                        let ni = (i as i64 - a).max(0) as usize;
                        let nj = (j as i64 - b).max(0) as usize;
                        let nk = (k as i64 - c).max(0) as usize;
                        if ni == i && nj == j && nk == k {
                            worst = INF;
                            break;
                        }
                        let v = d[idx3(ni, nj, nk, top)];
                        if v > worst {
                            worst = v;
                        }
                    }
                    let cand = if worst >= INF { INF } else { q.cost + worst };
                    if cand < best {
                        best = cand;
                    }
                }
                d[idx3(i, j, k, top)] = best;
            }
        }
    }
    d
}

/// Corner points of the pair-rate LP (mirrors pair_rate.corners).
fn corners(q: &[(i64, i64)], c: i64) -> Vec<(Rat, Rat)> {
    if q.iter().any(|&(a, b)| a == 0 && b == 0) {
        return Vec::new();
    }
    let mut lines: Vec<((i64, i64), Rat)> = q.iter().map(|&(a, b)| ((a, b), Rat::from(c as i128))).collect();
    lines.push(((1, 0), Rat::from(0)));
    lines.push(((0, 1), Rat::from(0)));
    let mut out: Vec<(Rat, Rat)> = Vec::new();
    for i in 0..lines.len() {
        let (u, a) = lines[i];
        for j in 0..i {
            let (v, b) = lines[j];
            let det = u.0 * v.1 - u.1 * v.0;
            if det != 0 {
                let det_r = Rat::from(det as i128);
                let x = a.mul(Rat::from(v.1 as i128)).sub(b.mul(Rat::from(u.1 as i128))).div(det_r);
                let y = b.mul(Rat::from(u.0 as i128)).sub(a.mul(Rat::from(v.0 as i128))).div(det_r);
                if x.n >= 0 && y.n >= 0 {
                    let c_rat = Rat::from(c as i128);
                    let ok = q.iter().all(|&(w0, w1)| {
                        x.mul(Rat::from(w0 as i128))
                            .add(y.mul(Rat::from(w1 as i128)))
                            .cmp(&c_rat)
                            != Ordering::Less
                    });
                    if ok && !out.contains(&(x, y)) {
                        out.push((x, y));
                    }
                }
            }
        }
    }
    out
}

fn pair_points(game: &[Q]) -> [Vec<Vec<(Rat, Rat)>>; 3] {
    let mut out: [Vec<Vec<(Rat, Rat)>>; 3] = [Vec::new(), Vec::new(), Vec::new()];
    for (pi, &(p0, p1)) in PAIRS.iter().enumerate() {
        let mut pts: Vec<Vec<(Rat, Rat)>> = Vec::new();
        for q in game {
            let mut proj: Vec<(i64, i64)> = q.replies.iter().map(|r| {
                let a = [r.0, r.1, r.2];
                (a[p0], a[p1])
            }).collect();
            proj.sort();
            proj.dedup();
            let p = corners(&proj, q.cost);
            if !p.is_empty() {
                pts.push(p);
            }
        }
        out[pi] = pts;
    }
    out
}

fn g_pair(pts: &[Vec<(Rat, Rat)>], s: (Rat, Rat)) -> Option<Rat> {
    let mut best: Option<Rat> = None;
    for p in pts {
        for &(x, y) in p {
            let v = x.mul(s.0).add(y.mul(s.1));
            best = Some(match best {
                None => v,
                Some(b) => {
                    if v.cmp(&b) == Ordering::Less {
                        v
                    } else {
                        b
                    }
                }
            });
        }
    }
    best
}

fn g_max(pp: &[Vec<Vec<(Rat, Rat)>>; 3], r: [i64; 3]) -> Option<Rat> {
    let mut best: Option<Rat> = None;
    for (pi, &(p0, p1)) in PAIRS.iter().enumerate() {
        let s = (Rat::from(r[p0] as i128), Rat::from(r[p1] as i128));
        let v = g_pair(&pp[pi], s)?; // INF -> max is INF
        best = Some(match best {
            None => v,
            Some(b) => {
                if v.cmp(&b) == Ordering::Greater {
                    v
                } else {
                    b
                }
            }
        });
    }
    best
}

struct Res {
    t1_viol: u64,
    t1_checked: u64,
    f1_viol: u64,
    f1_lines: u64,
    f1_worst: Rat,
    f2_viol: u64,
    f2_rays: u64,
    f2_worst: Rat,
    def_min: Option<Rat>,
    def_max: Option<Rat>,
}

fn court_game(game: &[Q], n_hyp: u64, u: i64, top: usize) -> Option<Res> {
    let d = cost_table(game, top);
    let pp = pair_points(game);
    let c_max = game.iter().map(|q| q.cost).max().unwrap();
    let k_const = c_max * (3 + (n_hyp as i64) * u);
    if d[idx3(top, top, top, top)] >= INF {
        return None;
    }
    let half = Rat::new((n_hyp as i128) * (u as i128), 2);
    let mut res = Res {
        t1_viol: 0,
        t1_checked: 0,
        f1_viol: 0,
        f1_lines: 0,
        f1_worst: Rat::from(-1_000_000_000),
        f2_viol: 0,
        f2_rays: 0,
        f2_worst: Rat::from(-1_000_000_000),
        def_min: None,
        def_max: None,
    };
    for i in 1..=top {
        for j in 1..=top {
            for k in 1..=top {
                let dv = d[idx3(i, j, k, top)];
                if dv >= INF {
                    continue;
                }
                let r = [i as i64, j as i64, k as i64];
                if let Some(g) = g_max(&pp, r) {
                    let x = Rat::from(dv as i128).sub(g).div(Rat::from(c_max as i128));
                    res.def_min = Some(match res.def_min {
                        None => x,
                        Some(m) => {
                            if x.cmp(&m) == Ordering::Less {
                                x
                            } else {
                                m
                            }
                        }
                    });
                    res.def_max = Some(match res.def_max {
                        None => x,
                        Some(m) => {
                            if x.cmp(&m) == Ordering::Greater {
                                x
                            } else {
                                m
                            }
                        }
                    });
                }
                let d_rat = Rat::from(dv as i128);
                for (pi, &(p0, p1)) in PAIRS.iter().enumerate() {
                    let sy = |y: usize| -> Rat {
                        let v = Rat::from(r[y] as i128).sub(Rat::from(1)).sub(half);
                        if v.n < 0 {
                            Rat::from(0)
                        } else {
                            v
                        }
                    };
                    let s = (sy(p0), sy(p1));
                    if let Some(gp) = g_pair(&pp[pi], s) {
                        if gp.n > 0 {
                            res.t1_checked += 1;
                            if d_rat.cmp(&gp) != Ordering::Greater {
                                res.t1_viol += 1;
                            }
                        }
                    }
                }
            }
        }
    }
    for &(h0, h1, h2) in STEPS.iter() {
        for &m in MULTS.iter() {
            for i in 1..=top {
                for j in 1..=top {
                    for k in 1..=top {
                        let lo0 = i as i64 - m * h0;
                        let lo1 = j as i64 - m * h1;
                        let lo2 = k as i64 - m * h2;
                        let hi0 = i as i64 + m * h0;
                        let hi1 = j as i64 + m * h1;
                        let hi2 = k as i64 + m * h2;
                        if lo0 < 1 || lo1 < 1 || lo2 < 1 || hi0 < 1 || hi1 < 1 || hi2 < 1 || hi0 > top as i64 || hi1 > top as i64 || hi2 > top as i64 {
                            continue;
                        }
                        let a = d[idx3(lo0 as usize, lo1 as usize, lo2 as usize, top)];
                        let b = d[idx3(hi0 as usize, hi1 as usize, hi2 as usize, top)];
                        let c = d[idx3(i, j, k, top)];
                        if a >= INF || b >= INF || c >= INF {
                            continue;
                        }
                        let defect = Rat::from(a as i128 + b as i128 - 2 * c as i128);
                        res.f1_lines += 1;
                        let q = defect.div(Rat::from(c_max as i128));
                        if q.cmp(&res.f1_worst) == Ordering::Greater {
                            res.f1_worst = q;
                        }
                        if defect.cmp(&Rat::from((2 * k_const) as i128)) == Ordering::Greater {
                            res.f1_viol += 1;
                        }
                    }
                }
            }
        }
    }
    for d0 in 1..=3i64 {
        for d1 in 1..=3i64 {
            for d2 in 1..=3i64 {
                if gcd(gcd(d0 as i128, d1 as i128), d2 as i128) != 1 {
                    continue;
                }
                if 8 * d0.max(d1).max(d2) > top as i64 {
                    continue;
                }
                let a = d[idx3((8 * d0) as usize, (8 * d1) as usize, (8 * d2) as usize, top)];
                let b = d[idx3((4 * d0) as usize, (4 * d1) as usize, (4 * d2) as usize, top)];
                if a >= INF || b >= INF {
                    continue;
                }
                let gap = Rat::new(a as i128, 8).sub(Rat::new(b as i128, 4)).abs();
                res.f2_rays += 1;
                let q = gap.div(Rat::from(c_max as i128));
                if q.cmp(&res.f2_worst) == Ordering::Greater {
                    res.f2_worst = q;
                }
                if gap.cmp(&Rat::new(k_const as i128, 4)) == Ordering::Greater {
                    res.f2_viol += 1;
                }
            }
        }
    }
    Some(res)
}

fn parse_line(line: &str) -> (u64, i64, Vec<Q>) {
    let t: Vec<i64> = line
        .split_whitespace()
        .map(|x| x.parse::<i64>().expect("integer token"))
        .collect();
    let n_hyp = t[0] as u64;
    let u = t[1];
    let q_count = t[2] as usize;
    let mut pos = 3;
    let mut game = Vec::with_capacity(q_count);
    for _ in 0..q_count {
        let cost = t[pos];
        let r_count = t[pos + 1] as usize;
        pos += 2;
        let mut replies = Vec::with_capacity(r_count);
        for _ in 0..r_count {
            replies.push((t[pos], t[pos + 1], t[pos + 2]));
            pos += 3;
        }
        game.push(Q { cost, replies });
    }
    (n_hyp, u, game)
}

fn main() {
    let top: usize = std::env::args()
        .nth(1)
        .map(|x| x.parse().expect("top"))
        .unwrap_or(24);
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in stdin.lock().lines() {
        let line = line.expect("stdin line");
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let (n_hyp, u, game) = parse_line(line);
        match court_game(&game, n_hyp, u, top) {
            None => writeln!(out, "REJECT").unwrap(),
            Some(r) => {
                let dm = r.def_min.map(|x| x.to_str()).unwrap_or_else(|| "-".to_string());
                let dx = r.def_max.map(|x| x.to_str()).unwrap_or_else(|| "-".to_string());
                writeln!(
                    out,
                    "OK {} {} {} {} {} {} {} {} {} {}",
                    r.t1_viol,
                    r.t1_checked,
                    r.f1_viol,
                    r.f1_lines,
                    r.f1_worst.to_str(),
                    r.f2_viol,
                    r.f2_rays,
                    r.f2_worst.to_str(),
                    dm,
                    dx
                )
                .unwrap();
            }
        }
        out.flush().unwrap();
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn corners_two_kink_anchor() {
        let c0 = corners(&[(2, 0), (0, 1)], 1);
        assert_eq!(c0, vec![(Rat::new(1, 2), Rat::new(1, 1))]);
        let c1 = corners(&[(1, 0), (0, 2)], 1);
        assert_eq!(c1, vec![(Rat::new(1, 1), Rat::new(1, 2))]);
    }

    #[test]
    fn cost_table_and_court_run() {
        let game = vec![Q { cost: 1, replies: vec![(1, 1, 1)] }];
        let d = cost_table(&game, 24);
        assert!(d[idx3(24, 24, 24, 24)] < INF);
        assert_eq!(d[idx3(1, 1, 1, 24)], 1);
        assert_eq!(d[idx3(5, 5, 5, 24)], 5);
        let r = court_game(&game, 1, 1, 24).expect("finite");
        assert_eq!(r.t1_viol, 0);
        assert!(r.f1_lines > 0);
    }
}
