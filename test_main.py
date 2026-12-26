import itertools, random
from functools import reduce
from main import solve_one
assert solve_one(5, [0b00111, 0b01100, 0b11000, 0b10101]) == 2
assert solve_one(4, [0b0011, 0b0110, 0b0001]) == -1
assert solve_one(1, [1]) == 1
random.seed(7)
for _ in range(200):
    U = random.randint(1, 12); M = random.randint(1, 14)
    subs = []
    for _ in range(M):
        mask = 0
        for e in range(U):
            if random.random() < 0.35: mask |= 1 << e
        subs.append(mask)
    full = (1 << U) - 1; exp = -1
    for r in range(M + 1):
        if any(reduce(int.__or__, c, 0) == full for c in itertools.combinations(subs, r)):
            exp = r; break
    assert solve_one(U, subs) == exp
print('all tests passed')