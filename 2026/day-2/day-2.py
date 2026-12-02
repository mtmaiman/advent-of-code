import time

def my_solution(file):
    start = time.perf_counter()
    program = open(file, 'r').read().strip()
    pos = 0
    displacement = 0

    for instruction in program:
        step = 'roygbv'.index(instruction)

        if pos < step:
            displacement += step - pos
        else:
            displacement += 6 - pos + step

        pos = step

    print(f'part 1: {displacement}')

    pos = 0
    displacement = 0
    key = 'rvbgyo'
    program = sorted(program, key = lambda instruction: key.index(instruction))

    for instruction in program:
        step = 'roygbv'.index(instruction)

        if pos < step:
            displacement += step - pos
        else:
            displacement += 6 - pos + step

        pos = step

    print(f'part 2: {displacement}')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def reddit_solution(file):
    start = time.perf_counter()
    p = ['rvbgyo'.index(c) for c in open(file, 'r').read().strip()]

    for p in p, sorted(p):
        print(sum(6-(b-a)%6 for a,b in zip([0]+p, p)))

    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

file = 'day-2.input'
my_solution(file)
print('')
reddit_solution(file)