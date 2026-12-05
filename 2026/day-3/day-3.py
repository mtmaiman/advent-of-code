import sys
import time

def my_solution(file):
    start = time.perf_counter()
    lines = [line.strip() for line in open(file)]
    squares = 0
    size = len(lines[0])
    step = size + 1
    forest = ''.join(lines)

    for index, plot in enumerate(forest):
        if plot == '#':
            for corner in range(index + step, len(forest), step):
                if index % size < corner % size and forest[corner] == '#' and forest[corner - (corner % size - index % size)] == '#' \
                    and forest[index + (corner % size - index % size)] == '#':
                    squares += 1

    print(f'{squares}')

    forest = [list(line) for line in lines]
    squares = 0

    # Get the first corner
    for r1 in range(size):
        for c1 in range(size):
            if forest[r1][c1] != '#':
                continue

            # Get the next right-hand corner
            for r2 in range(r1, size):
                for c2 in range(c1 + 1, size):
                    if forest[r2][c2] != '#':
                        continue

                    # Checking the third and fourth corners based on a calculated step pattern
                    rstep = c2 - c1
                    cstep = -(r2 - r1)

                    if r2 + rstep < size and c1 + cstep > -1 \
                        and forest[r1 + rstep][c1 + cstep] == '#' and forest[r2 + rstep][c2 + cstep] == '#':
                        squares += 1
                    
    print(f'{squares}')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def my_optimized_solution(file):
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

def reddit_solution(file):
    start = time.perf_counter()
    T = {(x,y) for x,r in enumerate(open(file))
           for y,c in enumerate(r) if c == '#'}
    S = [ a==c for a,b in T for c,d in T-{(a,b)}
            if {(a+d-b,b+a-c), (c+d-b,d+a-c)}<T]
    print(f'{sum(S)//2}\n{len(S)//4}')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else ''
    my_solution(file)
    print('')
    my_optimized_solution(file)
    print('')
    reddit_solution(file)