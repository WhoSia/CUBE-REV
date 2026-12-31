//! CUBE-REV clean-room M*(L) horizon enumerator (std-only Rust).
//!
//! Independent re-enumeration of the frozen 12-slot UR-edge orientation model:
//!   L=5  18^5 words        -> partition census, rank split, coverage masks
//!   L=6  18^6 words        -> rank>=5 census + collision-inclusion kernel +
//!                             independent replay of the P7 three-word gate chain
//!   L=7  q=3,4,5 words     -> max rank 10 (no rank-11 word)
//!   L=8  q=5,6 words       -> rank histogram + max rank 11 (no rank-12 word)
//!
//! Inputs are produced by cube_model.py: 18x24 transition maps and the 1,192
//! source masks.  No code from scripts/cuberev-019/** is used or copied.

use std::collections::{HashMap, HashSet};
use std::env;
use std::fs;
use std::io::{BufWriter, Write};
use std::thread;

type Cov = [u64; 19]; // 1,192 bits
const NB: usize = 19;

fn load_maps(path: &str) -> Vec<[u8; 24]> {
    let txt = fs::read_to_string(path).expect("maps file");
    let mut out = Vec::new();
    for line in txt.lines().filter(|l| !l.trim().is_empty()) {
        let v: Vec<u8> = line.split_whitespace().map(|x| x.parse::<u8>().unwrap()).collect();
        assert_eq!(v.len(), 24, "map must have 24 entries");
        let mut m = [0u8; 24];
        m.copy_from_slice(&v);
        out.push(m);
    }
    assert_eq!(out.len(), 18, "18 actions required");
    out
}

fn load_bases(path: &str) -> Vec<u16> {
    let txt = fs::read_to_string(path).expect("bases file");
    let v: Vec<u16> = txt.split_whitespace().map(|x| x.parse::<u16>().unwrap()).collect();
    assert_eq!(v.len(), 1192, "1,192 source masks required");
    v
}

fn pair_bit(i: usize, j: usize) -> u128 {
    let (a, b) = if i < j { (i, j) } else { (j, i) };
    // pairs (0,1)..(0,11), (1,2)..(1,11), ..., (10,11)
    let start = if a == 0 { 0 } else { 11 * a - (a * (a - 1)) / 2 };
    let idx = start + (b - a - 1);
    debug_assert!(idx < 66);
    1u128 << idx
}

fn pair_masks_for_bases(bases: &[u16]) -> Vec<u128> {
    let mut out = Vec::with_capacity(bases.len());
    for &m in bases {
        let mut q = 0u128;
        for i in 0..12 {
            if m & (1 << i) == 0 {
                continue;
            }
            for j in (i + 1)..12 {
                if m & (1 << j) != 0 {
                    q |= pair_bit(i, j);
                }
            }
        }
        out.push(q);
    }
    out
}

#[inline]
fn canonical_key(code: &[u8; 12]) -> u64 {
    let mut label: [u8; 128] = [255u8; 128];
    let mut next = 0u8;
    let mut key = 0u64;
    for p in 0..12 {
        let c = code[p] as usize;
        let mut l = label[c];
        if l == 255 {
            l = next;
            next += 1;
            label[c] = l;
        }
        key |= (l as u64) << (4 * p);
    }
    key
}

fn rank_of_key(key: u64) -> u8 {
    let mut seen = 0u16;
    for p in 0..12 {
        let l = ((key >> (4 * p)) & 15) as u16;
        seen |= 1 << l;
    }
    seen.count_ones() as u8
}

fn bmask_of_key(key: u64) -> u128 {
    let mut lab = [0u8; 12];
    for p in 0..12 {
        lab[p] = ((key >> (4 * p)) & 15) as u8;
    }
    let mut b = 0u128;
    for i in 0..12 {
        for j in (i + 1)..12 {
            if lab[i] == lab[j] {
                b |= pair_bit(i, j);
            }
        }
    }
    b
}

fn coverage_from_b(b: u128, qbasis: &[u128]) -> Cov {
    let mut cov = [0u64; NB];
    for (idx, &q) in qbasis.iter().enumerate() {
        if b & q == 0 {
            cov[idx >> 6] |= 1u64 << (idx & 63);
        }
    }
    cov
}

fn cov_popcount(c: &Cov) -> u32 {
    c.iter().map(|w| w.count_ones()).sum()
}

fn cov_subset(a: &Cov, b: &Cov) -> bool {
    // a subset of b
    for k in 0..NB {
        if a[k] & !b[k] != 0 {
            return false;
        }
    }
    true
}


fn cov_missing(a: &Cov) -> Cov {
    // complement inside 1,192 bits
    let mut c = [0u64; NB];
    for k in 0..NB {
        c[k] = !a[k];
    }
    c[NB - 1] &= (1u64 << 40) - 1; // 1192 = 18*64 + 40
    c
}

fn cov_and(a: &Cov, b: &Cov) -> Cov {
    let mut c = [0u64; NB];
    for k in 0..NB {
        c[k] = a[k] & b[k];
    }
    c
}

fn cov_is_zero(a: &Cov) -> bool {
    a.iter().all(|&w| w == 0)
}

fn cov_covers(residual: &Cov, cov: &Cov) -> bool {
    // cov covers every bit of residual
    for k in 0..NB {
        if residual[k] & !cov[k] != 0 {
            return false;
        }
    }
    true
}

fn cov_hex(c: &Cov) -> String {
    let mut s = String::with_capacity(NB * 16);
    for k in (0..NB).rev() {
        s.push_str(&format!("{:016x}", c[k]));
    }
    let t = s.trim_start_matches('0');
    if t.is_empty() { "0".to_string() } else { t.to_string() }
}


// ---------------------------------------------------------------------------
// full enumeration L=5 / L=6 -> set of canonical partition keys
// ---------------------------------------------------------------------------

struct Enumerator<'a> {
    maps: &'a [[u8; 24]],
    keys: HashSet<u64>,
}

impl<'a> Enumerator<'a> {
    fn run(&mut self, state: &mut [u8; 12], code: &mut [u8; 12], depth: usize, l: usize) {
        if depth == l {
            self.keys.insert(canonical_key(code));
            return;
        }
        let shift = depth as u8;
        for a in 0..18 {
            let mp = &self.maps[a];
            let mut old_s = [0u8; 12];
            let mut old_c = [0u8; 12];
            old_s.copy_from_slice(state);
            old_c.copy_from_slice(code);
            for p in 0..12 {
                let s = mp[state[p] as usize];
                state[p] = s;
                code[p] = old_c[p] | ((s & 1) << shift);
            }
            self.run(state, code, depth + 1, l);
            state.copy_from_slice(&old_s);
            code.copy_from_slice(&old_c);
        }
    }
}

fn enumerate_all(maps: &[[u8; 24]], l: usize) -> HashSet<u64> {
    let mut state = [0u8; 12];
    for p in 0..12 {
        state[p] = (2 * p) as u8;
    }
    let mut code = [0u8; 12];
    let mut en = Enumerator { maps, keys: HashSet::new() };
    en.run(&mut state, &mut code, 0, l);
    en.keys
}

// ---------------------------------------------------------------------------
// L=5 census
// ---------------------------------------------------------------------------

fn mode_l5(maps: &[[u8; 24]], bases: &[u16], outdir: &str) {
    let qbasis = pair_masks_for_bases(bases);
    let keys = enumerate_all(maps, 5);
    // unique partitions -> rank, B, coverage
    let mut recs: Vec<(u8, u128, Cov)> = Vec::with_capacity(keys.len());
    for &k in &keys {
        let r = rank_of_key(k);
        let b = bmask_of_key(k);
        let cov = coverage_from_b(b, &qbasis);
        recs.push((r, b, cov));
    }
    recs.sort_unstable_by_key(|x| (x.0, x.1));

    let mut rank_hist: HashMap<u8, u64> = HashMap::new();
    let mut by_rank_cov: HashMap<u8, HashSet<Cov>> = HashMap::new();
    let mut all_cov: HashSet<Cov> = HashSet::new();
    for (r, _, c) in &recs {
        *rank_hist.entry(*r).or_insert(0) += 1;
        by_rank_cov.entry(*r).or_default().insert(*c);
        all_cov.insert(*c);
    }
    // inclusion-maximal coverage masks
    let mut covs: Vec<Cov> = all_cov.iter().cloned().collect();
    covs.sort_unstable_by_key(|c| std::cmp::Reverse(cov_popcount(c)));
    let mut maximal: Vec<Cov> = Vec::new();
    for c in &covs {
        let mut dominated = false;
        for m in &maximal {
            if cov_subset(c, m) {
                dominated = true;
                break;
            }
        }
        if !dominated {
            maximal.push(*c);
        }
    }
    // write tsv: rank \t B_hex \t cov_hex
    let f = fs::File::create(format!("{}/l5_census.tsv", outdir)).unwrap();
    let mut w = BufWriter::new(f);
    for (r, b, c) in &recs {
        writeln!(w, "{}\t{:x}\t{}", r, b, cov_hex(c)).unwrap();
    }
    w.flush().unwrap();

    let mut rh: Vec<(u8, u64)> = rank_hist.into_iter().collect();
    rh.sort();
    let mut br = Vec::new();
    for r in 1u8..=12 {
        if let Some(s) = by_rank_cov.get(&r) {
            br.push(format!("\"{}\":{}", r, s.len()));
        }
    }
    let rh_json: Vec<String> = rh.iter().map(|(r, n)| format!("\"{}\":{}", r, n)).collect();
    println!(
        "{{\"mode\":\"l5\",\"words\":{},\"distinct_partitions\":{},\"distinct_coverage_types\":{},\"maximal_coverage_types\":{},\"rank_hist\":{{{}}},\"distinct_cov_by_rank\":{{{}}}}}",
        1889568u64,
        recs.len(),
        all_cov.len(),
        maximal.len(),
        rh_json.join(","),
        br.join(",")
    );
}

// ---------------------------------------------------------------------------
// L=6 census + P7 gate chain
// ---------------------------------------------------------------------------

fn slot_coords() -> [[i32; 3]; 12] {
    [
        [1, 1, 0], [0, 1, 1], [-1, 1, 0], [0, 1, -1],
        [1, -1, 0], [0, -1, 1], [-1, -1, 0], [0, -1, -1],
        [1, 0, 1], [-1, 0, 1], [-1, 0, -1], [1, 0, -1],
    ]
}

fn symmetry_perms() -> Vec<[usize; 12]> {
    let coords = slot_coords();
    let mut perms = Vec::new();
    for swap in 0..2 {
        for &s1 in &[1i32, -1] {
            for &s2 in &[1i32, -1] {
                for &s3 in &[1i32, -1] {
                    let mut p = [0usize; 12];
                    for i in 0..12 {
                        let (x, y, z) = (coords[i][0], coords[i][1], coords[i][2]);
                        let q = if swap == 0 {
                            [s1 * x, s2 * y, s3 * z]
                        } else {
                            [s1 * y, s2 * x, s3 * z]
                        };
                        let j = coords.iter().position(|&c| c == q).expect("coord closure");
                        p[i] = j;
                    }
                    perms.push(p);
                }
            }
        }
    }
    perms
}

fn permute_bmask(b: u128, perm: &[usize; 12]) -> u128 {
    let mut out = 0u128;
    for i in 0..12 {
        for j in (i + 1)..12 {
            if b & pair_bit(i, j) != 0 {
                out |= pair_bit(perm[i], perm[j]);
            }
        }
    }
    out
}

fn permute_source_mask(m: u16, perm: &[usize; 12]) -> u16 {
    let mut out = 0u16;
    for i in 0..12 {
        if m & (1 << i) != 0 {
            out |= 1 << perm[i];
        }
    }
    out
}

fn mode_l6(maps: &[[u8; 24]], bases: &[u16], outdir: &str) {
    let qbasis = pair_masks_for_bases(bases);
    // R5 subset: basis indices with 5 slots
    let r5_idx: Vec<usize> = bases
        .iter()
        .enumerate()
        .filter(|(_, &m)| m.count_ones() == 5)
        .map(|(i, _)| i)
        .collect();
    assert_eq!(r5_idx.len(), 480);
    let keys = enumerate_all(maps, 6);
    let total_partitions = keys.len();

    // compute rank/B for all unique partitions; collect rank>=5 records
    struct Rec {
        rank: u8,
        b: u128,
        cov: Cov,
    }
    let mut recs: Vec<Rec> = Vec::new();
    let mut rank_hist: HashMap<u8, u64> = HashMap::new();
    for &k in &keys {
        let r = rank_of_key(k);
        *rank_hist.entry(r).or_insert(0) += 1;
        if r >= 5 {
            let b = bmask_of_key(k);
            let cov = coverage_from_b(b, &qbasis);
            recs.push(Rec { rank: r, b, cov });
        }
    }
    let n_rank5plus = recs.len();
    // sort deterministic by (rank, b)
    recs.sort_unstable_by_key(|x| (x.rank, x.b));

    // Gate 2: no two rank>=5 words cover all 480 five-sources.
    let mut r5cov: Vec<[u64; 8]> = Vec::with_capacity(n_rank5plus);
    for rec in &recs {
        let mut v2 = [0u64; 8];
        for (k, &i) in r5_idx.iter().enumerate() {
            if rec.cov[i >> 6] & (1u64 << (i & 63)) != 0 {
                v2[k >> 6] |= 1u64 << (k & 63);
            }
        }
        r5cov.push(v2);
    }
    let full_r5: [u64; 8] = [u64::MAX, u64::MAX, u64::MAX, u64::MAX, u64::MAX, u64::MAX, u64::MAX, (1u64 << (480 - 448)) - 1];
    // sanity: full_r5 has 480 bits: 7*64=448, remaining 32 bits
    let mut gate2_ok = true;
    'outer: for i in 0..n_rank5plus {
        // missing = full & !r5cov[i]
        let mut miss = [0u64; 8];
        for k in 0..8 {
            miss[k] = full_r5[k] & !r5cov[i][k];
        }
        if miss.iter().all(|&x| x == 0) {
            // a single rank>=5 word would cover all 480 five-sources (impossible)
            gate2_ok = false;
            break 'outer;
        }
        for j in (i + 1)..n_rank5plus {
            let mut cov = true;
            for k in 0..8 {
                if miss[k] & !r5cov[j][k] != 0 {
                    cov = false;
                    break;
                }
            }
            if cov {
                gate2_ok = false;
                break 'outer;
            }
        }
        // also j == i case: two copies of same word -> same coverage, cannot cover since miss!=0; skip
    }

    // Gate 3: collision-inclusion kernel: remove v if exists u != v with B(u) subset B(v)
    // Sort by popcount(B) ascending; keep minimal elements.
    let mut order: Vec<usize> = (0..n_rank5plus).collect();
    order.sort_unstable_by_key(|&i| (recs[i].b.count_ones(), recs[i].b));
    let mut kept_idx: Vec<usize> = Vec::new();
    let mut kept_b: Vec<u128> = Vec::new();
    let mut duplicates = 0u64;
    for &i in &order {
        let b = recs[i].b;
        let mut dominated = false;
        for &kb in &kept_b {
            if kb & !b == 0 {
                dominated = true;
                break;
            }
        }
        if dominated {
            if kept_b.iter().any(|&kb| kb == b) {
                duplicates += 1;
            }
            continue;
        }
        kept_idx.push(i);
        kept_b.push(b);
    }
    let n_kernel = kept_idx.len();

    // kernel stats by rank
    let mut k_rank_hist: HashMap<u8, u64> = HashMap::new();
    for &i in &kept_idx {
        *k_rank_hist.entry(recs[i].rank).or_insert(0) += 1;
    }
    let high_k: Vec<usize> = (0..n_kernel)
        .filter(|&k| recs[kept_idx[k]].rank >= 8)
        .collect();
    let low_k: Vec<usize> = (0..n_kernel)
        .filter(|&k| recs[kept_idx[k]].rank <= 7)
        .collect();

    // Gate 4: symmetry
    let perms = symmetry_perms();
    let src_set: HashSet<u16> = bases.iter().cloned().collect();
    let mut sym_src_closed = true;
    for p in &perms {
        for &m in bases {
            if !src_set.contains(&permute_source_mask(m, p)) {
                sym_src_closed = false;
            }
        }
    }
    let all_b_set: HashSet<u128> = recs.iter().map(|r| r.b).collect();
    let kernel_b_set: HashSet<u128> = kept_idx.iter().map(|&i| recs[i].b).collect();
    let mut sym_part_closed = true;
    let mut sym_kernel_closed = true;
    for p in &perms {
        for r in &recs {
            if !all_b_set.contains(&permute_bmask(r.b, p)) {
                sym_part_closed = false;
                break;
            }
        }
        for &i in &kept_idx {
            if !kernel_b_set.contains(&permute_bmask(recs[i].b, p)) {
                sym_kernel_closed = false;
                break;
            }
        }
    }
    // orbits of high kernel columns
    let high_b: Vec<u128> = high_k.iter().map(|&k| recs[kept_idx[k]].b).collect();
    let high_set: HashSet<u128> = high_b.iter().cloned().collect();
    let mut visited: HashSet<u128> = HashSet::new();
    let mut orbit_reps: Vec<usize> = Vec::new();
    let mut orbit_sizes: Vec<usize> = Vec::new();
    for (idx, &b) in high_b.iter().enumerate() {
        if visited.contains(&b) {
            continue;
        }
        let mut stack = vec![b];
        let mut size = 0usize;
        visited.insert(b);
        while let Some(cur) = stack.pop() {
            size += 1;
            for p in &perms {
                let nb = permute_bmask(cur, p);
                if high_set.contains(&nb) && visited.insert(nb) {
                    stack.push(nb);
                }
            }
        }
        orbit_reps.push(idx);
        orbit_sizes.push(size);
    }

    // Gate 6: no high pair (rank>=8) can be completed by any kernel column
    let mut gate6_ok = true;
    let mut gate6_pairs = 0u64;
    'g6: for a in 0..high_k.len() {
        let ca = &recs[kept_idx[high_k[a]]].cov;
        let ma = cov_missing(ca);
        for b in (a + 1)..high_k.len() {
            gate6_pairs += 1;
            let cb = &recs[kept_idx[high_k[b]]].cov;
            let mb = cov_missing(cb);
            let resid = cov_and(&ma, &mb);
            for &ki in &kept_idx {
                if cov_covers(&resid, &recs[ki].cov) {
                    gate6_ok = false;
                    break 'g6;
                }
            }
        }
    }

    // Gate 7: exactly one high word (16 orbit representatives) and two low kernel words.
    // For rep h, let Mh = missed(h); need low s,t with (missed(s)&Mh) & (missed(t)&Mh) == 0.
    let mut gate7_ok = true;
    let mut gate7_cases = 0u64;
    'g7: for &rep in &orbit_reps {
        let hcov = &recs[kept_idx[high_k[rep]]].cov;
        let mh = cov_missing(hcov);
        let mut rs: Vec<Cov> = Vec::with_capacity(low_k.len());
        for &ki in &low_k {
            let mc = cov_missing(&recs[ki].cov);
            let r = cov_and(&mc, &mh);
            rs.push(r);
        }
        gate7_cases += rs.len() as u64;
        // dedupe restricted missing sets
        let uniq: HashSet<Cov> = rs.iter().cloned().collect();
        let list: Vec<Cov> = uniq.into_iter().collect();
        // any two disjoint (including same) -> fail
        // self check: zero vector means 2-word cover
        for r in &list {
            if cov_is_zero(r) {
                gate7_ok = false;
                break 'g7;
            }
        }
        for i in 0..list.len() {
            for j in (i + 1)..list.len() {
                let mut disjoint = true;
                for k in 0..NB {
                    if list[i][k] & list[j][k] != 0 {
                        disjoint = false;
                        break;
                    }
                }
                if disjoint {
                    gate7_ok = false;
                    break 'g7;
                }
            }
        }
    }

    // write rank>=5 and kernel tsv
    let f = fs::File::create(format!("{}/l6_rank5plus.tsv", outdir)).unwrap();
    let mut w = BufWriter::new(f);
    for r in &recs {
        writeln!(w, "{}\t{:x}\t{}", r.rank, r.b, cov_hex(&r.cov)).unwrap();
    }
    w.flush().unwrap();
    let f = fs::File::create(format!("{}/l6_kernel.tsv", outdir)).unwrap();
    let mut w = BufWriter::new(f);
    for &ki in &kept_idx {
        let r = &recs[ki];
        writeln!(w, "{}\t{:x}\t{}", r.rank, r.b, cov_hex(&r.cov)).unwrap();
    }
    w.flush().unwrap();

    let rh_json: Vec<String> = {
        let mut v: Vec<(u8, u64)> = rank_hist.into_iter().collect();
        v.sort();
        v.iter().map(|(r, n)| format!("\"{}\":{}", r, n)).collect()
    };
    let krh_json: Vec<String> = {
        let mut v: Vec<(u8, u64)> = k_rank_hist.into_iter().collect();
        v.sort();
        v.iter().map(|(r, n)| format!("\"{}\":{}", r, n)).collect()
    };
    let reps_json: Vec<String> = orbit_reps
        .iter()
        .map(|&idx| format!("{{\"kernel_index\":{},\"b\":\"{:x}\",\"rank\":{}}}", high_k[idx], high_b[idx], recs[kept_idx[high_k[idx]]].rank))
        .collect();

    println!(
        "{{\"mode\":\"l6\",\"words\":34012224,\"distinct_partitions\":{},\"rank_hist\":{{{}}},\"rank5plus_partitions\":{},\"kernel_columns\":{},\"kernel_rank_hist\":{{{}}},\"duplicates_in_kernel_step\":{},\"symmetry_group_order\":{},\"symmetry_source_closed\":{},\"symmetry_partition_closed\":{},\"symmetry_kernel_closed\":{},\"high_rank8plus_kernel\":{},\"high_orbits\":{},\"orbit_sizes\":{:?},\"gate2_no_two_rank5_words_cover_R5\":{},\"gate6_pairs_checked\":{},\"gate6_no_high_pair_completable\":{},\"gate7_cases_checked\":{},\"gate7_no_one_high_completable\":{},\"gate7_orbit_reps\":[{}]}}",
        total_partitions,
        rh_json.join(","),
        n_rank5plus,
        n_kernel,
        krh_json.join(","),
        duplicates,
        perms.len(),
        sym_src_closed,
        sym_part_closed,
        sym_kernel_closed,
        high_k.len(),
        orbit_reps.len(),
        orbit_sizes,
        gate2_ok,
        gate6_pairs,
        gate6_ok,
        gate7_cases,
        gate7_ok,
        reps_json.join(",")
    );
}

// ---------------------------------------------------------------------------
// L=7 / L=8 constrained enumeration
// ---------------------------------------------------------------------------

#[inline]
fn flip_token(a: usize) -> bool {
    matches!(a, 6 | 7 | 15 | 16) // F, F', B, B'
}

#[derive(Clone)]
struct RankStats {
    hist: HashMap<u8, u64>,
    max_rank: u8,
}

fn merge_hist(dst: &mut HashMap<u8, u64>, src: &HashMap<u8, u64>) {
    for (k, v) in src {
        *dst.entry(*k).or_insert(0) += *v;
    }
}

fn enum_q_range(
    maps: &[[u8; 24]],
    l: usize,
    qmin: usize,
    qmax: usize,
    first_slice: Option<(usize, usize)>,
) -> RankStats {
    // recursion over positions with q counting; optional top-level split (a_start..a_end)
    fn rec(
        maps: &[[u8; 24]],
        l: usize,
        depth: usize,
        q: usize,
        qmin: usize,
        qmax: usize,
        state: &mut [u8; 12],
        code: &mut [u8; 12],
        hist: &mut HashMap<u8, u64>,
        maxr: &mut u8,
    ) {
        let rem = l - depth;
        if q > qmax || q + rem < qmin {
            return;
        }
        if depth == l {
            // codes can use up to 8 bits at L=8: use a 256-bit seen set.
            let mut seen = [0u64; 4];
            for p in 0..12 {
                let c = code[p] as usize;
                seen[c >> 6] |= 1u64 << (c & 63);
            }
            let rank = seen.iter().map(|w| w.count_ones()).sum::<u32>() as u8;
            *hist.entry(rank).or_insert(0) += 1;
            if rank > *maxr {
                *maxr = rank;
            }
            return;
        }
        // iterate moves; optional pruning by required q range
        for a in 0..18 {
            let isf = flip_token(a);
            let nq = q + if isf { 1 } else { 0 };
            // remaining after this move = l - depth - 1
            let rem2 = l - depth - 1;
            if nq > qmax || nq + rem2 < qmin {
                continue;
            }
            let mp = &maps[a];
            let mut old_s = [0u8; 12];
            let mut old_c = [0u8; 12];
            old_s.copy_from_slice(state);
            old_c.copy_from_slice(code);
            for p in 0..12 {
                let s = mp[state[p] as usize];
                state[p] = s;
                code[p] = old_c[p] | ((s & 1) << depth);
            }
            rec(maps, l, depth + 1, nq, qmin, qmax, state, code, hist, maxr);
            state.copy_from_slice(&old_s);
            code.copy_from_slice(&old_c);
        }
    }

    let mut hist: HashMap<u8, u64> = HashMap::new();
    let mut maxr = 0u8;
    match first_slice {
        None => {
            let mut state = [0u8; 12];
            for p in 0..12 {
                state[p] = (2 * p) as u8;
            }
            let mut code = [0u8; 12];
            rec(maps, l, 0, 0, qmin, qmax, &mut state, &mut code, &mut hist, &mut maxr);
        }
        Some((a_start, a_end)) => {
            for a in a_start..a_end {
                let isf = flip_token(a);
                let nq = if isf { 1 } else { 0 };
                if nq > qmax || nq + (l - 1) < qmin {
                    continue;
                }
                let mut state = [0u8; 12];
                for p in 0..12 {
                    state[p] = (2 * p) as u8;
                }
                let mut code = [0u8; 12];
                let mp = &maps[a];
                for p in 0..12 {
                    let s = mp[state[p] as usize];
                    state[p] = s;
                    code[p] = (s & 1) as u8;
                }
                rec(maps, l, 1, nq, qmin, qmax, &mut state, &mut code, &mut hist, &mut maxr);
            }
        }
    }
    RankStats { hist, max_rank: maxr }
}

fn parallel_q_range(maps: &[[u8; 24]], l: usize, qmin: usize, qmax: usize) -> RankStats {
    let nthreads = 4usize;
    let mut results: Vec<RankStats> = Vec::new();
    let mut handles = Vec::new();
    for t in 0..nthreads {
        let a0 = t * 18 / nthreads;
        let a1 = (t + 1) * 18 / nthreads;
        let maps2 = maps.to_vec();
        let h = thread::spawn(move || enum_q_range(&maps2, l, qmin, qmax, Some((a0, a1))));
        handles.push(h);
    }
    for h in handles {
        results.push(h.join().unwrap());
    }
    let mut hist: HashMap<u8, u64> = HashMap::new();
    let mut maxr = 0u8;
    for r in results {
        merge_hist(&mut hist, &r.hist);
        maxr = maxr.max(r.max_rank);
    }
    RankStats { hist, max_rank: maxr }
}

fn hist_json(h: &HashMap<u8, u64>) -> String {
    let mut v: Vec<(u8, u64)> = h.iter().map(|(&k, &n)| (k, n)).collect();
    v.sort();
    v.iter().map(|(k, n)| format!("\"{}\":{}", k, n)).collect::<Vec<_>>().join(",")
}

fn mode_l7(maps: &[[u8; 24]]) {
    let s345 = parallel_q_range(maps, 7, 3, 5);
    let s_ge6 = parallel_q_range(maps, 7, 6, 7);
    let total345: u64 = s345.hist.values().sum();
    let total_ge6: u64 = s_ge6.hist.values().sum();
    let ge11: u64 = s345.hist.iter().filter(|(&k, _)| k >= 11).map(|(_, &n)| n).sum::<u64>()
        + s_ge6.hist.iter().filter(|(&k, _)| k >= 11).map(|(_, &n)| n).sum::<u64>();
    println!(
        "{{\"mode\":\"l7\",\"words_q3_5\":{},\"rank_hist_q3_5\":{{{}}},\"max_rank_q3_5\":{},\"words_q6_7\":{},\"rank_hist_q6_7\":{{{}}},\"max_rank_q6_7\":{},\"words_rank_ge_11\":{}}}",
        total345,
        hist_json(&s345.hist),
        s345.max_rank,
        total_ge6,
        hist_json(&s_ge6.hist),
        s_ge6.max_rank,
        ge11
    );
}

fn mode_l8(maps: &[[u8; 24]]) {
    let s56 = parallel_q_range(maps, 8, 5, 6);
    let s_ge7 = parallel_q_range(maps, 8, 7, 8);
    let total56: u64 = s56.hist.values().sum();
    let total_ge7: u64 = s_ge7.hist.values().sum();
    let ge12: u64 = s56.hist.iter().filter(|(&k, _)| k >= 12).map(|(_, &n)| n).sum::<u64>()
        + s_ge7.hist.iter().filter(|(&k, _)| k >= 12).map(|(_, &n)| n).sum::<u64>();
    println!(
        "{{\"mode\":\"l8\",\"words_q5_6\":{},\"rank_hist_q5_6\":{{{}}},\"max_rank_q5_6\":{},\"words_q7_8\":{},\"rank_hist_q7_8\":{{{}}},\"max_rank_q7_8\":{},\"words_rank_ge_12\":{}}}",
        total56,
        hist_json(&s56.hist),
        s56.max_rank,
        total_ge7,
        hist_json(&s_ge7.hist),
        s_ge7.max_rank,
        ge12
    );
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 5 {
        eprintln!("usage: mstar_core <maps> <bases> <outdir> <l5|l6|l7|l8>");
        std::process::exit(2);
    }
    let maps = load_maps(&args[1]);
    let bases = load_bases(&args[2]);
    let outdir = &args[3];
    match args[4].as_str() {
        "l5" => mode_l5(&maps, &bases, outdir),
        "l6" => mode_l6(&maps, &bases, outdir),
        "l7" => mode_l7(&maps),
        "l8" => mode_l8(&maps),
        other => {
            eprintln!("unknown mode {}", other);
            std::process::exit(2);
        }
    }
}
