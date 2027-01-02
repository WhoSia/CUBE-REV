//! Byte-exact Rust port of
//! `scripts/cuberev-observation/audit_r030_terminal_forest_counts.cpp`.

fn main() {
    print!("{}", cuberev_core::r030::terminal_forest::run());
}
