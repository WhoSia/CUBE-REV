//! Byte-exact Rust port of `scripts/cuberev-observation/audit_r030_binary_conflict.cpp`.

fn main() {
    print!("{}", cuberev_core::r030::binary_conflict::run());
}
