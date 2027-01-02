//! Port of `scripts/cuberev-observation/audit_r030_typeI_cycle_forest.cpp`.
//! Complete certificate geometry for type-I directed 3- and 5-cycles.

use super::kernel_util::det;

const N: usize = 6;

fn edge(a: usize, b: usize) -> bool {
    a % 3 != b % 3
}

#[derive(Clone, Copy, Default)]
struct Count {
    cycles: i64,
    forests: i64,
    base_a: i64,
    exclude_a: i64,
    good_b: i64,
    raw_a: i64,
    raw_b: i64,
}

/// Force a directed path inside the reduced Laplacian and take its determinant.
fn force(p: &[usize], l: &[Vec<i32>], ix: &[i32; N], k: usize) -> i32 {
    let mut m = l.to_vec();
    for j in 0..p.len() - 1 {
        let a = ix[p[j]];
        let b = ix[p[j + 1]];
        assert!(a >= 0);
        let a = a as usize;
        m[a] = vec![0; k];
        m[a][a] = 1;
        if b >= 0 {
            m[a][b as usize] = -1;
        }
    }
    det(&m)
}

/// A: forbidden adjacent-descendant paths `v -> ... -> d`, entirely outside the cycle.
fn path_a(
    v: usize,
    seen: u32,
    p: &mut Vec<usize>,
    u: &[usize],
    l: &[Vec<i32>],
    ix: &[i32; N],
    k: usize,
    s: &mut Count,
) {
    let d = *p.last().unwrap();
    if p.len() > 1 && edge(v, d) {
        s.exclude_a += force(p, l, ix, k) as i64;
    }
    for &w in u {
        if (seen >> w) & 1 == 0 && edge(d, w) {
            p.push(w);
            path_a(v, seen | (1 << w), p, u, l, ix, k, s);
            p.pop();
        }
    }
}

fn accept_b(d: usize, r: usize, pathlen: i32, ci: &[i32; N], len: usize) -> bool {
    let dist = (ci[d] - ci[r] + len as i32) % (len as i32);
    r != d && (pathlen + dist) % 2 == 0
}

/// B: candidate `d -> v` shares an old cycle edge and makes an odd cycle.
fn path_b(
    seen: u32,
    p: &mut Vec<usize>,
    c: &[usize],
    u: &[usize],
    l: &[Vec<i32>],
    ix: &[i32; N],
    k: usize,
    d: usize,
    ci: &[i32; N],
    len: usize,
    s: &mut Count,
) {
    let a = *p.last().unwrap();
    for &r in c {
        if edge(a, r) && accept_b(d, r, p.len() as i32, ci, len) {
            p.push(r);
            s.good_b += force(p, l, ix, k) as i64;
            p.pop();
        }
    }
    for &w in u {
        if (seen >> w) & 1 == 0 && edge(a, w) {
            p.push(w);
            path_b(seen | (1 << w), p, c, u, l, ix, k, d, ci, len, s);
            p.pop();
        }
    }
}

fn cycle_enum(
    start: usize,
    a: usize,
    seen: u32,
    mask: u64,
    parent: &[usize; N],
    d: usize,
    v: usize,
    cycles: &mut Vec<u64>,
) {
    let next0 = parent[a];
    let next1: i32 = if a == d { v as i32 } else { -1 };
    for b in [next0 as i32, next1] {
        if b >= 0 {
            let b = b as usize;
            let m = mask | (1u64 << (6 * a + b));
            if b == start {
                cycles.push(m);
                continue;
            }
            if b > start && (seen >> b) & 1 == 0 {
                cycle_enum(start, b, seen | (1 << b), m, parent, d, v, cycles);
            }
        }
    }
}

/// Independent direct enumeration of all forest parent maps and actual extra-edge cycle sets.
#[allow(clippy::too_many_arguments)]
fn forest_enum(
    i: usize,
    u: &[usize],
    parent: &mut [usize; N],
    ci: &[i32; N],
    s: &mut Count,
    raw_f: &mut i32,
) {
    if i < u.len() {
        let ui = u[i];
        for v in 0..N {
            if edge(ui, v) {
                parent[ui] = v;
                forest_enum(i + 1, u, parent, ci, s, raw_f);
            }
        }
        return;
    }
    for &v in u {
        let mut a = v;
        let mut seen = 0u32;
        while ci[a] < 0 {
            if (seen >> a) & 1 == 1 {
                return;
            }
            seen |= 1u32 << a;
            a = parent[a];
        }
    }
    *raw_f += 1;
    for d in 0..N {
        for v in 0..N {
            if edge(d, v) && v != parent[d] && parent[v] != d {
                let mut cycles: Vec<u64> = Vec::new();
                for start in 0..N {
                    cycle_enum(start, start, 1u32 << start, 0, parent, d, v, &mut cycles);
                }
                let mut good = true;
                for &x in &cycles {
                    if x.count_ones() % 2 == 0 {
                        good = false;
                    }
                }
                for j in 0..cycles.len() {
                    for l in j + 1..cycles.len() {
                        if cycles[j] & cycles[l] == 0 {
                            good = false;
                        }
                    }
                }
                if good {
                    if ci[d] < 0 {
                        s.raw_a += 1;
                    } else {
                        s.raw_b += 1;
                    }
                }
            }
        }
    }
}

fn cyc(used: u32, i: usize, c: &mut Vec<usize>, totals: &mut [Count; 6], len: usize) {
    if i < len {
        for v in 0..N {
            if (used >> v) & 1 == 0 && (i == 0 || (v > c[0] && edge(c[i - 1], v))) {
                c[i] = v;
                cyc(used | (1 << v), i + 1, c, totals, len);
            }
        }
        return;
    }
    if !edge(c[len - 1], c[0]) {
        return;
    }
    let s = &mut totals[len];
    s.cycles += 1;
    let mut u: Vec<usize> = Vec::new();
    let mut ix = [-1i32; N];
    let mut ci = [-1i32; N];
    for j in 0..len {
        ci[c[j]] = j as i32;
    }
    for v in 0..N {
        if (used >> v) & 1 == 0 {
            ix[v] = u.len() as i32;
            u.push(v);
        }
    }
    let k = u.len();
    let mut l = vec![vec![0i32; k]; k];
    for j in 0..k {
        for lx in 0..k {
            l[j][lx] = if j == lx {
                4
            } else if edge(u[j], u[lx]) {
                -1
            } else {
                0
            };
        }
    }
    let f = det(&l);
    s.forests += f as i64;
    s.base_a += f as i64 * 3 * k as i64;
    for vi in 0..u.len() {
        let v = u[vi];
        let mut p: Vec<usize> = vec![v];
        path_a(v, 1u32 << v, &mut p, &u, &l, &ix, k, s);
    }
    for di in 0..len {
        let d = c[di];
        for v in 0..N {
            if edge(d, v) && v != c[((ci[d] + 1) as usize) % len] {
                if ci[v] >= 0 {
                    if accept_b(d, v, 0, &ci, len) {
                        s.good_b += f as i64;
                    }
                    continue;
                }
                let mut p: Vec<usize> = vec![v];
                path_b(1u32 << v, &mut p, c, &u, &l, &ix, k, d, &ci, len, s);
            }
        }
    }
    let mut parent = [0usize; N];
    for j in 0..len {
        parent[c[j]] = c[(j + 1) % len];
    }
    let mut raw_f = 0i32;
    forest_enum(0, &u, &mut parent, &ci, s, &mut raw_f);
    assert_eq!(raw_f, f);
}

pub fn run() -> String {
    let mut out = String::new();
    let mut totals = [Count::default(); 6];
    for len in [3usize, 5usize] {
        let mut c: Vec<usize> = (0..len).collect();
        cyc(0, 0, &mut c, &mut totals, len);
        let s = totals[len];
        assert!(s.base_a - s.exclude_a == s.raw_a && s.good_b == s.raw_b);
        out.push_str(&format!(
            "cycle_length={len} directed_cycles={} rooted_forests={} A_base={} A_excluded={} A_good={} B_good={}\n",
            s.cycles, s.forests, s.base_a, s.exclude_a, s.raw_a, s.good_b
        ));
    }
    let mut a = 0i64;
    let mut b = 0i64;
    for l in [3usize, 5] {
        a += totals[l].raw_a;
        b += totals[l].raw_b;
    }
    assert!((a + b) % 2 == 0);
    assert!(a + b == 8928);
    out.push_str(&format!(
        "deletion_pairs_A={a} deletion_pairs_B={b} orientations={} signed_sectors={}\n",
        (a + b) / 2,
        a + b
    ));
    out.push_str("PASS: determinant/path counts agree with raw cycle tests\n");
    out
}
