//! Port of `scripts/cuberev-observation/dynamic_error_margin/cube_adversary.cpp`.
//! Structural check and end-to-end adversarial runs on the 24-frame paired
//! cube code (edges and corners). The shared `Ctx` is reused by
//! `cube_switch_runs` and `three_errors`, which include this file in C++.

use super::frame_rng::Mt19937;
use std::collections::{BTreeMap, HashMap};

pub type W = [i32; 24];

pub const COL: &str = "URFDLB";
pub const EN: [&str; 12] = [
    "UF", "UR", "UB", "UL", "DF", "DR", "DB", "DL", "FR", "FL", "BR", "BL",
];
pub const CN: [&str; 8] = ["UFR", "URB", "ULF", "UBL", "DRF", "DBR", "DFL", "DLB"];

/// `COL.find(EN[i][j])` for the twelve edge addresses.
pub const EL: [[i32; 2]; 12] = [
    [0, 2],
    [0, 1],
    [0, 5],
    [0, 4],
    [3, 2],
    [3, 1],
    [3, 5],
    [3, 4],
    [2, 1],
    [2, 4],
    [5, 1],
    [5, 4],
];

/// `COL.find(CN[i][j])` for the eight corner addresses.
pub const CL: [[i32; 3]; 8] = [
    [0, 2, 1],
    [0, 1, 5],
    [0, 4, 2],
    [0, 5, 4],
    [3, 1, 2],
    [3, 5, 1],
    [3, 2, 4],
    [3, 4, 5],
];

pub struct Half {
    pub s: W,
    pub sign: i32,
    pub mask: u32,
}

#[allow(clippy::too_many_arguments)]
fn rec(
    edge: bool,
    y: &W,
    rad: u32,
    row: usize,
    used: u32,
    par: i32,
    ori: usize,
    mask: u32,
    cur: &mut W,
    out: &mut Vec<Half>,
) {
    let r = if edge { 12 } else { 8 };
    let k = if edge { 2 } else { 3 };
    if row == r {
        if ori == 0 {
            out.push(Half {
                s: *cur,
                sign: par,
                mask,
            });
        }
        return;
    }
    for l in 0..r {
        if (used >> l) & 1 == 0 {
            let inv = ((used >> (l + 1)).count_ones() & 1) as i32;
            for o in 0..k {
                let mut m = mask;
                for j in 0..k {
                    let c = if edge {
                        EL[l][(j + o) % k]
                    } else {
                        CL[l][(j + o) % k]
                    };
                    cur[row * k + j] = c;
                    if c != y[row * k + j] {
                        m |= 1 << (row * k + j);
                    }
                }
                if m.count_ones() <= rad {
