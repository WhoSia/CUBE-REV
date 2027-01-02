//! Shared helpers for the 0.30 compatibility audit kernel ports.
//!
//! These mirror the small `std`/C++ idioms the reference programs repeat
//! (`std::next_permutation`, inversion-sign parity, Laplace determinant, and
//! the twelve fixed edge-address endpoints of the solved edge state).

/// Endpoints of the twelve fixed edge addresses.
pub const EDGES: [(usize, usize); 12] = [
    (0, 1),
    (0, 2),
    (0, 4),
    (0, 5),
    (3, 1),
    (3, 2),
    (3, 4),
    (3, 5),
    (2, 1),
    (2, 4),
    (5, 4),
    (5, 1),
];

/// `std::next_permutation`: rearranges to the next lexicographic permutation.
/// Returns `false` (and resets to the first permutation) on the last one.
pub fn next_permutation<T: Ord>(a: &mut [T]) -> bool {
    let n = a.len();
    if n < 2 {
        return false;
    }
    let mut i = n - 1;
    while i > 0 && a[i - 1] >= a[i] {
        i -= 1;
    }
    if i == 0 {
        a.reverse();
        return false;
    }
    let mut j = n - 1;
    while a[j] <= a[i - 1] {
        j -= 1;
    }
    a.swap(i - 1, j);
    a[i..].reverse();
    true
}

/// Parity of the number of strict inversions (`a[i] > a[j]`).
pub fn inversion_parity<T: Ord>(a: &[T]) -> i32 {
    let mut p = 0i32;
    for i in 0..a.len() {
        for j in i + 1..a.len() {
            p ^= (a[i] > a[j]) as i32;
        }
    }
    p
}

/// Laplace-expansion determinant of a square integer matrix (`det(empty) = 1`).
pub fn det(a: &[Vec<i32>]) -> i32 {
    if a.is_empty() {
        return 1;
    }
    let mut s = 0i32;
    for j in 0..a.len() {
        let mut b: Vec<Vec<i32>> = Vec::with_capacity(a.len() - 1);
        for i in 1..a.len() {
            let mut r = Vec::with_capacity(a.len() - 1);
            for l in 0..a.len() {
                if l != j {
                    r.push(a[i][l]);
                }
            }
            b.push(r);
        }
        s += (if j % 2 == 1 { -1 } else { 1 }) * a[0][j] * det(&b);
    }
    s
}
