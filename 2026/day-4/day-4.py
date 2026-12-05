import sys
import time

def my_solution(file):
    start = time.perf_counter()
    barcodes = [line.strip() for line in open(file)]
    barcodes.append(''.join(['' + barcode for barcode in barcodes]))
    part1 = part2 = 0

    for bindex, barcode in enumerate(barcodes):
        reprint = []

        for slice_length in range(1,len(barcode) + 1):
            slices = [barcode[col:col + slice_length] for col in range(0, len(barcode), slice_length)]

            for sindex in range(slice_length):
                occupied = '?'

                for col in slices:
                    if len(col) <= sindex or col[sindex] == '?':
                        continue

                    if col[sindex] != occupied and occupied != '?':
                        break
                    else:
                        occupied = col[sindex]
                else:
                    continue
                break
            else:
                for slice in slices:
                    for sindex in range(len(slice)):
                        if sindex < len(reprint):
                            if reprint[sindex] != '?':
                                continue
                            else:
                                reprint[sindex] = slice[sindex]
                        else:
                            reprint.append(slice[sindex])
                break

        if (bindex == len(barcodes) - 1):
            part2 = len(reprint)
        else:
            part1 += len(reprint)

    print(part1)
    print(part2)
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def my_optimized_solution(file):
    start = time.perf_counter()
    barcodes = [line.strip() for line in open(file)]
    min_slice = lambda barcode: slice_length for slice_length in range(1, len(barcode) + 1) if all(len(set(barcode[col::slice_length]) - {'?'} <= 1 for col in range(slice_length)))

def reddit_solution(file):
    start = time.perf_counter()
    f = lambda line: next(p for p in range(1, len(line)+1) if all(len({*line[q::p],'?'})<3 for q in range(p)))
    lines = open(file).read().split()
    print(f'{sum(map(f, lines))}\n{f(''.join(lines))}')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else ''
    my_solution(file)
    print('')
    reddit_solution(file)