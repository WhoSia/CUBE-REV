//! Port of `scripts/cuberev-observation/audit_r030_fixed_certificate_masks.cpp`.
//! Exhaustive fixed-mask classification over the solved edge state.

use super::kernel_util::EDGES;
use std::collections::BTreeSet;

fn classify_dfs(
    adj: &[Vec<(usize, usize)>; 6],
    s: usize,
    a: usize,
    seen: u32,
    em: u32,
    cs: &mut BTreeSet<u32>,
) {
    for &(v, i) in &adj[a] {
        let x = em | (1u32 << i);
        if v == s {
            cs.insert(x);
            continue;
        }
        if (seen >> v) & 1 == 0 {
            classify_dfs(adj, s, v, seen | (1 << v), x, cs);
        }
    }
}

/// Certificate predicate of the audited terminal matching-cycle theorem.
pub fn classify_mask(mask: u32) -> i32 {
    let mut h = [0i32; 6];
    let mut adj: [Vec<(usize, usize)>; 6] = Default::default();
    let mut blank: i32 = -1;
    let mut b = 0i32;
    for i in 0..12 {
        let (mut u, mut v) = EDGES[i];
        let z = (mask >> (2 * i)) & 3;
        if z == 3 {
            continue;
        }
        if z == 0 {
            blank = i as i32;
            b += 1;
            continue;
        }
        if z == 2 {
            std::mem::swap(&mut u, &mut v);
        }
        h[u] += 1;
        adj[u].push((v, i));
    }
    if b >= 2 {
        return 0;
    }
    let mut dup = 0;
    for k in h {
        if k >= 3 {
            return 0;
        }
        dup += (k == 2) as i32;
    }
    if dup >= 2 {
        return 0;
    }
    let mut cs: BTreeSet<u32> = BTreeSet::new();
    for s in 0..6 {
        classify_dfs(&adj, s, s, 1u32 << s, 0, &mut cs);
    }
    if b == 0 {
        assert_eq!(dup, 1);
        for &x in &cs {
            if x.count_ones() % 2 == 0 {
                return 0;
            }
            for &y in &cs {
                if x & y == 0 {
                    return 0;
                }
            }
        }
        return 1;
    }
    if !cs.is_empty() {
        return 0;
    }
    let (u, v) = EDGES[blank as usize];
    if dup != 0 {
        return if h[u] == 0 && h[v] == 0 { 2 } else { 0 };
    }
    if h[u] == 0 || h[v] == 0 {
        return 0;
    }
    let w = h.iter().position(|&x| x == 0).unwrap_or(6);
    assert!(w < 6);
    let points = |x: usize| adj[x].len() == 1 && adj[x][0].0 == w;
    if points(u) && points(v) {
        3
    } else {
        0
    }
}

pub fn run() -> String {
    let mut total = [0i32; 4];
    let mut by_type = [0i32; 4];
    for m in 0u32..(1u32 << 24) {
        if m.count_ones() == 17 {
            let mut b = 0usize;
            for i in 0..12 {
                b += (((m >> (2 * i)) & 3) == 0) as usize;
            }
            total[b] += 1;
            by_type[classify_mask(m) as usize] += 1;
        }
    }
    assert!(total == [101376, 177408, 63360, 3960]);
    assert!(by_type == [331440, 4464, 9000, 1200]);
    format!(
        "fixed_masks_by_blank={},{},{},{}\ncertificates_by_type={},{},{} total={}\nPASS: all 346104 masks of solved edge state checked\n",
        total[0],
        total[1],
        total[2],
        total[3],
        by_type[1],
        by_type[2],
        by_type[3],
        by_type[1] + by_type[2] + by_type[3]
    )
}
