//! Default deterministic body of `audit_r030_neighborhood.cpp`.

use super::ball::ball;
use super::certificates::{certs, verify_corner_pairs};
use super::cube48::{compose, Cube48};
use super::pattern::{hamming, Pattern};
use super::policy::{adaptive, fixed, report, Outcome};
use super::recover::recover;
use std::collections::HashSet;
use std::fmt::Write as _;

pub fn run() -> String {
    let c = Cube48::new();
    let cert = certs(&c);
    verify_corner_pairs(&c);
    let b = ball(&c, 4, &c.id);
    let mut shells = [0u64; 5];
    let mut color_states: HashSet<super::cube48::State> = HashSet::new();
    for x in &b.nodes {
        shells[x.d as usize] += 1;
        assert!(color_states.insert(x.colors));
        if x.parent >= 0 {
            assert_eq!(
                compose(&c.moves[x.mv as usize], &b.nodes[x.parent as usize].s),
                x.s
            );
        }
    }
    assert_eq!(shells, [1, 18, 243, 3240, 43239]);
    let mut out = String::new();
    write!(out, "shells=").unwrap();
    for x in shells {
        write!(out, "{},", x).unwrap();
    }
    writeln!(
        out,
        " ball={} certs={} corner_pair_controls=192",
        b.nodes.len(),
        cert.len()
    )
    .unwrap();
    let mut pdb = Vec::new();
    for i in 0..20usize {
        pdb.push(Pattern::new(
            &c,
            [c.rows[i][0], c.rows[(i + 7) % 20][0], c.rows[(i + 13) % 20][0]],
        ));
    }
    let mut hist_h = [[0u64; 5]; 5];
    let mut hist_p = [[0u64; 5]; 5];
    let mut exact_h = [0u64; 5];
    let mut exact_p = [0u64; 5];
    let mut min4 = 49usize;
    let mut max3 = 0usize;
    let base_colors = b.nodes[0].colors;
    for x in &b.nodes {
        let d = x.d as usize;
        let hh = hamming(&x.colors, &base_colors);
        let h = (hh + 19) / 20;
        let mut p = 0usize;
        for a in &pdb {
            let v = a.get(&x.s) as usize;
            if v > p {
                p = v;
            }
        }
        if h > p {
            p = h;
        }
        assert!(h <= d && p <= d);
        hist_h[d][h] += 1;
        hist_p[d][p] += 1;
        if h == d {
            exact_h[d] += 1;
        }
        if p == d {
            exact_p[d] += 1;
        }
        if d == 4 && hh < min4 {
            min4 = hh;
        }
        if d == 3 && hh > max3 {
            max3 = hh;
        }
    }
    for r in 1..=3usize {
        let mut good = 0u64;
        let mut h = 0u64;
        let mut p = 0u64;
        for d in 0..=4usize {
            if d <= r {
                good += shells[d];
            }
            for k in 0..=r {
                h += hist_h[d][k];
                p += hist_p[d][k];
            }
        }
        writeln!(
            out,
