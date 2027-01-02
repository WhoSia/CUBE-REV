//! Exact audit and CLI loop of the 0.30 online greedy planner.

use super::planner::{choose, enumerate, order, State, COLORS, FIRST_MASK};

pub fn factorial(n: u64) -> u64 {
    (2..=n).product::<u64>().max(1)
}
use std::fmt::Write as FmtWrite;
use std::io::{BufRead, Write};

pub struct Audit {
    pub hist: [u64; 25],
    pub candidates: u64,
    pub prefixes: u64,
    pub max_candidates: u64,
    pub nodes: u64,
}

fn walk(
    states: &[State],
    ids: &[usize],
    used: u32,
    t: usize,
    known: bool,
    ord: &[usize; 24],
    weight: u64,
    a: &mut Audit,
) {
    if ids.is_empty() {
        return;
    }
    if t >= 14 && !known {
        let mut parts: [Vec<usize>; 2] = Default::default();
        for &i in ids {
            parts[states[i].sign as usize].push(i);
        }
        for x in parts {
            walk(states, &x, used, t, true, ord, weight, a);
        }
        return;
    }
    if ids.len() == 1 {
        a.hist[t] += weight;
        return;
    }
    assert!(t < 24);
    a.nodes += 1;
    let q = choose(states, ids, used, t, ord);
    assert!(q >= 0);
    let mut parts: [Vec<usize>; 6] = Default::default();
    for &i in ids {
        parts[states[i].c[q as usize] as usize].push(i);
    }
    for x in parts {
        walk(states, &x, used | (1u32 << q), t + 1, known, ord, weight, a);
    }
}

fn gen(color: usize, left: u64, h: &mut [u64; 6], p: &mut [u8; 11], a: &mut Audit) {
    if color == 6 {
        if left != 0 {
            return;
        }
        let mut i = 0usize;
        let mut w = factorial(11);
        for c in 0..6 {
            w /= factorial(h[c]);
            for _ in 0..h[c] {
                p[i] = c as u8;
                i += 1;
            }
        }
        let st = enumerate(p);
        if st.is_empty() {
            return;
        }
        a.prefixes += 1;
        a.candidates += st.len() as u64;
        a.max_candidates = a.max_candidates.max(st.len() as u64);
        let ids: Vec<usize> = (0..st.len()).collect();
        walk(&st, &ids, FIRST_MASK, 11, false, &order(p), w, a);
        return;
    }
    for k in 0..=left.min(4) {
        h[color] = k;
        gen(color + 1, left - k, h, p, a);
    }
}

pub fn audit() -> String {
    let mut a = Audit {
        hist: [0; 25],
        candidates: 0,
        prefixes: 0,
        max_candidates: 0,
        nodes: 0,
    };
    let mut p = [0u8; 11];
    let mut h = [0u64; 6];
    gen(0, 11, &mut h, &mut p, &mut a);
    let mut total = 0u64;
    let mut cost = 0u64;
    let mut out = String::new();
    for t in 0..=24usize {
        total += a.hist[t];
        cost += t as u64 * a.hist[t];
        if a.hist[t] != 0 {
            writeln!(out, "depth={} mass={}", t, a.hist[t]).unwrap();
        }
    }
    assert_eq!(total, 980_995_276_800);
    assert_eq!(a.prefixes, 1362);
    writeln!(
        out,
        "total={} cost={} prefixes={} raw_candidates={} max_prefix_candidates={} policy_nodes={}",
        total, cost, a.prefixes, a.candidates, a.max_candidates, a.nodes
    )
    .unwrap();
    out
}

fn skip_ws<R: BufRead>(scan: &mut Scanner<R>) -> Option<u8> {
    loop {
        let c = scan.next_byte()?;
        if !c.is_ascii_whitespace() {
            return Some(c);
        }
    }
}

fn next_int<R: BufRead>(scan: &mut Scanner<R>) -> Option<i32> {
    let mut c = skip_ws(scan)?;
    let mut sign = 1i64;
    if c == b'-' || c == b'+' {
        if c == b'-' {
            sign = -1;
        }
        c = scan.next_byte()?;
    }
    if !c.is_ascii_digit() {
        scan.peeked = Some(c);
        return None;
    }
    let mut v: i64 = 0;
    loop {
        v = v * 10 + (c - b'0') as i64;
        match scan.next_byte() {
            Some(d) if d.is_ascii_digit() => c = d,
            other => {
                scan.peeked = other;
                break;
            }
        }
    }
    Some((sign * v) as i32)
}

fn next_char<R: BufRead>(scan: &mut Scanner<R>) -> Option<u8> {
    skip_ws(scan)
}

struct Scanner<R: BufRead> {
    reader: R,
    peeked: Option<u8>,
}

impl<R: BufRead> Scanner<R> {
    fn next_byte(&mut self) -> Option<u8> {
        if let Some(c) = self.peeked.take() {
            return Some(c);
        }
        let buf = match self.reader.fill_buf() {
            Ok(b) => b,
            Err(_) => return None,
        };
        if buf.is_empty() {
            return None;
        }
        let c = buf[0];
        self.reader.consume(1);
        Some(c)
    }
}

pub fn run_cli<R: BufRead>(
    args: &[String],
    input: &mut R,
    out: &mut dyn Write,
    err: &mut dyn Write,
) -> i32 {
    let mut scan = Scanner { reader: input, peeked: None };
    if args.len() == 1 && args[0] == "--audit" {
        let _ = out.write_all(audit().as_bytes());
        return 0;
    }
    if args.len() != 1 {
        let _ = err.write_all(
            b"Usage: planner --audit OR planner PREFIX (11 colors in URFDLB).\nThen enter a reply color per recommended address, and 0/1 sign after read 14. Addresses are 0..23 in initial coordinates.\n",
        );
        return 2;
    }
    let s = args[0].as_bytes();
    if s.len() != 11 {
        let _ = err.write_all(b"invalid prefix\n");
        return 2;
    }
    let mut p = [0u8; 11];
    for i in 0..11 {
        match COLORS.iter().position(|&c| c == s[i]) {
            Some(k) => p[i] = k as u8,
            None => {
                let _ = err.write_all(b"invalid color\n");
                return 2;
            }
        }
    }
    let states = enumerate(&p);
    let mut ids: Vec<usize> = (0..states.len()).collect();
    let ord = order(&p);
    let mut used = FIRST_MASK;
    let mut t = 11usize;
    let mut known = false;
    loop {
        if ids.is_empty() {
            let _ = err.write_all(b"INCONSISTENT observations\n");
            return 1;
        }
        if t >= 14 && !known {
            let _ = write!(out, "PERMUTATION_SIGN (0 even, 1 odd): ");
            let _ = out.flush();
            let a = match next_int(&mut scan) {
                Some(a) if (0..=1).contains(&a) => a,
                _ => return 2,
            };
            ids.retain(|&i| states[i].sign as i32 == a);
            known = true;
            continue;
        }
        if ids.len() == 1 {
            let _ = write!(out, "IDENTIFIED after {} edge reads: ", t);
            let bytes: Vec<u8> = states[ids[0]].c.iter().map(|&c| COLORS[c as usize]).collect();
            let _ = out.write_all(&bytes);
            let _ = out.write_all(b"\n");
            let _ = out.flush();
            return 0;
        }
        let q = choose(&states, &ids, used, t, &ord);
        if q < 0 {
            let _ = err.write_all(b"no separating address\n");
            return 1;
        }
        let _ = write!(
            out,
            "candidates={} READ address {} (row {}, side {}): ",
            ids.len(), q, q / 2, q % 2
        );
        let _ = out.flush();
        let ch = match next_char(&mut scan) {
            Some(c) => c,
            None => return 2,
        };
        let col = match COLORS.iter().position(|&c| c == ch) {
            Some(k) => k as u8,
            None => return 2,
        };
        ids.retain(|&i| states[i].c[q as usize] == col);
        used |= 1u32 << q;
        t += 1;
    }
}
