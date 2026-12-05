# Bug hunt: carts leaking between sessions

## The bug report
> **CHK-412 (P1): customers see other people's items in their cart**
>
> Since the cart service went live, support has had a steady trickle of tickets:
>
> - A customer opened the site in a fresh browser and their cart already held a book they never
>   added. Another customer's checkout total included someone else's mug.
> - A customer tried coupon `WELCOME10` and got "coupon already applied", although it was their first
>   order. Meanwhile some customers get a 10% discount they never asked for.
> - It gets worse the longer the process runs. After a restart it looks fine for a while.
>
> **Repro (in a Python shell):**
> ```python
> from exercise import Cart, CartStore
> store = CartStore()
> store.get_or_create("alice").add("book", 2500)
> store.get_or_create("bob").items        # expected [], shows Alice's book
> ```
>
> **Expected:** every cart (every session) has its own items and its own applied coupons. A brand-new
> cart is empty. Coupons applied to one cart never affect another.

## Your task
`exercise.py` is the cart module as shipped. Find and fix the bug(s) so `test_exercise.py` passes.

- Keep the fix small: don't restructure the module or change any public signature (a test checks
  the parameter names of `Cart.__init__` and `Cart.add`).
- Some tests already pass; they pin down behaviour that works today. Keep them passing.
- Before you edit, write down in one sentence *why* the symptom only appears after the process has
  been running a while. That sentence is what you'd say in the interview.

## How to approach a debugging round
1. Reproduce: run the tests and read the first failure carefully.
2. Narrow: which object holds the data that leaks? Where is it created?
3. Explain the mechanism before changing anything, then make the smallest fix and re-run.
