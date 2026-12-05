import sys
import time

def my_solution(file):
    start = time.perf_counter()
    print(f'')
    print(f'')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def reddit_solution(file):
    start = time.perf_counter()
    print(f'')
    print(f'')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else ''
    my_solution(file)
    print('')
    reddit_solution(file)