//! Port of `scripts/cuberev-observation/audit_r030_terminal_forest_counts.cpp`.
//! Determinant and raw parent-map counts for terminal rooted forests.

use super::kernel_util::det;

fn adj(i: usize, j: usize) -> bool {
    i != j && !(i >= 2 && j >= 2)
}

fn walk(used: u32, l: &[Vec<i32>], p: &mut Vec<usize>, paths: &mut [i32; 4]) {
    let len = p.len() - 1;
    let back = *p.last().unwrap();
    if len > 0 && adj(p[0], back) {
        let mut m = l.to_vec();
        for i in 0..len {
            m[p[i]] = vec![0; 4];
            m[p[i]][p[i]] = 1;
            m[p[i]][p[i + 1]] = -1;
        }
        paths[len] += det(&m);
    }
    if len < 3 {
        for j in 0..4 {
            if (used >> j) & 1 == 0 && adj(back, j) {
                p.push(j);
                walk(used | (1 << j), l, p, paths);
                p.pop();
            }
        }
    }
}

fn visit_raw(
    i: usize,
    part: &[usize; 6],
    vv: &[usize; 4],
    par: &mut [usize; 6],
    raw: &mut i32,
    raw_paths: &mut [i32; 4],
) {
    if i < 4 {
        let u = vv[i];
        for v in 0..6 {
            if part[u] != part[v] {
                par[u] = v;
                visit_raw(i + 1, part, vv, par, raw, raw_paths);
            }
        }
        return;
    }
    for &u in vv.iter() {
        let mut x = u;
        let mut seen = 0u32;
        while x >= 2 {
            if (seen >> x) & 1 == 1 {
                return;
            }
            seen |= 1u32 << x;
            x = par[x];
        }
    }
    *raw += 1;
    for &u in vv.iter() {
        let mut x = par[u];
        let mut len = 1usize;
        while x >= 2 {
            if part[x] != part[u] {
                raw_paths[len] += 1;
            }
            x = par[x];
            len += 1;
        }
    }
}

pub fn run() -> String {
    // Contract marked triangle's two tree edges. Reduced Laplacian on the three remaining colors.
    let triangle = vec![vec![4, -1, -1], vec![-1, 4, -1], vec![-1, -1, 4]];
    let marked = 6 * 4 * det(&triangle);
    assert_eq!(marked, 1200);
    // Adjacent sinks in K2,2,2. Other vertices A,B,C,D have all edges except CD.
    let mut l = vec![vec![0i32; 4]; 4];
    for i in 0..4 {
        for j in 0..4 {
            l[i][j] = if i == j {
                4
            } else if adj(i, j) {
                -1
            } else {
                0
            };
        }
    }
    let forests = det(&l);
    let mut paths = [0i32; 4];
    let mut p: Vec<usize> = Vec::new();
    for i in 0..4 {
        p.clear();
        p.push(i);
        walk(1 << i, &l, &mut p, &mut paths);
    }
    // Independent direct parent-map enumeration; compare rooted forests and ancestor-path incidences.
    let part = [0usize, 1, 2, 0, 1, 2];
    let vv = [2usize, 3, 4, 5];
    let mut par = [0usize; 6];
    let mut raw = 0i32;
    let mut raw_paths = [0i32; 4];
    visit_raw(0, &part, &vv, &mut par, &mut raw, &mut raw_paths);
    assert!(raw == forests && paths == raw_paths && forests == 160);
    assert!(paths[1] == 328 && paths[2] == 80 && paths[3] == 12);
    let dags = (12 * forests - paths[1] - paths[2] - paths[3]) / 2;
    assert_eq!(dags, 750);
    let duplicate = 12 * 2 * dags;
    assert_eq!(duplicate, 18000);
    format!(
        "marked_triangle_tree_count={marked} rooted_forests={forests} path_incidence={},{},{} dags_per_sink_pair={dags} duplicate_signed_sectors={duplicate}\nPASS: determinant and raw parent-map counts agree\n",
        paths[1], paths[2], paths[3]
    )
}
