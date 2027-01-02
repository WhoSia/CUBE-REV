//! Port of `scripts/cuberev-observation/exact_changing_errors/cube_switch_runs.cpp`.
//! End-to-end runs of the switched policy on the 24-frame paired cube code,
//! bound L(e). S1/S2 finishes are latched. Reuses the `cube_adversary` context.

use super::cube_adversary::{h, near, Ctx, W};
use std::collections::{BTreeMap, HashMap};

fn err_cnt(cnt: &[BTreeMap<i32, i32>; 24], c: &W) -> i32 {
    let mut r = 0;
    for i in 0..24 {
        for (k, v) in &cnt[i] {
            if *k != c[i] {
                r += *v;
            }
        }
    }
    r
}

fn mis(adj: &[u32; 24], av: u32) -> u32 {
    let mut b: i32 = -1;
    let mut bd = 0u32;
    for i in 0..24 {
        if (av >> i) & 1 == 1 {
            let d = (adj[i] & av).count_ones();
            if d > bd {
                bd = d;
                b = i as i32;
            }
        }
    }
    if b < 0 {
        return av;
    }
    let x = mis(adj, av & !(1u32 << b));
    let y = mis(adj, av & !(adj[b as usize] | (1u32 << b))) | (1u32 << b);
    if y.count_ones() >= x.count_ones() {
        y
    } else {
        x
    }
}

/// Reads outside a largest address set spanning at most one support.
fn closing(w: &W, order: &mut Vec<usize>) -> usize {
    let v = near(w, 2);
    let mut adj = [0u32; 24];
    for c in &v {
        let mut a: i32 = -1;
        let mut b: i32 = -1;
        for i in 0..24 {
            if c[i] != w[i] {
                if a < 0 {
                    a = i as i32;
                } else {
                    b = i as i32;
                }
            }
        }
        if b < 0 {
            panic!("abort: near word differs in one coordinate");
        }
        adj[a as usize] |= 1 << b;
        adj[b as usize] |= 1 << a;
    }
    let all: u32 = (1u32 << 24) - 1;
    let mut u = mis(&adj, all);
    for i in 0..24 {
        for j in 0..i {
            if (adj[i] >> j) & 1 == 1 {
                let vv = mis(&adj, all & !(adj[i] | adj[j] | (1u32 << i) | (1u32 << j)))
                    | (1u32 << i)
                    | (1u32 << j);
                if vv.count_ones() > u.count_ones() {
                    u = vv;
                }
            }
        }
    }
    order.clear();
    for i in 0..24 {
        if (u >> i) & 1 == 0 {
            order.push(i);
        }
    }
    order.len()
}

fn finish(live: &[W], le: &[i32], c: &W, t: i32, e: i32) -> i32 {
