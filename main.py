import sys
sys.setrecursionlimit(10000)

def solve_one(U, subsets):
    if U <= 0:
        return 0  # empty universe needs no subsets
    full = (1 << U) - 1
    # dedupe, drop empty, and mask off any stray bits outside the universe
    subs = list({s & full for s in subsets if s & full})
    union = 0
    for s in subs: union |= s
    if union != full:
        return -1
    if full in subs:
        return 1
    # remove dominated subsets (subset of another)
    subs.sort(key=lambda s: -s.bit_count())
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
    maxsize = max(s.bit_count() for s in subs)
    # Upper bound: several greedy scorings plus a multi-start pass that
    # forces each subset to be taken first. A tighter initial bound makes
    # every lower-bound prune in the DFS below fire earlier. All variants
    # only ever pick a subset with positive gain, so they always terminate
    # with a valid cover (the union check above guarantees one exists).
    def greedy(score, start=None):
        uncovered = full; cnt = 0
        if start is not None:
            uncovered &= ~start; cnt = 1
        while uncovered:
            pick = max(subs, key=lambda s: score((s & uncovered).bit_count(),
                                                  s.bit_count()))
            uncovered &= ~pick; cnt += 1
        return cnt
    scores = [
        lambda gain, size: (gain, size),
        lambda gain, size: (gain * gain / size, gain),
        lambda gain, size: (gain - 0.25 * (size - gain), gain),
    ]
    upper = min(greedy(sc) for sc in scores)
    theoretical_lb = -(-U // maxsize)
    if upper > theoretical_lb:
        for s in subs:
            cand = greedy(scores[0], start=s)
            if cand < upper:
                upper = cand
                if upper <= theoretical_lb:
                    break
    best = [upper]
    seen = {}
    # order subsets per element by size desc for branching
    for lst in coverers:
        lst.sort(key=lambda i: -subs[i].bit_count())

    def packing_lb(uncovered, limit):
        # Greedy maximal packing: elements pairwise not co-coverable each
        # need a distinct subset, so the packing size is a lower bound.
        # The bound depends on the order elements are considered, so try
        # rarest-first, commonest-first and index order, keeping the max,
        # and stop as soon as the bound is enough to prune this node.
        elems = []
        m = uncovered
        while m:
            b = m & -m; elems.append(b.bit_length() - 1); m ^= b
        orders = (sorted(elems, key=lambda e: len(coverers[e])),
                  sorted(elems, key=lambda e: -len(coverers[e])),
                  elems)
        best_lb = 0
        for order in orders:
            blocked = 0; cnt = 0
            for e in order:
                if blocked >> e & 1:
                    continue
                cnt += 1
                if cnt >= limit:
                    return cnt
                # block all elements sharing a subset with e
                for i in coverers[e]:
                    blocked |= subs[i]
            if cnt > best_lb:
                best_lb = cnt
        return best_lb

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
        unc = uncovered.bit_count()
        lb = -(-unc // maxsize)
        if depth + lb >= best[0]:
            return
        if depth + lb >= best[0] - 2:
            # Near the pruning frontier, pay for the stronger bound based
            # on the best gain actually available on the uncovered set.
            max_gain = max((s & uncovered).bit_count() for s in subs)
            lb = max(lb, -(-unc // max_gain))
            if depth + lb >= best[0]:
                return
        lb2 = packing_lb(uncovered, best[0] - depth)
        if depth + lb2 >= best[0]:
            return
        # Branch on the uncovered element with fewest coverers. Scan all
        # of them: stopping early at 2 coverers can miss a forced element
        # with a single coverer, which needs no branching at all.
        m = uncovered; chosen_list = None
        while m:
            b = m & -m; e = b.bit_length() - 1; m ^= b
            lst = coverers[e]
            if chosen_list is None or len(lst) < len(chosen_list):
                chosen_list = lst
                if len(lst) == 1:
                    break
        if len(chosen_list) == 1:
            dfs(uncovered & ~subs[chosen_list[0]], depth + 1)
            return
        # Try coverers by gain desc, dropping any candidate whose coverage
        # of the uncovered set is contained in another candidate's: swapping
        # in the larger one never hurts, so the smaller branch is redundant.
        cands = sorted(chosen_list,
                       key=lambda i: -(subs[i] & uncovered).bit_count())
        rels = [subs[i] & uncovered for i in cands]
        cands = [i for idx, i in enumerate(cands)
                 if not any(p != idx and rels[idx] | rels[p] == rels[p]
                            and (rels[p] != rels[idx] or p < idx)
                            for p in range(len(cands)))]
        for i in cands:
            dfs(uncovered & ~subs[i], depth + 1)
    dfs(full, 0)
    return best[0]

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 0
    t = data[pos]; pos += 1
    out = []
    for _ in range(max(t, 0)):
        if pos + 2 > len(data):
            break  # truncated header: stop instead of crashing
        U = data[pos]; M = data[pos + 1]; pos += 2
        subsets = []
        complete = True
        for _ in range(max(M, 0)):
            if pos >= len(data):
                complete = False; break
            k = data[pos]; pos += 1
            if k < 0 or pos + k > len(data):
                complete = False; break  # truncated subset: emit nothing for it
            mask = 0
            for e in data[pos:pos + k]:
                if 0 <= e < U:  # ignore out-of-range element indices
                    mask |= 1 << e
            pos += k
            subsets.append(mask)
        if not complete:
            break
        out.append(str(solve_one(U, subsets)))
    if out:
        sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()