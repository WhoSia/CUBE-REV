//! Byte-exact Rust port of
//! `scripts/cuberev-observation/audit_r030_full_cube_frame_budget.cpp`.

fn main() {
    let (out, code) = cuberev_core::r030::frame_budget::run();
    print!("{}", out);
    std::process::exit(code);
}
