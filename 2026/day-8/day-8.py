import sys
import time

from math import isqrt

def my_solution(file):
    start = time.perf_counter()
    seed, pointer, length = [line.split(':')[-1].strip() for line in open(file)]
    pointer1 = int(pointer) - 1
    pointer2 = int(pointer) + 100000000000000 - 1

    for password, pointer in (('', pointer1), ('', pointer2)):
        pos = pointer

        while len(password) < int(length):
            while pos >= len(seed):
                iteration = int((1 + isqrt(1 + 8 * (pos - len(seed)))) / 2)
                iteration_start = len(seed) + (iteration - 1) * iteration // 2
                offset = pos - iteration_start
                pos = 2 * iteration - 2 - offset

            password += seed[pos]
            pos = pointer + len(password)

        print(password)
    
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def reddit_solution(file):
    start = time.perf_counter()
    seed, *nums = (line.split()[-1] for line in open(file))
    pointer, length = map(int, nums)

    def letter(p, l=len(seed)):
        while p > l:
            p = p - l
            c = round((2*p) ** 0.5)
            p = c * (c+1) // 2 - p + c

        return seed[p - 1]

    for pointer in pointer, pointer+100000000000000:
        print(''.join(map(letter, range(pointer, pointer+length))))
    
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else ''
    my_solution(file)
    print('')
    reddit_solution(file)