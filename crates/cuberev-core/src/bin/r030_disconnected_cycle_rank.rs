//! Byte-exact Rust port of
//! `scripts/cuberev-observation/audit_r030_disconnected_cycle_rank.cpp`.

fn main() {
    print!("{}", cuberev_core::r030::disconnected_cycle_rank::run());
}
