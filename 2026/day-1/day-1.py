import time

def my_solution(file):
    start = time.perf_counter()

    with open(file, 'r') as input:
        id_list = input.read().split()

    ids = {}

    for id in id_list:
        if id not in ids:
            ids[id] = 1
        else:
            ids[id] += 1

    # Three most common IDs
    sorted_ids = sorted(ids.items(), key = lambda item: item[1], reverse = True)
    first = int(sorted_ids[0][0])
    second = int(sorted_ids[1][0])
    third = int(sorted_ids[2][0])
    p1 = first * second * third
    
    print(f'part 1: {p1}')

    # Three least common IDs
    sorted_ids = sorted(ids.items(), key = lambda item: item[1])
    first = int(sorted_ids[0][0])
    second = int(sorted_ids[1][0])
    third = int(sorted_ids[2][0])
    p2 = first * second * third

    print(f'part 2: {p2}')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def reddit_solution(file):
    start = time.perf_counter()
    N = [int(n) for n in open(file)]
    a,b,c,*_,x,y,z = sorted(set(N), key=N.count)
    print(f'part 1: {x*y*z}')
    print(f'part 2: {a*b*c}')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

file = 'day-1.input'
my_solution(file)
print('')
reddit_solution(file)