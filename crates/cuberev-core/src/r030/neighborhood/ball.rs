//! Exact 48-sticker move ball and its hash index.

use super::cube48::{compose, Cube48, State};
use std::collections::HashMap;

pub struct Node {
    pub s: State,
    pub colors: State,
    pub d: u8,
    pub parent: i32,
    pub mv: i32,
}

pub struct Ball {
    pub nodes: Vec<Node>,
    pub idx: HashMap<State, usize>,
}

pub fn ball(c: &Cube48, radius: u8, start: &State) -> Ball {
    let mut nodes = Vec::new();
    let mut idx = HashMap::new();
    nodes.push(Node {
        s: *start,
        colors: c.colors_of(start),
        d: 0,
        parent: -1,
        mv: -1,
    });
    idx.insert(*start, 0);
    let mut i = 0usize;
    while i < nodes.len() {
        let d = nodes[i].d;
        if d < radius {
            let base = nodes[i].s;
            for q in 0..18usize {
                let s = compose(&c.moves[q], &base);
                if !idx.contains_key(&s) {
                    let j = nodes.len();
                    idx.insert(s, j);
                    nodes.push(Node {
                        s,
                        colors: c.colors_of(&s),
                        d: d + 1,
                        parent: i as i32,
                        mv: q as i32,
                    });
                }
            }
        }
        i += 1;
    }
    Ball { nodes, idx }
}
