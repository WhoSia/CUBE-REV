//! Byte-exact Rust port of
//! `scripts/cuberev-observation/exact_changing_errors/switch_policy_dp.cpp`.

fn main() {
    let (out, code) = cuberev_core::r030::switch_policy_dp::run();
    print!("{out}");
    std::process::exit(code);
}
