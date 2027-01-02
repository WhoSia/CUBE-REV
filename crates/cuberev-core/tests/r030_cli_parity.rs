//! Edge and negative controls for the Rust 0.30 ports (exit codes, stderr, scans).

use cuberev_core::r030::neighborhood::{move_name, parse_move};
use cuberev_core::r030::planner::{enumerate, State, PREFIX_LEN};
use std::io::Write;
use std::process::{Command, Stdio};

fn run_stdin(bin: &str, args: &[&str], input: &[u8]) -> std::process::Output {
    let mut child = Command::new(bin)
        .args(args)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .expect("spawn");
    child.stdin.as_mut().unwrap().write_all(input).unwrap();
    child.wait_with_output().expect("output")
}

#[test]
fn planner_usage_and_invalid_inputs_exit_two() {
    let bin = env!("CARGO_BIN_EXE_r030_online_greedy");
    let out = run_stdin(bin, &[], b"");
    assert_eq!(out.status.code(), Some(2));
    assert!(String::from_utf8_lossy(&out.stderr).starts_with("Usage: planner --audit OR planner PREFIX"));
    let out = run_stdin(bin, &["short"], b"");
    assert_eq!(out.status.code(), Some(2));
    assert_eq!(out.stderr, b"invalid prefix\n");
    let out = run_stdin(bin, &["URFDLBURFDX"], b"");
    assert_eq!(out.status.code(), Some(2));
    assert_eq!(out.stderr, b"invalid color\n");
    let out = run_stdin(bin, &["URFDLBURFDL"], b"");
    assert_eq!(out.status.code(), Some(2));
    assert_eq!(
        out.stdout,
        b"candidates=6400 READ address 23 (row 11, side 1): "
    );
}

#[test]
fn planner_interactive_fixed_transcript_matches_cpp() {
    // C++ `plan_r030_online_greedy URFDLBURFDL` with the C++ state
    // (URRDFUDFLUBDUBRFFLDLLBBR, sign 1) and the C++ reply tokens.
    let bin = env!("CARGO_BIN_EXE_r030_online_greedy");
    let transcript = b"R\nD\nR\n1\nU\nU\nF\nF\n";
    let out = run_stdin(bin, &["URFDLBURFDL"], transcript);
    assert_eq!(out.status.code(), Some(0));
    let text = String::from_utf8(out.stdout).unwrap();
    assert!(text.ends_with("IDENTIFIED after 17 edge reads: URRDFUDFLUBDUBRFFLDLLBBR\n"));
    assert_eq!(text.len(), 373);
    assert!(out.stderr.is_empty());
}

#[test]
fn planner_enumerate_respects_prefix_and_orientation_parity() {
    let prefix: [u8; PREFIX_LEN] = [0, 1, 2, 3, 4, 5, 0, 1, 2, 3, 4];
    let states: Vec<State> = enumerate(&prefix);
    assert_eq!(states.len(), 6400);
    for st in &states {
        for i in 0..11 {
            assert_eq!(st.c[2 * i], prefix[i]);
        }
        // Every edge label appears exactly once: each of the six colours
        // occurs on exactly four edge stickers across the twelve rows.
        let mut counts = [0usize; 6];
        for row in 0..12 {
            let a = st.c[2 * row] as usize;
            let b = st.c[2 * row + 1] as usize;
            assert_ne!(a, b);
            counts[a] += 1;
            counts[b] += 1;
        }
        assert_eq!(counts, [4; 6]);
    }
}

#[test]
fn neighborhood_invalid_cli_exits_two() {
    let bin = env!("CARGO_BIN_EXE_r030_neighborhood");
    for args in [
        vec!["--neighbors", "5", "1"],
        vec!["--neighbors", "2"],
        vec!["--neighbors", "x", "1"],
        vec!["bogus"],
    ] {
        let out = Command::new(bin).args(&args).output().unwrap();
        assert_eq!(out.status.code(), Some(2), "args={args:?}");
        assert!(out.stdout.is_empty());
    }
}

#[test]
fn move_names_roundtrip_all_eighteen_generators() {
    let mut names = std::collections::BTreeSet::new();
    for q in 0..18 {
        let n = move_name(q);
        assert_eq!(parse_move(&n), q as i32, "name={n}");
        assert!(names.insert(n));
    }
}
