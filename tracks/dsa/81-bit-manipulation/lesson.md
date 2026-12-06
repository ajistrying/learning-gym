# Bit manipulation

**Why this exists.** An int is a vector of bits that the CPU processes all at once. Some problems that
look like they need a hash set, a loop, or recursion collapse into a few operators: XOR cancels pairs,
`n & (n - 1)` drops one bit, and the integers `0 .. 2^n - 1` *are* the subsets of n items.

### Bit tricks table

| trick | expression | example (n = 12 = `0b1100`) |
|---|---|---|
| test bit k | `n >> k & 1` | bit 2 -> 1 |
| set / clear / flip bit k | `n \| 1 << k`, `n & ~(1 << k)`, `n ^ 1 << k` | set bit 0 -> 13 |
| lowest set bit (lowbit) | `n & -n` | 4 |
| drop the lowest set bit | `n & (n - 1)` | 8 |
| power of two? | `n > 0 and n & (n - 1) == 0` | False |
| all ones in the low k bits | `(1 << k) - 1` | k = 4 -> 15 |
| x ^ x, x ^ 0 | `0`, `x` | pairs cancel, order does not matter |
| popcount DP | `bits[i] = bits[i >> 1] + (i & 1)` | 12 -> bits[6] + 0 = 2 |
| iterate subsets of a mask | `s = mask; while s: ...; s = (s - 1) & mask` | 12 -> 12, 8, 4 |
| multiply / divide by 2^k | `x << k`, `x >> k` (floor) | 12 >> 2 = 3 |

**Precedence.** Python binds `+ -` tighter than `<< >>`, then `&`, then `^`, then `|`, and comparisons
loosest of all. So `n & n - 1 == 0` means `(n & (n - 1)) == 0` and `1 << k - 1` means `1 << (k - 1)`.
C, Java and JavaScript put `==` *above* `&`, so the same line means something else there. Parenthesize
anyway; it costs nothing and reads the same in every language.

**Python's ints are unbounded.** `-n` behaves like infinite two's complement (`-12` is `...11110100`),
so `n & -n` works for any positive n. There is no 32-bit wraparound: "reverse a 32-bit number" must loop
exactly `width` times and you choose the width.

### The five problems
- **Single number.** Every value appears twice except one. XOR everything: pairs cancel, the loner
  survives. O(n) time, O(1) space, no set.
- **Counting bits** for every i in 0..n: `i >> 1` is i without its last bit, and it is smaller, so its
  count is already known. DP in O(n) total.
- **Power of two / lowbit**: rows 3-5 of the table.
- **Subsets via bitmasks.** Mask `m` from 0 to `2^n - 1`; item `i` is in subset `m` iff bit i is set.
  Iterative, no recursion, and masks are hashable state for bitmask DP (**77**).
- **Reverse bits.** Repeat `width` times: shift the output left, append the input's lowest bit, shift
  the input right.

## Your task (`exercise.py`)
No `bin`, `format`, `str`, `[::-1]`, `bit_count`, `bit_length`, `itertools`, `Counter`: operators only.
- `single_number(nums) -> int`: every value appears exactly twice except one; return it (values may be
  negative). O(1) extra memory (tests measure it).
- `count_bits(n) -> list[int]`: `out[i]` = number of 1 bits in i, for i in 0..n. O(n).
- `is_power_of_two(n) -> bool`: False for 0 and negatives.
- `lowest_set_bit(n) -> int`: the value of n's lowest set bit (`12 -> 4`), 0 for 0. n >= 0.
- `subsets(items) -> list[list]`: all subsets, the k-th one built from mask k (k = 0 .. 2^n - 1), with
  items in their original order: `[1,2,3] -> [[], [1], [2], [1,2], [3], [1,3], [2,3], [1,2,3]]`.
- `reverse_bits(n, width=32) -> int`: n has at most `width` bits; return them reversed
  (`reverse_bits(0b1011, 4) == 0b1101`).

## How this connects
`n & -n` is the engine of the Fenwick tree (**78**). Mask subsets are the iterative twin of backtracking
subsets (**29**) and the state of tree and bitmask DP (**77**). XOR cancellation reappears in "find the
missing number" and parity checks; popcount (`int.bit_count()` in real code) shows up in Hamming
distance and in bitset tricks for set intersection.
