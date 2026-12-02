# Top k: frequent words and kth largest

**Why this pattern exists.** "The 10 most viewed pages", "the 3 closest restaurants", "the 100 biggest
transactions": you need the best k out of n where n is huge and k is small. Sorting everything is
O(n log n) and needs all data in memory. A **heap of size k** does it in O(n log k) and O(k) memory,
and works on a stream.

**The trick: keep the k best in a MIN-heap.** The root is the *worst* of your current top k. For each
new item: if the heap has fewer than k items, push it; otherwise, if the item beats the root, replace
the root (`heapq.heapreplace` or `heappushpop`). At the end the heap holds the top k, and the root is
exactly the kth largest.

```
k = 3, stream 5 1 9 3 7 8
heap after 5,1,9: [1 5 9]   root 1
3 > 1 -> replace: [3 5 9]
7 > 3 -> replace: [5 7 9]
8 > 5 -> replace: [7 8 9]   kth largest = 7
```

**Using `heapq`.** Now that you built a heap yourself, use the library: `heapq.heappush`, `heappop`,
`heapreplace`, `nlargest`. It is a min-heap over a plain list.

**Tie-breaking.** Heaps compare whole items, so push tuples. For "most frequent words, ties broken
alphabetically" you need an order where *higher count* wins and, among equal counts, *smaller word*
wins. Tuples like `(count, word)` would prefer the larger word on ties, so think carefully about the
key (or use `heapq.nsmallest` with a key like `(-count, word)`).

## Your task (`exercise.py`)
1. `kth_largest(nums, k) -> int`: the kth largest value (1-based, duplicates count separately:
   `kth_largest([3, 3, 1], 2) == 3`). Use a size-k heap; `1 <= k <= len(nums)`.
2. `top_k_frequent(words, k) -> list[str]`: the k most frequent words, most frequent first; equal
   counts ordered alphabetically. If there are fewer than k distinct words, return all of them.

Example: `top_k_frequent(["b", "a", "c", "b", "a", "d"], 3) -> ["a", "b", "c"]`.
