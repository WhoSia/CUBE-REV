//! Three-sticker pattern distance tables used by the 0.30 neighborhood audit.

use super::cube48::{Cube48, State};

pub struct Pattern {
    pub ids: [usize; 3],
    pub dist: Vec<u8>,
}

fn key(a: usize, b: usize, c: usize) -> usize {
    (a * 48 + b) * 48 + c
}

impl Pattern {
    pub fn new(c: &Cube48, ids: [usize; 3]) -> Self {
        let mut dist = vec![255u8; 48 * 48 * 48];
        let k0 = key(ids[0], ids[1], ids[2]);
        dist[k0] = 0;
        let mut q = vec![k0 as u32];
        let mut j = 0usize;
        while j < q.len() {
            let x = q[j] as usize;
            let a = x / (48 * 48);
            let b = x / 48 % 48;
            let cc = x % 48;
            let dx = dist[x];
            for m in &c.moves {
                let y = key(m[a] as usize, m[b] as usize, m[cc] as usize);
                if dist[y] == 255 {
                    dist[y] = dx + 1;
                    q.push(y as u32);
                }
            }
            j += 1;
        }
        Pattern { ids, dist }
    }

    pub fn get(&self, s: &State) -> u8 {
        self.dist[key(s[self.ids[0]] as usize, s[self.ids[1]] as usize, s[self.ids[2]] as usize)]
    }
}

pub fn hamming(a: &State, b: &State) -> usize {
    a.iter().zip(b.iter()).filter(|(x, y)| x != y).count()
}
