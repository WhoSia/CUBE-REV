//! Byte-for-byte parity of the remaining eight Rust 0.30 compatibility
//! kernels with the committed g++ -O2 receipts. The receipts are enforced by
//! `.github/workflows/cuberev030-compatibility.yml` (`g++ ... | tee | diff -u`),
//! so equality here is equality with the reference `g++ -O2` stdout.

use std::fs;
use std::path::PathBuf;
use std::process::Command;

fn receipt(name: &str) -> Vec<u8> {
    let mut p = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    p.push("../../scripts/cuberev-observation");
    p.push(name);
    fs::read(p).expect("committed receipt")
}

fn bin(name: &str) -> &'static str {
    match name {
        "r030_binary_conflict" => env!("CARGO_BIN_EXE_r030_binary_conflict"),
        "r030_terminal_cycle" => env!("CARGO_BIN_EXE_r030_terminal_cycle"),
        "r030_terminal_forest" => env!("CARGO_BIN_EXE_r030_terminal_forest"),
        "r030_typei_cycle_forest" => env!("CARGO_BIN_EXE_r030_typei_cycle_forest"),
        "r030_fixed_certificate_masks" => env!("CARGO_BIN_EXE_r030_fixed_certificate_masks"),
        "r030_two_block" => env!("CARGO_BIN_EXE_r030_two_block"),
        "r030_connected_graph" => env!("CARGO_BIN_EXE_r030_connected_graph"),
        "r030_disconnected_cycle_rank" => env!("CARGO_BIN_EXE_r030_disconnected_cycle_rank"),
        other => panic!("unknown binary {other}"),
    }
}

const CASES: [(&str, &str); 8] = [
    ("r030_binary_conflict", "r030_binary_conflict_receipt.txt"),
    ("r030_terminal_cycle", "r030_terminal_cycle_receipt.txt"),
    ("r030_terminal_forest", "r030_terminal_forest_receipt.txt"),
    ("r030_typei_cycle_forest", "r030_typeI_cycle_forest_receipt.txt"),
    ("r030_fixed_certificate_masks", "r030_fixed_certificate_masks_receipt.txt"),
    ("r030_two_block", "r030_two_block_receipt.txt"),
    ("r030_connected_graph", "r030_connected_graph_receipt.txt"),
    ("r030_disconnected_cycle_rank", "r030_disconnected_cycle_rank_receipt.txt"),
];

#[test]
fn rem8_bins_match_gpp_receipts_byte_for_byte() {
    for (name, rec) in CASES {
        let out = Command::new(bin(name)).output().expect("spawn binary");
        assert_eq!(out.status.code(), Some(0), "{name}");
        assert!(out.stderr.is_empty(), "{name} stderr");
        assert_eq!(out.stdout, receipt(rec), "{name}");
    }
}
