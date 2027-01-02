//! Byte-exact Rust port of
//! `scripts/cuberev-observation/dynamic_error_margin/cube_adversary.cpp`.

fn main() {
    let (out, code) = cuberev_core::r030::cube_adversary::run();
    print!("{out}");
    std::process::exit(code);
}
