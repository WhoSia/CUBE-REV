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
