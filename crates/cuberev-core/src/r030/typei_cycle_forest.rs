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
