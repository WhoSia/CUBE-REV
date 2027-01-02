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
                    .into_iter()
                    .filter(|c| err_cnt(&cnt, c) <= e)
                    .collect();
                if al.is_empty() {
                    panic!("abort: no live word during latched finish");
                }
                if al.len() == 1 {
                    return finish(&live, &le, &al[0], t, e);
                }
                if fin >= 0 {
                    qy = fin as usize;
                } else {
                    for i in 0..24 {
                        if al[0][i] != al[1][i] {
                            qy = i;
                            break;
                        }
                    }
                }
            } else if full {
                let v = ctx.n2(&w);
                let mut al: Vec<W> = Vec::new();
                let mut nr = false;
                for c in &v {
                    if h(c, &w) <= 1 {
                        nr = true;
                    }
                    if err_cnt(&cnt, c) <= e {
                        al.push(*c);
                    }
                }
                let s1 = nr && m[0].0 + m[1].0 + m[2].0 > r;
                let s2 = !nr && m[1].0 + m[2].0 > r;
                if s1 || s2 {
                    if al.is_empty() {
                        panic!("abort: no live word at finish");
                    }
                    if al.len() == 1 {
                        return finish(&live, &le, &al[0], t, e);
                    }
                    w0 = w;
                    fin = if s1 { -1 } else { qy as i32 };
                    if s1 {
                        for i in 0..24 {
                            if al[0][i] != al[1][i] {
                                qy = i;
                                break;
                            }
                        }
                    }
                } else if m[0].0 == k && m[23].0 == k {
                    *sw += 1;
                    if nr || b > e % 2 {
                        panic!("abort: switch outside the proved regime");
                    }
                    phase = 1;
                    pos = 0;
                    w0 = w;
                    if e % 2 == 1 && b == 0 {
                        order = (0..24).collect();
                    } else {
                        if !tails.contains_key(&w) {
                            let mut o = Vec::new();
                            closing(&w, &mut o);
                            tails.insert(w, o);
                        }
                        order = tails.get(&w).unwrap().clone();
                        *max_tau = (*max_tau).max(order.len() as i64);
                    }
                    continue;
                }
            }
        }
        let mut a = z[qy];
        let mut okz = false;
        for i in 0..live.len() {
            okz |= le[i] + i32::from(live[i][qy] != a) <= e;
        }
        if mode == 2 {
            a = if ctx.rng.next_u32() % 3 != 0 {
                x[qy]
            } else {
                (ctx.rng.next_u32() % 36) as i32
            };
            okz = le[0] + i32::from(a != x[qy]) <= e;
        }
        if mode == 3 && t > 24 * k - 30 && ctx.rng.next_u32() % 3 != 0 {
            a = (z[qy] + 6) % 36;
            okz = le[0] + i32::from(a != x[qy]) <= e;
        }
        if !okz {
            let c: Vec<usize> = (0..live.len()).filter(|&i| le[i] <= e).collect();
            a = live[c[(ctx.rng.next_u32() as usize) % c.len()]][qy];
        }
        for i in 0..live.len() {
            le[i] += i32::from(live[i][qy] != a);
        }
        *cnt[qy].entry(a).or_insert(0) += 1;
        t += 1;
        if !init[qy] || *cnt[qy].get(&a).unwrap_or(&0) > *cnt[qy].get(&w[qy]).unwrap_or(&0) {
            w[qy] = a;
            init[qy] = true;
        }
    }
}

/// Stdout of the reference program and its exit code.
pub fn run() -> (String, i32) {
    let mut ctx = Ctx::new();
    let (mut out, _) = ctx.protocol();
    ctx.s1 = 0;
    ctx.s2 = 0;
    let mut tails: HashMap<W, Vec<usize>> = HashMap::new();
    let mut sw = 0i64;
    let mut max_tau = 0i64;
    let mut runs = 0i64;
    let mut bad = false;
    for e in [2, 4, 5, 6, 7, 8, 9, 10, 11, 14, 15, 20, 21] {
        let l = 12 * (e + 1) + 5 * ((e + 1) % 2);
        out.push_str(&format!("switch e={} L {} observed", e, l));
        for mode in 0..4 {
            let mut mx = 0;
            for t in 0..80 {
                let x = ctx.legal();
                let mut z = x;
                let mut p: Vec<(usize, usize)> = Vec::new();
                for i in 0..24 {
                    for j in i + 1..24 {
                        if i / 2 != j / 2 && x[i ^ 1] / 6 == x[j ^ 1] / 6 {
                            p.push((i, j));
                        }
                    }
                }
                let (i, j) = p[(ctx.rng.next_u32() as usize) % p.len()];
                if t % 4 != 0 {
                    let a = z[i] / 6;
                    let b = z[j] / 6;
                    z[i] = b * 6 + z[i] % 6;
                    z[j] = a * 6 + z[j] % 6;
                } else {
                    // C++17 sequences the right operand of `z[g()%24] = g()%36`
                    // before the left: the symbol is drawn first, then the address.
                    for _ in 0..2 {
                        let v = (ctx.rng.next_u32() % 36) as i32;
                        let i = (ctx.rng.next_u32() % 24) as usize;
                        z[i] = v;
                    }
                }
                mx = mx.max(play(
                    &mut ctx,
                    &x,
                    &z,
                    e,
                    mode,
                    &mut tails,
                    &mut sw,
                    &mut max_tau,
                ));
                runs += 1;
            }
            out.push_str(&format!(" m{}:{}", mode, mx));
            if mx > l {
                bad = true;
            }
        }
        out.push_str(if bad { " FAIL\n" } else { "\n" });
    }
    out.push_str(&format!(
        "{} runs={} switches={} max closing tail={}\n",
        if bad { "FAIL" } else { "PASS" },
        runs,
        sw,
        max_tau
    ));
    let code = i32::from(bad || max_tau > 17);
    (out, code)
}
