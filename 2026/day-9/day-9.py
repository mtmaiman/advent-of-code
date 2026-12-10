import sys
import time

def my_solution(file):
    ON = 'ON'
    OFF = 'OFF'
    OPEN = 'OPEN'
    DIRECTIONS = {'up': (-1, 0), 'down': (1, 0), 'left': (0, -1), 'right': (0, 1)}
    TILES = {
        '|': {'up', 'down'},
        '-': {'left', 'right'},
        'F': {'right', 'down'},
        '7': {'left', 'down'},
        'L': {'up', 'right'},
        'J': {'up', 'left'},
    }
    TILE_FROM_SIDES = {frozenset(sides): tile for tile, sides in TILES.items()}
    SCORE = {'-': 3, '|': 2, '7': 7, 'J': 13, 'L': 11, 'F': 5}
    
    start = time.perf_counter()
    grid = [list(line.strip()) for line in open(file) if line.strip()]
    rows, cols = len(grid), len(grid[0])

    def neighbors(row, col):
        for direction, (row_offset, col_offset) in DIRECTIONS.items():
            next_row, next_col = row + row_offset, col + col_offset

            if 0 <= next_row < rows and 0 <= next_col < cols:
                edge = tuple(sorted([(row, col), (next_row, next_col)]))
                yield direction, edge

    def fill_and_score():
        for (row, col), cell_neighbors in open_cells.items():
            on_sides = frozenset(direction for direction, edge in cell_neighbors if edges[edge] == ON)
            grid[row][col] = TILE_FROM_SIDES.get(on_sides, '.')

        score = 0

        for row, line in enumerate(grid):
            for col, tile in enumerate(line):
                score += SCORE.get(tile, 0) * (1 + row + 1000 * col)

        return score
    
    edges = {}

    for row in range(rows):
        for col in range(cols):
            tile = grid[row][col]

            for direction, edge in neighbors(row, col):
                if tile == '#':
                    edges[edge] = OFF
                elif tile in TILES:
                    edges[edge] = ON if direction in TILES[tile] else OFF
                else:
                    edges.setdefault(edge, OPEN)

    open_cells = {}

    for row in range(rows):
        for col in range(cols):
            if grid[row][col] == '.':
                open_cells[(row, col)] = list(neighbors(row, col))

    cells = sum(tile != '#' for line in grid for tile in line)
    all_neighbors = {(r, c): [edge for _, edge in neighbors(r, c)] for r in range(rows) for c in range(cols)}

    for walk in (False, True):
        changed = True

        while changed:
            changed = False

            for (row, col), cell_neighbors in open_cells.items():
                cell_edges = [edge for _, edge in cell_neighbors]
                on_count = sum(edges[edge] == ON for edge in cell_edges)
                possible_count = sum(edges[edge] != OFF for edge in cell_edges)

                if walk and on_count == 1:
                    this_cell = (row, col)
                    path = next(edge for edge in cell_edges if edges[edge] == ON)

                    while path:
                        next_cell = path[1] if path[0] == this_cell else path[0]
                        next_cell_edges = all_neighbors[next_cell]
                        step = next((edge for edge in next_cell_edges if edges[edge] == ON and edge != path), None)

                        if step is not None:
                            path = step
                            this_cell = next_cell
                        else:
                            closing = next((edge for edge in next_cell_edges if edge in cell_edges), None)

                            if closing is not None and edges[closing] == OPEN and list(edges.values()).count(ON) + 1 < cells:
                                edges[closing] = OFF
                                changed = True

                            path = False

                if on_count == 2:
                    fill = OFF
                elif possible_count == 2:
                    fill = ON
                else:
                    continue

                for edge in cell_edges:
                    if edges[edge] == OPEN:
                        edges[edge] = fill
                        changed = True

        if walk:
            part2 = fill_and_score()
        else:
            part1 = fill_and_score()

    print(part1)
    print(part2)
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def reddit_solution(file):
    start = time.perf_counter()
    U, D, L, R = -1, 1, -1j, 1j
    DIRS = {'|':{U,D}, '-':{L,R}, 'F':{D,R}, '7':{D,L},
            'L':{U,R}, 'J':{U,L}, '.':{U,D,L,R}, '#':{}}
    COST = {'|':2,'-':3,'F':5,'7':7,'L':11,'J':13,'.':0}
    G = {r+c*1j: {r+c*1j+d for d in DIRS[x]}
            for r, l in enumerate(open(file))
            for c, x in enumerate(l.strip())}

    for part in 1, 2:
        prev = {}

        while prev != G:
            prev = G.copy()

            for p in G:
                if len(G[p]) == 2: continue

                G[p] = {q for q in G[p] if q in G and p in G[q]}
                done = {q for q in G[p] if len(G[q]) == 2}

                if len(done) == 2:
                    G[p] = done

                if len(done) == 1 and part == 2:
                    a, (b,) = p, done

                    while len(G[b]) == 2:
                        a, (b,) = b, G[b] - {a}

                    G[p] -= {b}

    print(int(sum(COST[d] * (1 + p.real + p.imag*1000)
                  for p in G for d in DIRS
                  if DIRS[d] == {q-p for q in G[p]})))
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else ''
    my_solution(file)
    print('')
    reddit_solution(file)