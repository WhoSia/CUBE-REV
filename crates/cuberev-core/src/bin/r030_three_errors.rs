//! Byte-exact Rust port of
//! `scripts/cuberev-observation/exact_changing_errors/three_errors.cpp`.

fn main() {
    let (out, code) = cuberev_core::r030::three_errors::run();
    print!("{out}");
    std::process::exit(code);
}
