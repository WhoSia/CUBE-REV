//! Byte-exact Rust port of
//! `scripts/cuberev-observation/audit_r030_fixed_certificate_masks.cpp`.

fn main() {
    print!("{}", cuberev_core::r030::fixed_certificate_masks::run());
}
