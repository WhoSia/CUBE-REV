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
    incidence: &mut BTreeMap<H, BTreeMap<Action, I>>,
    pairs: &mut [i64; 4],
) {
    if j == 12 {
        let mut b = ((m >> (2 * blank)) & 3) as i32;
        if b == 1 || b == 2 {
            if parity != 0 {
                b = 3 - b;
            }
        }
        *incidence
            .entry(*h)
            .or_default()
            .entry(Action { completed: *k, blank: b })
            .or_insert(0) += 1;
        pairs[t as usize] += 1;
        return;
    }
    if j == blank {
        incidence_visit(j + 1, parity, h, k, m, blank, t, incidence, pairs);
        return;
    }
    let z = (m >> (2 * j)) & 3;
    for s in 0..2 {
        if (z >> s) & 1 != 0 {
            let c = color(j, s);
            h[c] += 1;
            if z == 3 {
                k[c] += 1;
            }
            incidence_visit(j + 1, parity ^ s, h, k, m, blank, t, incidence, pairs);
            h[c] -= 1;
            if z == 3 {
                k[c] -= 1;
            }
        }
    }
}

pub fn run() -> String {
    let mut prefix: BTreeMap<H, I> = BTreeMap::new();
    let mut incidence: BTreeMap<H, BTreeMap<Action, I>> = BTreeMap::new();
    let mut cert = [0i64; 4];
    let mut pairs = [0i64; 4];
    let mut prefix_count: I = 0;
    // All 11-address first-touch prefixes of one solved state; orbit of the fixed prefix.
    for blank in 0..12 {
        for s in 0u32..(1 << 12) {
            if (s >> blank) & 1 == 0 {
                let mut h: H = [0; 6];
                for j in 0..12 {
                    if j != blank {
                        h[color(j, ((s >> j) & 1) as i32)] += 1;
                    }
                }
                *prefix.entry(h).or_insert(0) += 1;
                prefix_count += 1;
            }
        }
    }
    // Every pair (certificate S, first-touch P subset S). Transform P's sides to zero by
    // even flips, correcting the parity on the unobserved row; its second-block side is
    // gauge dependent.
    for m in 0u32..(1u32 << 24) {
        if m.count_ones() == 17 {
            let t = classify_mask(m);
            if t == 0 {
                continue;
            }
            cert[t as usize] += 1;
            for blank in 0..12 {
                let mut ok = true;
                for j in 0..12 {
                    if j != blank && ((m >> (2 * j)) & 3) == 0 {
                        ok = false;
                    }
                }
                if !ok {
                    continue;
                }
                let mut h: H = [0; 6];
                let mut k: H = [0; 6];
                incidence_visit(
                    0, 0, &mut h, &mut k, m, blank, t, &mut incidence, &mut pairs,
                );
            }
        }
    }
    assert!(prefix_count == 24576);
    assert!(cert == [0, 4464, 9000, 1200]);
    let mut best_total = Rat::default();
    let mut blind_total = Rat::default();
    let mut one_side_total = Rat::default();
    let mut classes: I = 0;
    let mut positive_hist = 0i64;
    let mut wins = [0i64; 4];
    let mut ties = 0i64;
    let mut side_asym = 0i64;
    let mut checked = [0i32; 4];
    let mut side_checks = 0i32;
    let mut raw_states: I = 0;
    let empty_map: BTreeMap<Action, I> = BTreeMap::new();
    for (h, d) in &prefix {
        let a_map = incidence.get(h).unwrap_or(&empty_map);
        let mut best = Rat::default();
        let mut chosen: i32 = -1;
        let mut nties = 0;
        let mut by_blank = [Rat::default(); 4];
        for (a, n) in a_map {
            let mut m: I = 1;
            let mut sum = a.blank.count_ones() as i32;
            for c in 0..6 {
                m *= choose(h[c], a.completed[c]) as I;
                sum += a.completed[c];
            }
            assert!(m > 0 && sum == 6);
            assert!(*n <= *d * m);
            let v = Rat::new(*n, m);
            classes += 1;
            if by_blank[a.blank as usize].lt(v) {
                by_blank[a.blank as usize] = v;
            }
            if best.lt(v) {
                best = v;
                chosen = a.blank;
                nties = 1;
            } else if !v.lt(best) && !best.lt(v) {
                nties += 1;
            }
            if checked[a.blank as usize] < 3 {
                let (good, total) = raw_conditional(h, a);
                assert_eq!(good * *d * m, total * *n);
                checked[a.blank as usize] += 1;
                raw_states += total;
            }
            if a.blank == 1 {
                let b = Action { completed: a.completed, blank: 2 };
                let other = a_map.get(&b).copied().unwrap_or(0);
                if other != *n {
                    side_asym += 1;
                    if side_checks < 8 {
                        let (good, total) = raw_conditional(h, &b);
                        assert_eq!(good * *d * m, total * other);
                        side_checks += 1;
                        raw_states += total;
                    }
                }
            }
        }
        if chosen >= 0 {
            positive_hist += 1;
            wins[chosen as usize] += 1;
            if nties > 1 {
                ties += 1;
            }
        }
        best_total = best_total.add(best);
        // Bound on policy constrained to never touch the final blank (type II/III), and
        // best using exactly one side of that blank, as two natural action restrictions.
        blind_total = blind_total.add(by_blank[0]);
        let one = if by_blank[1].lt(by_blank[2]) { by_blank[2] } else { by_blank[1] };
        one_side_total = one_side_total.add(one);
    }
    let mut out = String::new();
    out.push_str(&format!(
        "prefix_masks={prefix_count} histograms={} positive_histograms={positive_hist} positive_action_classes={classes} tied_histograms={ties} asymmetric_blank_side_classes={side_asym}\n",
        prefix.len()
    ));
    out.push_str(&format!(
        "certificate_prefix_pairs={},{},{} total={}\n",
        pairs[1],
        pairs[2],
        pairs[3],
        pairs[1] + pairs[2] + pairs[3]
    ));
    out.push_str(&format!(
        "best_blank_choice_histograms={},{},{},{}\n",
        wins[0], wins[1], wins[2], wins[3]
    ));
    let report = |name: &str, r: Rat| -> String {
        let r = Rat::new(r.p, r.q * prefix_count);
        format!(
            "{name}={}/{} decimal={}\n",
            r.p,
            r.q,
            fmt_g6(r.p as f64 / r.q as f64)
        )
    };
    out.push_str(&report("two_block_optimum", best_total));
    out.push_str(&report("blank_untouched_optimum", blind_total));
    out.push_str(&report("exactly_one_blank_side_optimum", one_side_total));
    // Independent global pair incidence sum by action blank type; compare the number
    // of compatible P for each certificate type (7*32+5*16, or 64).
    assert!(pairs[1] == 4464 * (7 * 32 + 5 * 16));
    assert!(pairs[2] == 9000 * 64);
    assert!(pairs[3] == 1200 * 64);
    let controls: i32 = checked.iter().sum::<i32>() + side_checks;
    out.push_str(&format!(
        "raw_conditional_controls={controls} raw_candidate_occurrences={raw_states}\n"
    ));
    out.push_str("PASS: exact two-block incidence aggregation\n");
    out
}
