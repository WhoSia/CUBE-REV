//! Port of `scripts/cuberev-observation/audit_r030_neighborhood.cpp` (0.30).

pub mod ball;
pub mod certificates;
pub mod cube48;
pub mod default;
pub mod pattern;
pub mod policy;
pub mod recover;
pub mod targets;

use cube48::Cube48;

/// Entry point matching the C++ `main(argc, argv)` contract.
pub fn run(args: &[String]) -> (String, i32) {
    if !args.is_empty() {
        if args[0] == "--neighbors" {
            return recover::neighbors(&Cube48::new(), args);
        }
        return (String::new(), 2);
    }
    (default::run(), 0)
}

/// `--neighbors` exit code also uses this helper for CLI parsing tests.
pub fn parse_move(s: &str) -> i32 {
    recover::parse(s)
}

/// Render a move index exactly as the C++ reference `name()` does.
pub fn move_name(q: usize) -> String {
    recover::name(q)
}
