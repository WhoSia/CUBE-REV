//! Global edge-certificate and corner target projections for the 0.30 audit.

use super::cube48::State;

pub fn edge_target(cert: &[u32], s: &State, used: u32) -> u32 {
    let mut rel = 0u32;
    for i in 0..24usize {
        if used >> s[i] & 1 != 0 {
            rel |= 1u32 << i;
        }
    }
    let mut best: i32 = -1;
    let mut chosen = 0u32;
    for &x in cert {
        let n = (x & rel).count_ones() as i32;
        if n > best {
            best = n;
            chosen = x;
        }
    }
    let mut mask = 0u32;
    for i in 0..24usize {
        if chosen >> i & 1 != 0 {
            mask |= 1u32 << s[i];
        }
    }
    assert_eq!(mask.count_ones(), 17);
    mask
}

pub fn corner_target(used: u32) -> u32 {
    let mut omit = 0usize;
    let mut best: i32 = -1;
    for i in 0..8usize {
        let raw = (used >> (3 * i)) & 7;
        let n = 2i32.saturating_sub(raw.count_ones() as i32).max(0);
        if n > best {
            best = n;
            omit = i;
        }
    }
    let mut target = 0u32;
    for i in 0..8usize {
        if i == omit {
            continue;
        }
        let mut b = (used >> (3 * i)) & 7;
        while b.count_ones() < 2 {
            let low = (!b & 7) & (7 + 1 - (!b & 7));
            b |= low & 7;
        }
        while b.count_ones() > 2 {
            b &= b - 1;
        }
        target |= b << (3 * i);
    }
    assert_eq!(target.count_ones(), 14);
    target
}
