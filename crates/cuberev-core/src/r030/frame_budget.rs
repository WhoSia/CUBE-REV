//! Port of `scripts/cuberev-observation/audit_r030_full_cube_frame_budget.cpp`.
//! Full 48-sticker edge/corner sector DP controls for paired-frame error budgets.

use super::frame_dp::{
    dec128, joint_count, legal, parity, sector_dp, Obs, COLORS, CORNER_TYPES, EDGE_TYPES,
};
use super::frame_rng::Mt19937;
use std::fmt::Write as _;

fn trial_observations(
    rng: &mut Mt19937,
    trial: usize,
    er: &[usize],
    cr: &[usize],
) -> Result<(Vec<Obs>, Vec<Obs>), i32> {
    let mut ep: Vec<usize> = (0..12).collect();
    let mut cp: Vec<usize> = (0..8).collect();
    rng.shuffle(&mut ep);
    rng.shuffle(&mut cp);
    if parity(&ep) != parity(&cp) {
        cp.swap(0, 1);
    }
    let mut eo = [0u8; 12];
    let mut co = [0u8; 8];
    let mut sum = 0u8;
    for i in 0..11 {
        eo[i] = (rng.below(6) % 2) as u8;
        sum ^= eo[i];
    }
    eo[11] = sum;
    let mut tsum = 0u8;
    for i in 0..7 {
        co[i] = (rng.below(6) % 3) as u8;
        tsum = (tsum + co[i]) % 3;
    }
    co[7] = (3 - tsum) % 3;
    let mut re = Vec::with_capacity(24);
    let mut rc = Vec::with_capacity(24);
    for i in 0..12 {
        for s in 0..2 {
            re.push(EDGE_TYPES[ep[i]].as_bytes()[(s + eo[i] as usize) % 2]);
        }
    }
    for i in 0..8 {
        for s in 0..3 {
            rc.push(CORNER_TYPES[cp[i]].as_bytes()[(s + co[i] as usize) % 3]);
        }
    }
    if !legal(&re, &EDGE_TYPES, 2, parity(&ep)) || !legal(&rc, &CORNER_TYPES, 3, parity(&cp)) {
        return Err(6);
    }
    let fa = (trial * 7 + 3) % 46;
    let mut fb = (trial * 13 + 19) % 46;
    if fa == fb {
        fb = (fb + 1) % 46;
    }
    let mut qe = Vec::with_capacity(46);
    let mut qc = Vec::with_capacity(46);
    for t in 0..46 {
        let mut x = re[er[t]];
        let mut y = rc[cr[t]];
        if t == fa || t == fb {
            let xi = COLORS.iter().position(|&c| c == x).unwrap();
            let yi = COLORS.iter().position(|&c| c == y).unwrap();
            x = COLORS[(xi + 1 + trial) % 6];
            y = COLORS[(yi + 2 + trial) % 6];
        }
        qe.push(Obs { frame: t, slot: er[t], reply: x });
        qc.push(Obs { frame: t, slot: cr[t], reply: y });
    }
    Ok((qe, qc))
}

pub fn run() -> (String, i32) {
    let aedge: Vec<u8> = EDGE_TYPES.concat().into_bytes();
    let acorner: Vec<u8> = CORNER_TYPES.concat().into_bytes();
    let mut bedge = aedge.clone();
    bedge[1] = aedge[3];
    bedge[3] = aedge[5];
    bedge[5] = aedge[1];
    if !legal(&aedge, &EDGE_TYPES, 2, 0)
        || !legal(&bedge, &EDGE_TYPES, 2, 0)
        || !legal(&acorner, &CORNER_TYPES, 3, 0)
    {
        return (String::new(), 2);
    }
    let mut ee24 = Vec::with_capacity(24);
    let mut cc24 = Vec::with_capacity(24);
    for t in 0..24 {
        let er = if t == 3 || t == 5 { bedge[t] } else { aedge[t] };
        ee24.push(Obs { frame: t, slot: t, reply: er });
        cc24.push(Obs { frame: t, slot: t, reply: acorner[t] });
    }
    let mut er = Vec::new();
    let mut cr = Vec::new();
    for i in 0..24 {
        let reps = if i < 2 { 1 } else { 2 };
        for _ in 0..reps {
            er.push(i);
            cr.push(i);
