def max_profit_cooldown(prices: list[int]) -> int:
    # best cash at the end of day i in each state
    hold, sold, rest = float("-inf"), float("-inf"), 0
    for p in prices:
        hold, sold, rest = (
            max(hold, rest - p),  # keep holding, or buy today (only from rest: cooldown)
            hold + p,             # sell today
            max(rest, sold),      # idle; yesterday's sale makes today the cooldown day
        )
    return max(sold, rest)


def max_profit_fee(prices: list[int], fee: int) -> int:
    hold, free = float("-inf"), 0  # free = not holding a share
    for p in prices:
        hold, free = max(hold, free - p), max(free, hold + p - fee)
    return free
