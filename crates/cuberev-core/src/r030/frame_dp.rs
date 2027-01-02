//! Exact edge/corner sector DP for the 0.30 full-cube paired frame budget audit.
//! Port of the algebra in `scripts/cuberev-observation/audit_r030_full_cube_frame_budget.cpp`.

pub const COLORS: &[u8; 6] = b"URFDLB";
pub const EDGE_TYPES: [&str; 12] = [
    "UR", "UF", "UL", "UB", "DR", "DF", "DL", "DB", "FR", "FL", "BL", "BR",
];
pub const CORNER_TYPES: [&str; 8] = ["URF", "UFL", "ULB", "UBR", "DFR", "DLF", "DBL", "DRB"];

#[derive(Clone, Copy)]
pub struct Obs {
    pub frame: usize,
    pub slot: usize,
    pub reply: u8,
}

pub struct SectorCounts {
    pub masks: Vec<u64>,
    pub counts: Vec<[u64; 2]>,
}

pub fn parity(p: &[usize]) -> i32 {
    let mut z = 0;
    for i in 0..p.len() {
        for j in i + 1..p.len() {
            if p[i] > p[j] {
                z ^= 1;
            }
        }
    }
    z
}

pub fn legal(w: &[u8], types: &[&str], modulus: usize, want_sign: i32) -> bool {
    let n = types.len();
    let mut p = Vec::with_capacity(n);
    let mut residue = 0usize;
    let mut seen = 0u32;
    for i in 0..n {
        let mut found: Option<(usize, usize)> = None;
        for (j, t) in types.iter().enumerate() {
            for o in 0..modulus {
                let tb = t.as_bytes();
                let mut ok = true;
                for s in 0..modulus {
                    if w[i * modulus + s] != tb[(s + o) % modulus] {
                        ok = false;
                    }
                }
                if ok {
                    found = Some((j, o));
                }
            }
        }
        match found {
            None => return false,
            Some((id, ori)) => {
                if seen >> id & 1 != 0 {
                    return false;
                }
                seen |= 1 << id;
                p.push(id);
                residue = (residue + ori) % modulus;
            }
        }
    }
    residue == 0 && parity(&p) == want_sign
}

pub fn sector_dp(
    types: &[&str],
    modulus: usize,
    obs: &[Obs],
    frame_count: usize,
    budget: usize,
) -> SectorCounts {
    let n = types.len();
    let mut local = vec![0u64; n * n * modulus];
    for row in 0..n {
        for label in 0..n {
            for ori in 0..modulus {
                let mut mask = 0u64;
                for o in obs {
                    if o.slot / modulus == row {
                        let side = o.slot % modulus;
                        let predicted = types[label].as_bytes()[(side + ori) % modulus];
                        if predicted != o.reply {
                            mask |= 1u64 << o.frame;
                        }
                    }
                }
                local[(row * n + label) * modulus + ori] = mask;
            }
        }
    }
    let mut masks = vec![0u64];
    for i in 0..frame_count {
        masks.push(1u64 << i);
    }
    if budget >= 2 {
        for i in 0..frame_count {
            for j in i + 1..frame_count {
                masks.push((1u64 << i) | (1u64 << j));
            }
        }
    }
    let mut mid = std::collections::HashMap::new();
    for (i, &m) in masks.iter().enumerate() {
        mid.insert(m, i);
    }
    let mcount = masks.len();
    let mut join = vec![-1i32; n * mcount * n * modulus];
    for row in 0..n {
        for mi in 0..mcount {
            for label in 0..n {
                for ori in 0..modulus {
                    let m = masks[mi] | local[(row * n + label) * modulus + ori];
                    if m.count_ones() as usize <= budget {
                        if let Some(&idx) = mid.get(&m) {
                            join[((row * mcount + mi) * n + label) * modulus + ori] = idx as i32;
                        }
                    }
                }
            }
        }
    }
    let mut subsets: Vec<Vec<usize>> = vec![Vec::new(); n + 1];
    let mut sub_index = vec![vec![-1i32; 1 << n]; n + 1];
    for m in 0..(1usize << n) {
        let k = m.count_ones() as usize;
        sub_index[k][m] = subsets[k].len() as i32;
        subsets[k].push(m);
    }
    let mut prev = vec![0u64; 2 * modulus * mcount];
    prev[0] = 1;
    for row in 0..n {
        let cur_n = subsets[row].len();
        let next_n = subsets[row + 1].len();
        let mut next = vec![0u64; next_n * 2 * modulus * mcount];
        for si in 0..cur_n {
            let used = subsets[row][si];
            for p in 0..2usize {
                for r in 0..modulus {
                    let base = ((si * 2 + p) * modulus + r) * mcount;
                    for mi in 0..mcount {
                        let val = prev[base + mi];
                        if val == 0 {
                            continue;
                        }
                        for label in 0..n {
                            if used >> label & 1 != 0 {
                                continue;
                            }
                            let inv = ((used >> (label + 1)).count_ones() & 1) as usize;
                            let np = p ^ inv;
                            let nu = used | (1 << label);
                            let nsi = sub_index[row + 1][nu] as usize;
                            for ori in 0..modulus {
                                let nmi = join[((row * mcount + mi) * n + label) * modulus + ori];
                                if nmi < 0 {
                                    continue;
                                }
                                let ix = ((nsi * 2 + np) * modulus + (r + ori) % modulus)
                                    * mcount
                                    + nmi as usize;
                                next[ix] += val;
                            }
                        }
                    }
                }
            }
        }
        prev = next;
    }
    let mut counts = vec![[0u64; 2]; mcount];
    let full = (1usize << n) - 1;
    let si = sub_index[n][full] as usize;
    for p in 0..2usize {
        for mi in 0..mcount {
            let ix = ((si * 2 + p) * modulus) * mcount + mi;
            counts[mi][p] = prev[ix];
        }
    }
    SectorCounts { masks, counts }
}

pub fn joint_count(e: &SectorCounts, c: &SectorCounts, budget: usize) -> u128 {
    let mut total = 0u128;
    for i in 0..e.masks.len() {
        for j in 0..c.masks.len() {
            if (e.masks[i] | c.masks[j]).count_ones() as usize > budget {
                continue;
            }
            for p in 0..2 {
                total += e.counts[i][p] as u128 * c.counts[j][p] as u128;
            }
        }
    }
    total
}

pub fn dec128(mut x: u128) -> String {
    if x == 0 {
        return "0".to_string();
    }
    let mut s = Vec::new();
    while x > 0 {
        s.push(b'0' + (x % 10) as u8);
        x /= 10;
    }
    s.reverse();
    String::from_utf8(s).unwrap()
}
