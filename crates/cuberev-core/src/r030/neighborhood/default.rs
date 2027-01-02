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
            "radius={} true={} hamming_lb_survivors={} pdb_lb_survivors={}",
            r, good, h, p
        )
        .unwrap();
    }
    let eh: u64 = exact_h.iter().sum();
    let ep: u64 = exact_p.iter().sum();
    writeln!(
        out,
        "hamming_depth3_max={} hamming_depth4_min={} exact_hamming_lb={} exact_pdb_lb={}",
        max3, min4, eh, ep
    )
    .unwrap();
    let mut anchor = c.id;
    for q in [0usize, 7, 15, 4, 11, 3] {
        anchor = compose(&c.moves[q], &anchor);
    }
    let b2 = ball(&c, 3, &anchor);
    assert_eq!(b2.nodes.len(), 3502);
    let mut inv = [0u8; 48];
    for i in 0..48usize {
        inv[anchor[i] as usize] = i as u8;
    }
    for x in &b2.nodes {
        let rel = compose(&x.s, &inv);
        let idx = b.idx.get(&rel).expect("relative state in ball");
        assert_eq!(b.nodes[*idx].d, x.d);
    }
    writeln!(
        out,
        "nonidentity_anchor_translation={} PASS",
        b2.nodes.len()
    )
    .unwrap();
    let b3 = ball(&c, 4, &anchor);
    assert_eq!(b3.nodes.len(), 46741);
    for x in &b3.nodes {
        let rel = compose(&x.s, &inv);
        let idx = b.idx.get(&rel).expect("relative state in ball");
        assert_eq!(b.nodes[*idx].d, x.d);
    }
    for bb in [&b, &b2, &b3] {
        let ids: Vec<usize> = (0..bb.nodes.len()).collect();
        let mut a = Outcome::default();
        adaptive(bb, ids, 0, 0, 0, &cert, &mut a);
        let mut f = Outcome::default();
        fixed(bb, &cert, &mut f);
        writeln!(out, "support={}", bb.nodes.len()).unwrap();
        out.push_str(&report("adaptive", &a, bb.nodes.len() as u64));
        out.push_str(&report("offline_fixed_greedy", &f, bb.nodes.len() as u64));
    }
    let mut cases = [0i32; 3];
    let mut tested = 0usize;
    let mut j = 3502usize;
    while j < b.nodes.len() && tested < 24 {
        for q in 0..18usize {
            let target = compose(&c.moves[q], &b.nodes[j].s);
            if b.idx.contains_key(&target) {
                continue;
            }
            let x = recover(&c, &b, &target, &cert);
            assert!(x.reason != 0 && x.frames == 24);
            cases[x.reason as usize] += 1;
            tested += 1;
            break;
        }
        j += 1571;
    }
    assert_eq!(tested, 24);
    for j in [0usize, 1, 18, 262, 3502, 46740] {
        let x = recover(&c, &b, &b.nodes[j].s, &cert);
        assert!(x.reason == 0 && x.frames == 17);
    }
    writeln!(
        out,
        "out_of_ball={} empty_support={} proposal_rejected={} fallback_frames=24 in_ball_online_controls=6",
        tested, cases[1], cases[2]
    )
    .unwrap();
    writeln!(
        out,
        "PASS: exact neighborhoods, admissible pattern bounds, conditional policies and global certificate extensions"
    )
    .unwrap();
    out
}
