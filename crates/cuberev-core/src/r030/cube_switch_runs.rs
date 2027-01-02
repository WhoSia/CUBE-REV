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
    let mut ok = 0;
    for i in 0..live.len() {
        if le[i] <= e {
            ok += 1;
            if live[i] != *c {
                panic!("abort: finish candidate differs");
            }
        }
    }
    if ok == 0 {
        panic!("abort: finish with no live word");
    }
    t
}

/// `mode` 0: truth fixed, prefer z; 1: truth left open among words near z;
/// 2: random lies; 3: z until late, then chase one coordinate.
#[allow(clippy::too_many_arguments)]
fn play(
    ctx: &mut Ctx,
    x: &W,
    z: &W,
    e: i32,
    mode: i32,
    tails: &mut HashMap<W, Vec<usize>>,
    sw: &mut i64,
    max_tau: &mut i64,
) -> i32 {
    let live: Vec<W> = if mode == 1 { ctx.n2(z) } else { vec![*x] };
    let mut le: Vec<i32> = vec![0; live.len()];
    let mut cnt: [BTreeMap<i32, i32>; 24] = std::array::from_fn(|_| BTreeMap::new());
    let mut w: W = [0; 24];
    let mut w0: W = [0; 24];
    let mut init = [false; 24];
    let mut t = 0i32;
    let k = e / 2;
    let mut phase = 0;
    let mut fin = -2i32;
    let mut pos = 0usize;
    let mut order: Vec<usize> = Vec::new();
    loop {
        let mut qy: usize;
        if phase != 0 {
            let al: Vec<W> = ctx
                .n2(&w0)
                .into_iter()
                .filter(|c| err_cnt(&cnt, c) <= e)
                .collect();
            if al.is_empty() {
                panic!("abort: no live word in closing tail");
            }
            if al.len() == 1 {
                return finish(&live, &le, &al[0], t, e);
            }
            if pos == order.len() {
                panic!("abort: closing tail exhausted");
            }
            qy = order[pos];
            pos += 1;
        } else {
            let mut b = 0i32;
            let mut m: Vec<(i32, usize)> = Vec::with_capacity(24);
            let mut full = true;
            for i in 0..24 {
                let mut tot = 0;
                let a = if init[i] {
                    *cnt[i].get(&w[i]).unwrap_or(&0)
                } else {
                    0
                };
                let mut o = 0;
                if !init[i] {
                    full = false;
                }
                for (kk, q) in &cnt[i] {
                    tot += *q;
                    if *kk != w[i] {
                        o = o.max(*q);
                    }
                }
                b += tot - a;
                m.push((a - o, i));
            }
            m.sort_unstable();
            let r = e - b;
            qy = m[0].1;
            if fin > -2 {
                let al: Vec<W> = ctx
                    .n2(&w0)
