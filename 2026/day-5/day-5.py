import re
import sys
import time

def my_solution(file):
    start = time.perf_counter()

    def execute(button, display):
        if re.fullmatch(r'\[[0-9]\]', button):
            if display == '0':
                display = button[1]
            else:
                display += button[1]
        elif re.fullmatch(r'\[\*[0-9]\]', button):
            display = str(int(display) * int(button[2]))
        elif re.fullmatch(r'\[/[0-9]\]', button):
            if display != '0':
                display = str(int(display) // int(button[2]))
        elif re.fullmatch(r'\[[0-9]->[0-9]\]', button):
            display = display.replace(button[1], button[4])
        elif re.fullmatch(r'\[oct\]', button):
            display = oct(int(display))[2:]
        elif re.fullmatch(r'\[bksp\]', button):
            if len(display) < 2:
                display = str(0)
            else:
                display = display[:-1]
        else:
            raise ValueError(f'{button}')

        return str(int(display))

    buttons = open(file).read().strip().split()
    visited = {'0'}
    layer = {'0'}
    depth = 1

    while layer:
        frontier = set()

        for display in layer:
            for button in buttons:
                next_display = execute(button, display)

                if len(next_display) > 4 or next_display in visited:
                    continue

                frontier.add(next_display)
                visited.add(next_display)

        layer = frontier

        if (depth == 3):
            print(sum(map(int, visited)))

        depth += 1

    print(sum(map(int, visited)))
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def reddit_solution(file):
    start = time.perf_counter()

    def press(d, b):
        match [*b][1:-1]:
            case A,:     return d * 10 + int(A)
            case '*',A:  return d * int(A)
            case '/',A:  return d // int(A)
            case 'b',*_: return d // 10
            case 'o',*_: return int(oct(d)[2:])
            case A,*_,B: return int(str(d).replace(A,B))

    btns = open(file).read().split()
    todo, seen = {0}, {0}

    for i in range(1000):
        if i in (3, 999): print(sum(seen))

        todo =  {press(d, b) for d in todo for b in btns
                            if press(d, b)<=9999} - seen
        seen |= todo
    
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else ''
    my_solution(file)
    print('')
    reddit_solution(file)