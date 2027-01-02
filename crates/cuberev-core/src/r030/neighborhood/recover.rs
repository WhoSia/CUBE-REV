//! Online recovery control and the `--neighbors` CLI of the 0.30 audit.

use super::ball::{ball, Ball};
use super::cube48::{compose, Cube48, State};
use super::policy::{choose, Outcome};
use super::targets::{corner_target, edge_target};
use std::fmt::Write as _;

pub struct Recovery {
    pub frames: i32,
    pub reason: i32,
}

struct Reads {
    em: u32,
    cm: u32,
    t: i32,
}

impl Reads {
    fn read(&mut self, e: usize, c: usize) {
        assert_eq!((self.em >> e) & 1, 0);
        assert_eq!((self.cm >> c) & 1, 0);
        self.em |= 1u32 << e;
        self.cm |= 1u32 << c;
        self.t += 1;
    }
}

pub fn recover(cube: &Cube48, b: &Ball, target: &State, cert: &[u32]) -> Recovery {
    let actual = cube.colors_of(target);
    let mut r = Reads { em: 0, cm: 0, t: 0 };
    let mut g: Vec<usize> = (0..b.nodes.len()).collect();
    let mut dummy = Outcome::default();
    let full = (1u32 << 24) - 1;
    while g.len() > 1 {
        let gs = vec![g.clone()];
        let (e, c) = choose(b, &gs, r.em, r.cm, &mut dummy);
        r.read(e, c);
        g.retain(|&i| {
            let n = &b.nodes[i];
            n.colors[e] == actual[e] && n.colors[24 + c] == actual[24 + c]
        });
    }
    let mut reason = 1;
    if g.len() == 1 {
        let x = &b.nodes[g[0]];
        let et = edge_target(cert, &x.s, r.em);
        let ct = corner_target(r.cm);
        while (et & !r.em) != 0 || (ct & !r.cm) != 0 {
            let e = (if (et & !r.em) != 0 { et & !r.em } else { full & !r.em }).trailing_zeros()
                as usize;
            let c = (if (ct & !r.cm) != 0 { ct & !r.cm } else { full & !r.cm }).trailing_zeros()
                as usize;
            r.read(e, c);
            if x.colors[e] != actual[e] || x.colors[24 + c] != actual[24 + c] {
                reason = 2;
                break;
            }
        }
        if reason != 2 {
            assert_eq!(x.s, *target);
            return Recovery { frames: r.t, reason: 0 };
        }
    }
    while r.t < 24 {
        let e = (full & !r.em).trailing_zeros() as usize;
        let c = (full & !r.cm).trailing_zeros() as usize;
        r.read(e, c);
    }
    assert_eq!(r.em, full);
    assert_eq!(r.cm, full);
    Recovery { frames: r.t, reason }
}

pub fn parse(s: &str) -> i32 {
    let b = s.as_bytes();
    if b.is_empty() || b.len() > 2 {
        return -1;
    }
    let faces = b"LRDUBF";
    let f = match faces.iter().position(|&c| c == b[0]) {
        Some(f) => f,
        None => return -1,
    };
    let mut k = if f % 2 == 1 { 2 } else { 0 };
    if b.len() == 2 {
        if b[1] == b'2' {
            k = 1;
        } else if b[1] == b'\'' {
            k = 2 - k;
        } else {
            return -1;
        }
    }
    (3 * f + k) as i32
}

pub fn name(q: usize) -> String {
    let mut x = String::new();
    x.push("LRDUBF".as_bytes()[q / 3] as char);
    let k = q % 3;
    if k == 1 {
        x.push('2');
    } else if k != if q / 3 % 2 == 1 { 2 } else { 0 } {
        x.push('\'');
    }
    x
}

pub fn neighbors(c: &Cube48, args: &[String]) -> (String, i32) {
    if args.len() < 3 {
        return (String::new(), 2);
    }
    let radius: i32 = match args[1].parse() {
        Ok(v) => v,
        Err(_) => return (String::new(), 2),
    };
    let limit: i32 = match args[2].parse() {
        Ok(v) => v,
        Err(_) => return (String::new(), 2),
    };
    if radius < 0 || radius > 4 || limit < 0 {
        return (String::new(), 2);
    }
    let mut start = c.id;
    for a in &args[3..] {
        let q = parse(a);
        if q < 0 {
            return (String::new(), 2);
        }
        start = compose(&c.moves[q as usize], &start);
    }
    let b = ball(c, radius as u8, &start);
    let mut out = String::new();
    writeln!(out, "total={} (includes anchor)", b.nodes.len()).unwrap();
    let mut i = 1usize;
    while i < b.nodes.len() && i <= limit as usize {
        let x = &b.nodes[i];
        let mut path = Vec::new();
        let mut j = i;
        while b.nodes[j].parent >= 0 {
            path.push(b.nodes[j].mv as usize);
            j = b.nodes[j].parent as usize;
        }
        path.reverse();
        write!(out, "distance={} moves=", x.d).unwrap();
        for q in path {
            write!(out, "{} ", name(q)).unwrap();
        }
        write!(out, " colors=").unwrap();
        for v in x.colors {
            out.push("LRDUBF".as_bytes()[v as usize] as char);
        }
        out.push('\n');
        i += 1;
    }
    (out, 0)
}
