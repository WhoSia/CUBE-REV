//! Invariant controls for the exact/margin kernels: the C++ colour tables, the
//! standard MT19937 requirement vector, and the near-ball geometry behind the
//! cube protocol.

use cuberev_core::r030::cube_adversary::{h, near, Ctx, CL, CN, COL, EL, EN};
use cuberev_core::r030::frame_rng::Mt19937;

#[test]
fn colour_tables_are_the_col_find_of_the_sticker_names() {
    for i in 0..12 {
        for j in 0..2 {
            let c = EN[i].chars().nth(j).unwrap();
            assert_eq!(EL[i][j], COL.find(c).unwrap() as i32, "EL[{i}][{j}]");
        }
    }
    for i in 0..8 {
        for j in 0..3 {
            let c = CN[i].chars().nth(j).unwrap();
            assert_eq!(CL[i][j], COL.find(c).unwrap() as i32, "CL[{i}][{j}]");
        }
    }
}

#[test]
fn mt19937_matches_the_standard_requirement_vector() {
    // C++ [rand.predef]: the 10000th consecutive output of mt19937 seeded with
    // 5489 is 4123659995; the first output is 3499211612.
    let mut g = Mt19937::new(5489);
    assert_eq!(g.next_u32(), 3_499_211_612);
    for _ in 1..9_999 {
        g.next_u32();
    }
    assert_eq!(g.next_u32(), 4_123_659_995);
}

#[test]
fn libstdcxx_shuffle_permutes_and_is_deterministic() {
    let mut a: Vec<u32> = (0..12).collect();
    let mut g = Mt19937::new(1223);
    g.shuffle_libstdcxx(&mut a);
    let mut sorted = a.clone();
    sorted.sort_unstable();
    assert_eq!(sorted, (0..12).collect::<Vec<u32>>());
    assert_ne!(a, (0..12).collect::<Vec<u32>>());
    let mut b: Vec<u32> = (0..12).collect();
    let mut g = Mt19937::new(1223);
    g.shuffle_libstdcxx(&mut b);
    assert_eq!(a, b);
    let mut empty: [u32; 0] = [];
    g.shuffle_libstdcxx(&mut empty);
    let mut one = [7u32];
    g.shuffle_libstdcxx(&mut one);
    assert_eq!(one, [7]);
}

#[test]
fn first_legal_frame_has_a_one_plus_forty_eight_radius_three_ball() {
    let mut ctx = Ctx::new();
    let x = ctx.legal();
    assert_eq!(near(&x, 0), vec![x]);
    let v = near(&x, 3);
    let d = |y: &[i32; 24]| h(&x, y);
    assert_eq!(v.len(), 49);
    assert_eq!(v.iter().filter(|y| d(y) == 0).count(), 1);
    assert_eq!(v.iter().filter(|y| d(y) == 3).count(), 48);
    assert!(v.iter().all(|y| d(y) == 0 || d(y) == 3));
    // N2(w) is near(w, 2) behind the cache and repeats identically
    let a = ctx.n2(&x);
    assert_eq!(a, near(&x, 2));
    assert_eq!(ctx.n2(&x), a);
    assert_eq!(h(&x, &x), 0);
    assert_eq!(h(&x, &v[1]), h(&v[1], &x));
}
