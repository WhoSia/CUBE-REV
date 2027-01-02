//! Byte-exact Rust port of
//! `scripts/cuberev-observation/dynamic_error_margin/margin_policy_dp.cpp`.

fn main() {
    let (out, code) = cuberev_core::r030::margin_policy_dp::run();
    print!("{out}");
    std::process::exit(code);
}
