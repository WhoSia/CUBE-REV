//! Focused invariant controls for the shared 0.30 audit-kernel helpers and the
//! in-process library entry points of the cheapest ports.

use cuberev_core::r030::fixed_certificate_masks::classify_mask;
use cuberev_core::r030::kernel_util::{det, inversion_parity, next_permutation, EDGES};
use cuberev_core::r030::{terminal_forest, typei_cycle_forest};
use std::fs;
use std::path::PathBuf;

fn receipt_text(name: &str) -> String {
    let mut p = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    p.push("../../scripts/cuberev-observation");
    p.push(name);
    fs::read_to_string(p).expect("committed receipt")
}

#[test]
fn edge_address_table_is_the_twelve_fixed_solved_endpoints() {
    assert_eq!(EDGES.len(), 12);
    let mut deg = [0usize; 6];
    for &(u, v) in &EDGES {
        assert_ne!(u, v);
        assert!(u < 6 && v < 6);
        deg[u] += 1;
        deg[v] += 1;
    }
    assert_eq!(deg, [4, 4, 4, 4, 4, 4]);
}

#[test]
fn next_permutation_enumerates_multiset_orders_and_resets() {
    let mut a = [1, 1, 2];
    let mut seen = vec![a];
    while next_permutation(&mut a) {
        seen.push(a);
    }
    assert_eq!(seen, vec![[1, 1, 2], [1, 2, 1], [2, 1, 1]]);
    assert_eq!(a, [1, 1, 2]);
    let mut one = [0usize];
    assert!(!next_permutation(&mut one));
    let mut empty: [i32; 0] = [];
    assert!(!next_permutation(&mut empty));
}

#[test]
fn inversion_parity_ignores_equal_pairs() {
    assert_eq!(inversion_parity(&[0usize, 1, 2]), 0);
    assert_eq!(inversion_parity(&[0usize, 2, 1]), 1);
    assert_eq!(inversion_parity(&[3usize, 2, 1, 0]), 0);
    assert_eq!(inversion_parity(&[2usize, 1, 0]), 1);
    assert_eq!(inversion_parity(&[1usize, 1, 0]), 0);
    assert!(inversion_parity::<usize>(&[]).eq(&0));
}

#[test]
fn determinant_matches_laplace_expansion_on_small_matrices() {
    assert_eq!(det(&[]), 1);
    assert_eq!(det(&[vec![7]]), 7);
    let triangle = vec![vec![4, -1, -1], vec![-1, 4, -1], vec![-1, -1, 4]];
    assert_eq!(det(&triangle), 50);
    assert_eq!(det(&[vec![1, 0], vec![0, 1]]), 1);
    assert_eq!(det(&[vec![0, 1], vec![1, 0]]), -1);
}

#[test]
fn classify_mask_refuses_blank_or_malformed_masks() {
    assert_eq!(classify_mask(0), 0); // every address blank
    assert_eq!(classify_mask(0x00ff_fff0), 0); // two blank addresses
    assert_eq!(classify_mask(0x00ff_fffc), 0); // one blank, all endpoints on one colour
}

#[test]
fn cheap_library_runs_equal_committed_receipts() {
    assert_eq!(terminal_forest::run(), receipt_text("r030_terminal_forest_receipt.txt"));
    assert_eq!(
        typei_cycle_forest::run(),
        receipt_text("r030_typeI_cycle_forest_receipt.txt")
    );
}
