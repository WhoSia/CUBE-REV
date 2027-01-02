//! Byte-exact Rust port of `scripts/cuberev-observation/plan_r030_online_greedy.cpp`.

use cuberev_core::r030::planner_audit::run_cli;
use std::io;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let stdin = io::stdin();
    let mut input = stdin.lock();
    let stdout = io::stdout();
    let stderr = io::stderr();
    let mut out = stdout.lock();
    let mut err = stderr.lock();
    let code = run_cli(&args, &mut input, &mut out, &mut err);
    std::process::exit(code);
}
