//! Deterministic MT19937 and bounded draws for the 0.30 frame-budget seed trials.

pub struct Mt19937 {
    state: [u32; 624],
    index: usize,
}

impl Mt19937 {
    pub fn new(seed: u32) -> Self {
        let mut state = [0u32; 624];
        state[0] = seed;
        for i in 1..624 {
            state[i] = 1_812_433_253u32
                .wrapping_mul(state[i - 1] ^ (state[i - 1] >> 30))
                .wrapping_add(i as u32);
        }
        Self { state, index: 624 }
    }

    fn twist(&mut self) {
        for i in 0..624 {
            let y = (self.state[i] & 0x8000_0000) | (self.state[(i + 1) % 624] & 0x7fff_ffff);
            let mut v = self.state[(i + 397) % 624] ^ (y >> 1);
            if y & 1 != 0 {
                v ^= 0x9908_b0df;
            }
            self.state[i] = v;
        }
        self.index = 0;
    }

    pub fn next_u32(&mut self) -> u32 {
        if self.index >= 624 {
            self.twist();
        }
        let mut y = self.state[self.index];
        self.index += 1;
        y ^= y >> 11;
        y ^= (y << 7) & 0x9d2c_5680;
        y ^= (y << 15) & 0xefc6_0000;
        y ^ (y >> 18)
    }

    pub fn below(&mut self, bound: u32) -> u32 {
        let zone = (u32::MAX / bound) * bound;
        loop {
            let v = self.next_u32();
            if v < zone {
                return v % bound;
            }
        }
    }

    pub fn shuffle<T>(&mut self, a: &mut [T]) {
        for i in 1..a.len() {
            let j = self.below(i as u32 + 1) as usize;
            a.swap(i, j);
        }
    }

    /// libstdc++ `std::shuffle` with a 32-bit `std::mt19937`: paired
    /// Fisher-Yates draws downscaled by Lemire's nearly divisionless method
    /// (`uniform_int_distribution<unsigned long>` -> `_S_nd<uint64_t>`).
    pub fn shuffle_libstdcxx<T>(&mut self, a: &mut [T]) {
        let len = a.len();
        if len == 0 {
            return;
        }
        let urange = len as u64;
        if 0xffff_ffffu64 / urange >= urange {
            let mut i = 1;
            if len % 2 == 0 {
                let d = self.lemire(2) as usize;
                a.swap(i, d);
                i += 1;
            }
            while i != len {
                let b0 = i as u64 + 1;
                let b1 = b0 + 1;
                let x = self.lemire((b0 * b1) as u32) as u64;
                let (p0, p1) = ((x / b1) as usize, (x % b1) as usize);
                a.swap(i, p0);
                i += 1;
                a.swap(i, p1);
                i += 1;
            }
            return;
        }
        for i in 1..len {
            let j = self.lemire(i as u32 + 1) as usize;
            a.swap(i, j);
        }
    }

    /// `_S_nd<uint64_t>`: unbiased value in `[0, range)` from 32-bit draws.
    fn lemire(&mut self, range: u32) -> u32 {
        let mut product = (self.next_u32() as u64) * (range as u64);
        let mut low = product as u32;
        if low < range {
            let threshold = (0u32.wrapping_sub(range)) % range;
            while low < threshold {
                product = (self.next_u32() as u64) * (range as u64);
                low = product as u32;
            }
        }
        (product >> 32) as u32
    }
}
