//! Byte-exact Rust port of
//! `scripts/cuberev-observation/exact_changing_errors/cube_switch_runs.cpp`.

fn main() {
    let (out, code) = cuberev_core::r030::cube_switch_runs::run();
    print!("{out}");
    std::process::exit(code);
}
