import sys
import time

def my_solution(file):
    start = time.perf_counter()
    eqs = [line.split(' = ')[-1].replace('acc', '').replace('if', '').split() for line in open(file)]
    eqs = [[int(ch) if ch.lstrip('-').isdigit() else ch for ch in eq] for eq in eqs]
    seeds = {(2026, 2026)}
    acc = 2026

    def forward(eq, acc):
        if '<' in eq and acc < eq[-1] \
        or '>' in eq and acc > eq[-1] \
        or all(comparator not in eq for comparator in ('<', '>')):
            if '+' in eq:
                if eq.index('+') == 0:
                    return acc + eq[eq.index('+') + 1]
                else:
                    return eq[eq.index('+') - 1] + acc
            else:
                if eq.index('-') == 0:
                    return acc - eq[eq.index('-') + 1]
                else:
                    return eq[eq.index('-') - 1] - acc
        else:
            return acc

    for eq in eqs:
        acc = forward(eq, acc)

    print(acc)

    def backward(eq, seed):
        start, end = seed
        W = [c for c in eq if type(c) == int]
        X = W[0]

        if '+' in eq:
            start, end = start - X, end - X
        else:
            start, end = X - end, X - start

        if '<' not in eq and '>' not in eq:
            return {(start, end)}

        Y = W[1]
        ranges = set()
        inf = float('inf')

        if '<' in eq:
            true_part, false_part = (-inf, Y - 1), (Y, inf)
        else:
            true_part, false_part = (Y + 1, inf), (-inf, Y)

        for (left, right), (lo, hi) in [((start, end), true_part), (seed, false_part)]:
            left, right = max(left, lo), min(right, hi)

            if left <= right:
                ranges.add((left, right))

        return ranges

    for eq in eqs[::-1]:
        ranges = set()
        merged = []

        for seed in seeds:
            ranges |= backward(eq, seed)

        for left, right in sorted(ranges):
            if merged and left <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], right))
            else:
                merged.append((left, right))
        
        seeds = set(merged)

    print(sum(right - left + 1 for left, right in seeds))
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def reddit_solution(file):
    start = time.perf_counter()
    cur = [2026, 2027]

    for l in list(open(file))[::-1]:
        x, _, y, *cond = l.split()[2:]
        
        if x == 'acc': pre = [b - int(y) for b in cur]
        if y == 'acc': pre = [int(x)-b+1 for b in cur[::-1]]
        if not cond: cur = pre; continue

        cmp, z = cond[2:]
        cut = int(z) + (cmp == '>')
        L,R = (cur, pre) if cmp == '>' else (pre, cur)
        L = [b for b in L if b < cut]
        R = [b for b in R if b > cut]
        cur = L + ([cut] if len(L+R) %2 else []) + R

    print(sum(cur[1::2]) - sum(cur[::2]))
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else ''
    my_solution(file)
    print('')
    reddit_solution(file)