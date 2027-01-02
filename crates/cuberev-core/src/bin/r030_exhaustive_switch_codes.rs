//! Byte-exact Rust port of
//! `scripts/cuberev-observation/exact_changing_errors/exhaustive_switch_codes.cpp`.
//! `argv[1]`: `reevaluate`, `distance2`, `shorttail`, or absent.

fn main() {
    let arg = std::env::args().nth(1);
    let (out, code) = cuberev_core::r030::exhaustive_switch_codes::run(arg.as_deref());
    print!("{out}");
    std::process::exit(code);
}
