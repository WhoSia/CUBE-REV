//! Byte-exact Rust port of `scripts/cuberev-observation/audit_r030_neighborhood.cpp`.

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let (out, code) = cuberev_core::r030::neighborhood::run(&args);
    print!("{}", out);
    std::process::exit(code);
}
