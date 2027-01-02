//! Byte-exact Rust port of
//! `scripts/cuberev-observation/audit_r030_terminal_cycle_structure.cpp`.

fn main() {
    print!("{}", cuberev_core::r030::terminal_cycle::run());
}
