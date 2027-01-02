//! Byte-exact Rust port of
//! `scripts/cuberev-observation/dynamic_error_margin/exhaustive_small_codes.cpp`.
//! `argv[1]` present selects the minimum-distance-2 negative control.

fn main() {
    let arg = std::env::args().nth(1);
    let (out, code) = cuberev_core::r030::exhaustive_small_codes::run(arg.as_deref());
    print!("{out}");
    std::process::exit(code);
}
