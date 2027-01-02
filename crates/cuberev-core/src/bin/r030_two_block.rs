//! Byte-exact Rust port of `scripts/cuberev-observation/audit_r030_two_block.cpp`.

fn main() {
    print!("{}", cuberev_core::r030::two_block::run());
}
