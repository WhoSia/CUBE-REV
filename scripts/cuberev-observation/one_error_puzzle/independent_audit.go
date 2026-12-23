package main

import "fmt"

type State [9]byte
type Candidate struct {
	s State
	e int
}

func col(i int) int { return (i/3 + i%3) % 2 }
func bfs() []State {
	root := State{0, 1, 2, 3, 4, 5, 6, 7, 8}
	queue := []State{root}
	seen := map[State]bool{root: true}
	for i := 0; i < len(queue); i++ {
		s := queue[i]
		p := 0
		for s[p] != 0 {
			p++
		}
		for j := 0; j < 9; j++ {
			dx := p/3 - j/3
			dy := p%3 - j%3
			if dx*dx+dy*dy != 1 {
				continue
			}
			t := s
			t[p], t[j] = t[j], t[p]
			if !seen[t] {
				seen[t] = true
				queue = append(queue, t)
			}
		}
	}
	return queue
}

var calls [5]int

func feasible(b []Candidate, k int) bool {
	calls[k]++
	if len(b) <= 1 {
		return true
	}
	if k == 0 {
		return false
	}
	for q := 0; q < 9; q++ {
		var branches [9][]Candidate
		for _, c := range b {
			for y := 0; y < 9; y++ {
				e := c.e
				if int(c.s[q]) != y {
					e++
				}
				if e <= 1 {
					branches[y] = append(branches[y], Candidate{c.s, e})
				}
			}
		}
		ok := true
		for _, ch := range branches {
			if !feasible(ch, k-1) {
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
func main() {
	states := bfs()
	if len(states) != 181440 {
		panic("BFS size")
	}
	leaf := map[[3]int]bool{}
	for b := 0; b <= 4; b++ {
		a := 5 - b
		for bc := -1; bc <= 1; bc++ {
			if bc == 1 && b == 0 {
				continue
			}
			var qs []int
			for c := 0; c < 2; c++ {
				n := a
				if c == 1 {
					n = b
				}
				for i := 0; i < 9 && n > 0; i++ {
					if col(i) == c {
						qs = append(qs, i)
						n--
					}
				}
			}
			h := make([]byte, 5)
			l := byte(1)
			placed := false
			for i, q := range qs {
				if !placed && col(q) == bc {
					placed = true
					h[i] = 0
				} else {
					h[i] = l
					l++
				}
			}
			var pool []Candidate
			clean := 0
			for _, s := range states {
				e := 0
				for i, q := range qs {
					if s[q] != h[i] {
						e++
					}
				}
				if e <= 1 {
					pool = append(pool, Candidate{s, e})
					if e == 0 {
						clean++
					}
				}
			}
			if len(pool) != 252 || clean != 12 {
				panic("unexpected pool")
			}
			w := feasible(pool, 4)
			leaf[[3]int{a, b, bc}] = w
			fmt.Printf("leaf %d %d %d win=%t\n", a, b, bc, w)
		}
	}
	memo := map[[3]int]bool{}
	var game func(int, int, int) bool
	game = func(a, b, bc int) bool {
		k := [3]int{a, b, bc}
		if v, ok := memo[k]; ok {
			return v
		}
		if a+b == 5 {
			return leaf[k]
		}
		win := false
		for c := 0; c < 2; c++ {
			if c == 0 && a == 5 || c == 1 && b == 4 {
				continue
			}
			na, nb := a, b
			if c == 0 {
				na++
			} else {
				nb++
			}
			v := game(na, nb, bc)
			if bc == -1 {
				v = game(na, nb, c) && v
			}
			win = win || v
		}
		memo[k] = win
		return win
	}
	w := game(0, 0, -1)
	fmt.Printf("BFS=%d leafClasses=%d internalClasses=%d calls=%v root=%t\n", len(states), len(leaf), len(memo), calls, w)
	if w {
		panic("cap 9 unexpectedly feasible")
	}
}
