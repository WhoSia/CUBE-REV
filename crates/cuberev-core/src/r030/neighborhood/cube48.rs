//! 48-moving-sticker cube geometry for the 0.30 neighborhood audit.

pub type State = [u8; 48];

pub struct Cube48 {
    pub colors: [u8; 48],
    pub rows: Vec<Vec<usize>>,
    pub moves: Vec<State>,
    pub id: State,
}

pub fn compose(m: &State, s: &State) -> State {
    std::array::from_fn(|i| m[s[i] as usize])
}

impl Cube48 {
    pub fn new() -> Self {
        let mut colors: Vec<u8> = Vec::with_capacity(48);
        let mut pos: Vec<[i32; 3]> = Vec::with_capacity(48);
        let mut norm: Vec<[i32; 3]> = Vec::with_capacity(48);
        let mut rows: Vec<Vec<usize>> = Vec::new();
        for typ in [2i32, 3i32] {
            for x in -1i32..=1 {
                for y in -1i32..=1 {
                    for z in -1i32..=1 {
                        let p = [x, y, z];
                        let nz = (x != 0) as i32 + (y != 0) as i32 + (z != 0) as i32;
                        if nz != typ {
                            continue;
                        }
                        let mut row = Vec::new();
                        for k in 0..3 {
                            if p[k] != 0 {
                                let idx = colors.len();
                                row.push(idx);
                                let mut n = [0i32; 3];
                                n[k] = p[k];
                                colors.push((2 * k as u8) + (p[k] > 0) as u8);
                                pos.push(p);
                                norm.push(n);
                            }
                        }
                        rows.push(row);
                    }
                }
            }
        }
        assert_eq!(colors.len(), 48);
        assert_eq!(rows.len(), 20);
        let id: State = std::array::from_fn(|i| i as u8);
        let mut moves: Vec<State> = Vec::with_capacity(18);
        let rot = |v: [i32; 3], axis: usize| -> [i32; 3] {
            let j = (axis + 1) % 3;
            let k = (axis + 2) % 3;
            let mut w = v;
            let t = w[j];
            w[j] = -w[k];
            w[k] = t;
            w
        };
        for axis in 0..3usize {
            for face in [-1i32, 1] {
                let mut m = id;
                for i in 0..48 {
                    if pos[i][axis] == face {
                        let np = rot(pos[i], axis);
                        let nn = rot(norm[i], axis);
                        let j = (0..48)
                            .find(|&j| pos[j] == np && norm[j] == nn)
                            .expect("rotated sticker");
                        m[i] = j as u8;
                    }
                }
                let m2 = compose(&m, &m);
                let m3 = compose(&m, &m2);
                assert_eq!(compose(&m, &m3), id);
                moves.push(m);
                moves.push(m2);
                moves.push(m3);
            }
        }
        assert_eq!(moves.len(), 18);
        Cube48 { colors: colors.try_into().unwrap(), rows, moves, id }
    }

    pub fn colors_of(&self, s: &State) -> State {
        let mut z = [0u8; 48];
        for i in 0..48 {
            z[s[i] as usize] = self.colors[i];
        }
        z
    }
}
