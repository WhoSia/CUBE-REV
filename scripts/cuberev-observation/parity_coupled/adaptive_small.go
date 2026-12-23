package main

import (
	"encoding/binary"
	"fmt"
	"sort"
)

type state []int
type candidate struct {
	id   int
	used bool
}
type engine struct {
	n     int
	s     []state
	memo  map[string]bool
	calls int64
}

func states(n, a int) []state {
	var all []state
	p := make(state, n)
	used := make([]bool, n)
	var visit func(int)
	visit = func(i int) {
		if i == n {
			par, z := 0, 0
			for j := 0; j < n; j++ {
				if p[j] == 0 {
					z = j
				}
				for k := j + 1; k < n; k++ {
					if p[j] > p[k] {
						par ^= 1
					}
				}
			}
			want := 0
			if z >= a {
				want = 1
			}
			if par == want {
				all = append(all, append(state(nil), p...))
			}
			return
		}
		for x := 0; x < n; x++ {
			if !used[x] {
				p[i] = x
				used[x] = true
				visit(i + 1)
				used[x] = false
			}
		}
	}
	visit(0)
	return all
}
func (e *engine) win(b []candidate, rem int) bool {
	e.calls++
	if len(b) <= 1 {
		return true
	}
	if rem == 0 {
		return false
	}
	if rem == 1 {
		for _, c := range b {
			if !c.used {
				return false
			}
		}
		for q := 0; q < e.n; q++ {
			mask := 0
			ok := true
			for _, c := range b {
				bit := 1 << e.s[c.id][q]
				if mask&bit != 0 {
					ok = false
					break
				}
				mask |= bit
			}
			if ok {
				return true
			}
		}
		return false
	}
	vol := 0
	capacity := 1
	for i := 0; i < rem; i++ {
		capacity *= e.n
	}
	for _, c := range b {
		vol++
		if !c.used {
			vol += rem * (e.n - 1)
		}
	}
	if vol > capacity {
		return false
	}
	keyb := make([]byte, 1+4*len(b))
	keyb[0] = byte(rem)
	for i, c := range b {
		x := uint32(c.id) * 2
		if c.used {
			x++
		}
		binary.LittleEndian.PutUint32(keyb[1+4*i:], x)
	}
	key := string(keyb)
	if v, ok := e.memo[key]; ok {
		return v
	}
	for q := 0; q < e.n; q++ {
		cnt := make([]int, e.n)
		for _, c := range b {
			if c.used {
				cnt[e.s[c.id][q]]++
			} else {
				cnt[e.s[c.id][q]] += 10
			}
		}
		ys := make([]int, e.n)
		for i := range ys {
			ys[i] = i
		}
		sort.SliceStable(ys, func(i, j int) bool { return cnt[ys[i]] > cnt[ys[j]] })
		ok := true
		for _, y := range ys {
			ch := make([]candidate, 0, len(b))
			for _, c := range b {
				mismatch := e.s[c.id][q] != y
				if c.used && mismatch {
					continue
				}
				ch = append(ch, candidate{c.id, c.used || mismatch})
			}
			if !e.win(ch, rem-1) {
				ok = false
				break
			}
		}
		if ok {
			e.memo[key] = true
			return true
		}
	}
	e.memo[key] = false
	return false
}
func main() {
	for n := 4; n <= 6; n++ {
		for a := 1; a <= n/2; a++ {
			e := engine{n: n, s: states(n, a), memo: map[string]bool{}}
			b := make([]candidate, len(e.s))
			for i := range b {
				b[i] = candidate{i, false}
			}
			w := e.win(b, n)
			opt := n + 1
			if w {
				opt = n
			}
			fmt.Printf("%d+%d states=%d cap%d=%v optimum=%d calls=%d memo=%d\n", a, n-a, len(e.s), n, w, opt, e.calls, len(e.memo))
		}
	}
}

// Unoptimized direct recurrence for the induction base, no volume/memo/last-step shortcuts.
func direct(s []state, b []candidate, rem int) bool {
	if len(b) <= 1 {
		return true
	}
	if rem == 0 {
		return false
	}
	n := len(s[0])
	for q := 0; q < n; q++ {
		ok := true
		for y := 0; y < n; y++ {
			ch := make([]candidate, 0, len(b))
			for _, c := range b {
				m := s[c.id][q] != y
				if c.used && m {
					continue
				}
				ch = append(ch, candidate{c.id, c.used || m})
			}
			if !direct(s, ch, rem-1) {
				ok = false
				break
			}
		}
		if ok {
			return true
		}
	}
	return false
}
func init() {
	s := states(4, 2)
	b := make([]candidate, len(s))
	for i := range b {
		b[i] = candidate{i, false}
	}
	for q := 0; q < 4; q++ {
		bits := ""
		for y := 0; y < 4; y++ {
			ch := make([]candidate, 0, len(b))
			for _, c := range b {
				ch = append(ch, candidate{c.id, s[c.id][q] != y})
			}
			if direct(s, ch, 3) {
				bits += "1"
			} else {
				bits += "0"
			}
		}
		fmt.Printf("direct balanced base q%d replies[0..3]=%s\n", q, bits)
	}
	if direct(s, b, 4) || !direct(s, b, 5) {
		panic("direct base mismatch")
	}
}
