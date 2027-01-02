//! Size-17 edge certificates and corner-pair chirality controls of the 0.30 audit.

use super::cube48::Cube48;
use super::pattern::Pattern;
use std::collections::HashSet;

pub fn certificate(c: &Cube48, mask: u32) -> i32 {
    let mut h = [0i32; 6];
    let mut adj: Vec<Vec<(usize, usize)>> = vec![Vec::new(); 6];
    let mut blank: i32 = -1;
    let mut b = 0i32;
    for i in 0..12usize {
        let mut u = c.colors[2 * i] as usize;
        let mut v = c.colors[2 * i + 1] as usize;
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
    for &k in &h {
        if k >= 3 {
            return 0;
        }
        if k == 2 {
            dup += 1;
        }
    }
    if dup >= 2 {
        return 0;
    }
    let mut cs: HashSet<u32> = HashSet::new();
    fn dfs(
        s: usize,
        a: usize,
        seen: u32,
        em: u32,
        adj: &[Vec<(usize, usize)>],
        cs: &mut HashSet<u32>,
    ) {
        for &(v, i) in &adj[a] {
            let x = em | (1u32 << i);
            if v == s {
                cs.insert(x);
                continue;
            }
            if seen >> v & 1 == 0 {
                dfs(s, v, seen | (1u32 << v), x, adj, cs);
            }
        }
    }
    for s in 0..6usize {
        dfs(s, s, 1u32 << s, 0, &adj, &mut cs);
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
    let u = c.colors[2 * blank as usize] as usize;
    let v = c.colors[2 * blank as usize + 1] as usize;
    if dup > 0 {
        return if h[u] == 0 && h[v] == 0 { 2 } else { 0 };
    }
    if h[u] == 0 || h[v] == 0 {
        return 0;
    }
    let w = h.iter().position(|&x| x == 0).expect("missing color");
    assert!(w < 6);
    let points = |x: usize| adj[x].len() == 1 && adj[x][0].0 == w;
    if points(u) && points(v) { 3 } else { 0 }
}

pub fn certs(c: &Cube48) -> Vec<u32> {
    let mut v = Vec::new();
