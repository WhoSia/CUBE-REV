//! Byte-for-byte parity of the Rust 0.30 kernels with the committed g++-O2 outputs.
//! The receipts are enforced by `.github/workflows/cuberev030-compatibility.yml`
//! (`g++ ... | tee | diff -u r030_*_receipt.txt`), so equality here is equality
//! with the reference `g++ -O2` stdout and exit code 0.

use std::fs;
use std::path::PathBuf;
use std::process::Command;

fn receipt(name: &str) -> Vec<u8> {
    let mut p = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    p.push("../../scripts/cuberev-observation");
    p.push(name);
    fs::read(p).expect("committed receipt")
}

fn run(bin: &str, args: &[&str]) -> std::process::Output {
    Command::new(bin).args(args).output().expect("spawn binary")
}

#[test]
fn online_greedy_audit_matches_gpp_receipt() {
    let out = run(env!("CARGO_BIN_EXE_r030_online_greedy"), &["--audit"]);
    assert_eq!(out.status.code(), Some(0));
    assert_eq!(out.stdout, receipt("r030_online_greedy_receipt.txt"));
    assert!(out.stderr.is_empty());
}

#[test]
fn full_cube_frame_budget_matches_gpp_receipt() {
    let out = run(env!("CARGO_BIN_EXE_r030_full_cube_frame_budget"), &[]);
    assert_eq!(out.status.code(), Some(0));
    assert_eq!(out.stdout, receipt("r030_full_cube_frame_budget_receipt.txt"));
    assert!(out.stderr.is_empty());
}

#[test]
fn neighborhood_default_matches_gpp_receipt() {
    let out = run(env!("CARGO_BIN_EXE_r030_neighborhood"), &[]);
    assert_eq!(out.status.code(), Some(0));
    assert_eq!(out.stdout, receipt("r030_neighborhood_receipt.txt"));
    assert!(out.stderr.is_empty());
}

#[test]
fn neighborhood_neighbors_cli_edge_case_matches_cpp() {
    let out = run(
        env!("CARGO_BIN_EXE_r030_neighborhood"),
        &["--neighbors", "2", "4", "R", "U", "F'"],
    );
    assert_eq!(out.status.code(), Some(0));
    let expected = "total=262 (includes anchor)\ndistance=1 moves=L  colors=FRLDFULBDBLFULRDRBRUDFBUFRDFRULBDFLURBUDLFBULBRD\ndistance=1 moves=L2  colors=FUFRLBLDDBLFULRDRBRUDFBUFURFULFDRLDBRBUDLFBULBRD\ndistance=1 moves=L'  colors=LBFULDFRDBLFULRDRBRUDFBUFLULBDFRUFRDRBUDLFBULBRD\ndistance=1 moves=R'  colors=LDLBFRFUDBLFULRDDFRBBURULDBFDRFULFURDFLBDRRUBBLU\n";
    assert_eq!(String::from_utf8(out.stdout).unwrap(), expected);
    assert!(out.stderr.is_empty());
}
