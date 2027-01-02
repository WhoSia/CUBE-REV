//! Byte-for-byte parity of the seven exact/margin Rust 0.30 kernels with the
//! committed `receipt.txt` sections of `scripts/cuberev-observation`
//! (`dynamic_error_margin` and `exact_changing_errors`,
//! `g++ -std=c++20 -O3`). The receipts hold the `== <program>` blocks printed
//! by each directory's `replay.sh`.

use std::fs;
use std::path::PathBuf;
use std::process::Command;

const DYNAMIC: &str = "dynamic_error_margin/receipt.txt";
const EXACT: &str = "exact_changing_errors/receipt.txt";

fn receipt(rel: &str) -> String {
    let mut p = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    p.push("../../scripts/cuberev-observation");
    p.push(rel);
    fs::read_to_string(p).expect("committed receipt")
}

/// Text of the `== <name>` block up to the next `== ` header, newline included.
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

#[test]
fn margin_bins_match_committed_receipts_byte_for_byte() {
    let cases: [(&str, &str, &str); 7] = [
        (
            env!("CARGO_BIN_EXE_r030_margin_policy_dp"),
            DYNAMIC,
            "margin_policy_dp",
        ),
        (
            env!("CARGO_BIN_EXE_r030_exhaustive_small_codes"),
            DYNAMIC,
            "exhaustive_small_codes",
        ),
        (
            env!("CARGO_BIN_EXE_r030_cube_adversary"),
            DYNAMIC,
            "cube_adversary",
        ),
        (
            env!("CARGO_BIN_EXE_r030_switch_policy_dp"),
            EXACT,
            "switch_policy_dp",
        ),
        (
            env!("CARGO_BIN_EXE_r030_exhaustive_switch_codes"),
            EXACT,
            "exhaustive_switch_codes",
        ),
        (
            env!("CARGO_BIN_EXE_r030_cube_switch_runs"),
            EXACT,
            "cube_switch_runs",
        ),
        (
            env!("CARGO_BIN_EXE_r030_three_errors"),
            EXACT,
            "three_errors",
        ),
    ];
    for (bin, rel, name) in cases {
        let out = Command::new(bin).output().expect("spawn binary");
        assert_eq!(out.status.code(), Some(0), "{name}");
        assert!(out.stderr.is_empty(), "{name} stderr");
        assert_eq!(
            String::from_utf8(out.stdout).expect("utf8"),
            section(rel, name),
            "{name}"
        );
    }
}
