//! Port of `scripts/cuberev-observation/plan_r030_online_greedy.cpp` (0.30).
//! Edge-address online greedy planner over the twelve physical edge labels.

pub const COLORS: &[u8; 6] = b"URFDLB";
pub const EDGES: [(u8, u8); 12] = [
    (0, 1), (0, 2), (0, 4), (0, 5), (3, 1), (3, 2),
    (3, 4), (3, 5), (2, 1), (2, 4), (5, 4), (5, 1),
];
pub const FIRST_MASK: u32 = 0x15_5555;
pub const PREFIX_LEN: usize = 11;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct State {
    pub c: [u8; 24],
    pub sign: u8,
}

pub fn enumerate(prefix: &[u8; PREFIX_LEN]) -> Vec<State> {
    fn dfs(
        row: usize,
        used: u32,
        flip: u8,
        sign: u8,
        cur: &mut [u8; 24],
        prefix: &[u8; PREFIX_LEN],
        out: &mut Vec<State>,
    ) {
        if row == 12 {
            out.push(State { c: *cur, sign });
            return;
        }
        for j in 0..12usize {
            if used >> j & 1 != 0 {
                continue;
            }
            for s in 0..2u8 {
                let (mut u, mut v) = EDGES[j];
                if s == 1 {
                    std::mem::swap(&mut u, &mut v);
                }
                if row < 11 && u != prefix[row] {
                    continue;
                }
                if row == 11 && s != flip {
                    continue;
                }
                cur[2 * row] = u;
                cur[2 * row + 1] = v;
                let parity = ((used >> (j + 1)).count_ones() & 1) as u8;
                dfs(
                    row + 1,
                    used | (1 << j),
                    flip ^ s,
                    sign ^ parity,
                    cur,
                    prefix,
                    out,
                );
            }
        }
    }
    let mut out = Vec::new();
    let mut cur = [0u8; 24];
    dfs(0, 0, 0, 0, &mut cur, prefix, &mut out);
    out
}

pub fn order(prefix: &[u8; PREFIX_LEN]) -> [usize; 24] {
    let mut rows = [0usize; 12];
    for (i, r) in rows.iter_mut().enumerate() {
        *r = i;
    }
    rows[..11].sort_by_key(|&a| prefix[a]);
    let mut q = [0usize; 24];
    for i in 0..12 {
        q[2 * i] = 2 * rows[i];
        q[2 * i + 1] = 2 * rows[i] + 1;
    }
    q
}

pub fn choose(states: &[State], ids: &[usize], used: u32, t: usize, ord: &[usize; 24]) -> i32 {
    let mut best = u64::MAX;
    let mut worst = u64::MAX;
    let mut result: i32 = -1;
    for &q in ord {
        if used >> q & 1 != 0 {
            continue;
        }
        let mut f = [0u64; 12];
        for &i in ids {
            let x = &states[i];
            let idx = x.c[q] as usize + if t == 13 { 6 * x.sign as usize } else { 0 };
            f[idx] += 1;
        }
        let mut score = 0u64;
        let mut mx = 0u64;
        for w in f {
            score += w * w;
            if w > mx {
                mx = w;
            }
        }
        if score < best || (score == best && mx < worst) {
            best = score;
            worst = mx;
            result = q as i32;
        }
    }
    result
}
