import time

def my_solution(file):
    start = time.perf_counter()
    forest = [(r, c) for r, line in enumerate(open(file))
                    for c, ch in enumerate(line) if ch == '#']
    trees = set(forest)
    part1 = part2 = 0

    for index, (r1, c1) in enumerate(forest):
        for r2, c2 in forest[index + 1:]:
            if c2 <= c1:
                continue

            rstep, cstep = r2 - r1, c2 - c1

            if {(r1 + cstep, c1 - rstep), (r2 + cstep, c2 - rstep)} < trees:
                part2 += 1

                if rstep == 0:
                    part1 += 1

    print(f'{part1}\n{part2}')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

file = 'day-3.input'
my_solution(file)