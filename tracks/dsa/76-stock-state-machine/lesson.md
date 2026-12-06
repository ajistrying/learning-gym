# State-machine DP: stock trading

**Why this pattern exists.** Some problems are not "pick items" but "you are in some **mode**, and each
step you may switch modes by the rules". Rate limiters, retry/backoff, protocol handshakes, a trader who
holds a share or doesn't. When the rules depend on the mode, `dp[i]` alone forgets too much. Add the
mode to the state: `dp[i][state]`. With a handful of states this is still O(n), and usually O(1) space.

## The machine

One share at a time; you must sell before buying again. With a **one-day cooldown** after each sale:

```
          buy (-p)                   sell (+p)
  REST  ------------->   HOLD   --------------->  SOLD
  ^  |                   ^  |                       |
  |  | wait              |  | wait                  | wait (forced: cooldown)
  |  v                   |  v                       |
  REST <---------------------------------------------+
```

```
+---------------- DP method ------------------------------------------------+
| State      after day i, best cash you can have in each mode:               |
|            hold = owning a share, sold = sold today, rest = free to buy    |
| Transition hold' = max(hold, rest - p)    keep it, or buy (only from rest) |
|            sold' = hold + p               sell today                       |
|            rest' = max(rest, sold)        idle; yesterday's sale cools off |
| Base       before day 0: hold = -inf (impossible), sold = -inf, rest = 0   |
| Order      day by day; all three from YESTERDAY's values, simultaneously   |
| Answer     max(sold, rest) after the last day (never end holding)          |
| Space      O(1): three numbers                                             |
+---------------------------------------------------------------------------+
```

The table for `[1, 2, 3, 0, 2]`:

```
day   p    hold   sold   rest
 -    -    -inf   -inf    0
 0    1     -1    -inf    0      buy at 1
 1    2     -1      1     0      sell at 2
 2    3     -1      2     1      (sell at 3 would give 2; rest picks up yesterday's 1)
 3    0      1     -1     2      buy at 0 from rest=1
 4    2      1      3     2      sell at 2: 1 + 2 = 3
answer max(3, 2) = 3
```

**Two classic bugs.**
1. **Updating in place**: `hold = max(hold, rest - p)` then `sold = hold + p` uses **today's** hold, so
   you buy and sell on the same day. Use one tuple assignment (or temporaries).
2. **0 instead of -inf**: `hold = 0` at the start means "I own a share I paid nothing for". Unreachable
   states must be `-inf` (or a very negative number).

## With a transaction fee instead

No cooldown, but every sale costs `fee`. Two states are enough:

```
hold' = max(hold, free - p)
free' = max(free, hold + p - fee)       # charge the fee once per round trip (on the sell)
```

Recognizing that the fee kills tiny trades is the point: with `fee = 2`, a rise of 1 is not worth
trading, and two rises separated by a small dip may be better as one long hold. The DP decides; no
greedy rule needed.

## Your task (`exercise.py`)
`prices[i]` is the price on day `i` (non-negative ints). You hold at most one share; start and end with
none; profit is total sells minus buys (minus fees). Return an `int` (`0` if no trade helps, or for `[]`).
1. `max_profit_cooldown(prices) -> int`: after a sale you cannot buy on the next day.
2. `max_profit_fee(prices, fee) -> int`: no cooldown, but each completed transaction pays `fee`.

Examples: `max_profit_cooldown([1, 2, 3, 0, 2]) == 3`, `max_profit_fee([1, 3, 2, 8, 4, 9], 2) == 8`.
The tests run 200,000 days with a time limit; trying every action sequence is 3ⁿ.

## Interview variants (the whole "stock" family is one machine)
- **One transaction**: track the minimum price so far; best `p - min_so_far`.
- **Unlimited transactions**: sum of all positive day-to-day rises (the fee version with `fee = 0`).
- **At most 2 / at most k transactions**: add the count to the state, `hold[j]`, `free[j]`
  (see the follow-up). O(n·k).
- **Same machine, other domains**: "paint houses, no two neighbors the same color" (state = last color),
  "min swaps to make two sequences increasing" (state = swapped or not at i).

## How this connects
- 37 (house robber) was already a 2-state machine: "robbed the previous house" or not. Cooldown is the
  same idea with a third state.
- 36 (climbing stairs) taught rolling variables; here we roll a whole **vector** of states.
- 38 / 73: those states were amounts; here they are modes. In both cases, the trick is choosing a
  state that holds everything the future needs to know, and nothing more.
- 77 extends "a few states per position" to trees (a pair per node) and to sets (a bitmask state).
