//! Negative controls, the re-evaluated finish and argv/stdin/cwd edge controls
//! for the seven exact/margin kernels. `replay.sh` records only `tail -1` of
//! each negative-control run in the receipt, so the last stdout line must
//! equal that receipt line.

use std::fs;
use std::io::Write;
use std::path::PathBuf;
use std::process::{Command, Stdio};

const DYNAMIC: &str = "dynamic_error_margin/receipt.txt";
const EXACT: &str = "exact_changing_errors/receipt.txt";

fn receipt(rel: &str) -> String {
    let mut p = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    p.push("../../scripts/cuberev-observation");
    p.push(rel);
    fs::read_to_string(p).expect("committed receipt")
}

fn section(rel: &str, name: &str) -> String {
    let text = receipt(rel);
    let marker = format!("== {name}\n");
    let start = text.find(&marker).expect("section marker") + marker.len();
    let rest = &text[start..];
    match rest.find("\n== ") {
        Some(end) => rest[..=end].to_string(),
        None => rest.to_string(),
    }
}

fn line_starting_with(rel: &str, prefix: &str) -> String {
    receipt(rel)
        .lines()
        .find(|l| l.starts_with(prefix))
        .expect("receipt line")
        .to_string()
        + "\n"
}

fn last_line(stdout: &[u8]) -> String {
    let text = String::from_utf8_lossy(stdout);
    text.lines().last().unwrap_or("").to_string() + "\n"
}

fn run(bin: &str, args: &[&str]) -> (i32, String, String) {
    let out = Command::new(bin).args(args).output().expect("spawn binary");
    (
        out.status.code().unwrap_or(-1),
        String::from_utf8(out.stdout).expect("utf8"),
        String::from_utf8(out.stderr).expect("utf8"),
    )
}

#[test]
fn negative_controls_match_the_receipt_tails() {
    let small = env!("CARGO_BIN_EXE_r030_exhaustive_small_codes");
    let (code, out, err) = run(small, &["distance2"]);
    assert_eq!(code, 1);
    assert!(err.is_empty());
    assert_eq!(out.lines().count(), 4);
    assert_eq!(
        last_line(out.as_bytes()),
        line_starting_with(DYNAMIC, "n6 q2 e4 |C|4 Lam2 worst 20")
    );
    // any argument selects the same minimum-distance-2 control (argc > 1)
    let (code2, out2, err2) = run(small, &["--help"]);
    assert_eq!((code2, out2.as_str(), err2.as_str()), (1, out.as_str(), ""));

    let switch = env!("CARGO_BIN_EXE_r030_exhaustive_switch_codes");
    let (code, out, err) = run(switch, &["distance2"]);
    assert_eq!(code, 1);
    assert!(err.is_empty());
    assert_eq!(out.lines().count(), 3);
    assert_eq!(
        last_line(out.as_bytes()),
        line_starting_with(
            EXACT,
            "n6 q2 e2 |C|3 Lam1 tau1 worst 9 main 11 bound 12 switches 8 FAIL"
        )
    );
    let (code, out, err) = run(switch, &["shorttail"]);
    assert_eq!(code, 1);
    assert!(err.is_empty());
    assert_eq!(out.lines().count(), 1);
    assert_eq!(
        last_line(out.as_bytes()),
        line_starting_with(
