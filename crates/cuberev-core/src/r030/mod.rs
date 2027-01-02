//! CUBE-REV 0.30 active intermediate-stage kernels ported from the
//! `scripts/cuberev-observation` C++ reference programs with byte-exact stdout.

pub mod binary_conflict;
pub mod connected_graph;
pub mod cube_adversary;
pub mod cube_switch_runs;
pub mod disconnected_cycle_rank;
pub mod exhaustive_small_codes;
pub mod exhaustive_switch_codes;
pub mod fixed_certificate_masks;
pub mod frame_budget;
pub mod frame_dp;
pub mod frame_rng;
pub mod kernel_util;
pub mod margin_policy_dp;
pub mod neighborhood;
pub mod planner;
pub mod planner_audit;
pub mod switch_policy_dp;
pub mod terminal_cycle;
pub mod three_errors;
pub mod terminal_forest;
pub mod two_block;
pub mod typei_cycle_forest;
