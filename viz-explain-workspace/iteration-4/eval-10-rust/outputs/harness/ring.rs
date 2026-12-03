// A fixed-size ring buffer that overwrites the oldest item when full. Run: rustc ring.rs -o ring && ./ring

struct Ring {
    slots: [Option<u32>; 4],
    head: usize, // next slot to write
    len: usize,
}

impl Ring {
    fn new() -> Self {
        Ring { slots: [None; 4], head: 0, len: 0 }
    }

    fn push(&mut self, value: u32) -> Option<u32> { eprintln!("@viz enter value={} head={} len={} slots={:?}", value, self.head, self.len, self.slots);
        let old = self.slots[self.head].replace(value); eprintln!("@viz replace slot={} old={:?} new={}", self.head, old, value);
        self.head = (self.head + 1) % self.slots.len(); eprintln!("@viz advance head={}", self.head);
        if self.len < self.slots.len() { eprintln!("@viz check len={} cap={}", self.len, self.slots.len());
            self.len += 1; eprintln!("@viz grow len={}", self.len);
            eprintln!("@viz returns None"); None
        } else {
            eprintln!("@viz returns {:?}", old); old
        }
    }

    fn oldest_first(&self) -> Vec<u32> {
        let start = (self.head + self.slots.len() - self.len) % self.slots.len(); eprintln!("@viz oldest start={} len={}", start, self.len);
        (0..self.len).map(|i| self.slots[(start + i) % self.slots.len()].unwrap()).collect()
    }
}

fn main() {
    let mut ring = Ring::new();
    let mut dropped = Vec::new();
    for v in [10, 20, 30, 40, 50, 60] {
        if let Some(gone) = ring.push(v) {
            dropped.push(gone);
        }
    eprintln!("@viz after value={} slots={:?} head={} len={}", v, ring.slots, ring.head, ring.len); }
    println!("{:?} dropped {:?}", ring.oldest_first(), dropped);
}
