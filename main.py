import sys
sys.setrecursionlimit(10000)

def solve_one(U, subsets):
    full = (1 << U) - 1
    # dedupe, drop empty
    subs = list({s for s in subsets if s})
    union = 0
    for s in subs: union |= s
    if union != full:
        return -1
    if full in subs:
        return 1
    # remove dominated subsets (subset of another)
    subs.sort(key=lambda s: -bin(s).count('1'))
    kept = []
    for s in subs:
        if any(s | k == k for k in kept):
            continue
        kept.append(s)
    subs = kept
    # element -> subset indices
    coverers = [[] for _ in range(U)]
    for i, s in enumerate(subs):
        m = s
        while m:
            b = m & -m
            coverers[b.bit_length() - 1].append(i)
            m ^= b
    # greedy upper bound (best of a few tie-breaks via gain)
    def greedy():
        uncovered = full; cnt = 0
        while uncovered:
            best = max(subs, key=lambda s: bin(s & uncovered).count('1'))
            uncovered &= ~best; cnt += 1
        return cnt
    best = [greedy()]
    maxsize = max(bin(s).count('1') for s in subs)
    seen = {}
    # order subsets per element by size desc for branching
    for lst in coverers:
        lst.sort(key=lambda i: -bin(subs[i]).count('1'))

    def packing_lb(uncovered):
        # greedy maximal packing: elements pairwise not co-coverable
        blocked = 0; cnt = 0; m = uncovered
        while m:
            b = m & -m; e = b.bit_length() - 1; m ^= b
            if blocked >> e & 1:
                continue
            cnt += 1
            # block all elements sharing a subset with e
            for i in coverers[e]:
                blocked |= subs[i]
            m &= ~blocked
        return cnt

    def dfs(uncovered, depth):
        if not uncovered:
            if depth < best[0]: best[0] = depth
            return
        if depth + 1 >= best[0]:
            return
        prev = seen.get(uncovered)
        if prev is not None and prev <= depth:
            return
        seen[uncovered] = depth
        unc = bin(uncovered).count('1')
        lb = -(-unc // maxsize)
        if depth + lb >= best[0]:
            return
        lb2 = packing_lb(uncovered)
        if depth + lb2 >= best[0]:
            return
        # branch on uncovered element with fewest coverers
        m = uncovered; chosen = None; chosen_list = None
        while m:
            b = m & -m; e = b.bit_length() - 1; m ^= b
            lst = coverers[e]
            if chosen_list is None or len(lst) < len(chosen_list):
                chosen_list = lst
                if len(lst) <= 2:
                    break
        # try coverers by gain desc
        cands = sorted(chosen_list, key=lambda i: -bin(subs[i] & uncovered).count('1'))
        for i in cands:
            dfs(uncovered & ~subs[i], depth + 1)
            if depth + max(lb, lb2) + 1 >= best[0] and depth + 1 >= best[0] - 1:
                pass
    dfs(full, 0)
    return best[0]

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            U = next(it); M = next(it)
        except StopIteration:
            break
        subsets = []
        for _ in range(M):
            k = next(it); mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            subsets.append(mask)
        out.append(str(solve_one(U, subsets)))
    sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()