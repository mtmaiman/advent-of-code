import time

def my_solution(file):
    start = time.perf_counter()
    print(f'part 1: {p1}')
    print(f'part 2: {p2}')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def reddit_solution(file):
    start = time.perf_counter()
    print(f'part 1: {p1}')
    print(f'part 2: {p2}')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

file = 'day-n.input'
my_solution(file)
print('')
reddit_solution(file)