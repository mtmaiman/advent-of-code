import heapq
import sys
import time
from collections import deque

def my_solution(file):
    start = time.perf_counter()
    DIR = [(0, -1), (0, 1), (-1, 0), (1, 0)]
    graphs = []

    for block in open(file).read().strip().split('\n\n'):
        graphs.append([list(line.strip()) for line in block.splitlines()])

    for solution in (1, 2):
        product = 1

        for graph in graphs:            
            shelters = set()
            robots = []

            for row, _ in enumerate(graph):
                for col, value in enumerate(_):
                    if value == 'S':
                        shelters.add((row, col))
                    elif value == '@':
                        robots.append((row, col))

            if solution == 1:
                starts = [(robot,) for robot in robots]
            else:
                starts = [tuple(robots)]

            queue = deque(starts)
            seen = {start: 0 for start in starts}
            goal = None

            while len(queue) > 0:
                source = queue.popleft()

                if solution == 2 and all(node in shelters for node in source):
                    goal = seen[source]
                    break

                for dir in DIR:
                    neighbor = tuple(
                        (node[0] + dir[0], node[1] + dir[1]) if graph[node[0] + dir[0]][node[1] + dir[1]] != '#' else node
                        for node in source
                    )

                    if neighbor not in seen:
                        seen[neighbor] = seen[source] + 1
                        queue.append(neighbor)

            if solution == 1:
                product *= sum(seen[(shelter,)] for shelter in shelters)
            else:
                product *= goal

        print(product)

    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def optimized_solution(file):
    start = time.perf_counter()
    DIR = [(0, -1), (0, 1), (-1, 0), (1, 0)]
    graphs = [block.splitlines() for block in open(file).read().strip().split('\n\n')]

    def bfs(graph, sources):
        dist = {source: 0 for source in sources}
        queue = deque(sources)

        while queue:
            row, col = queue.popleft()

            for d_row, d_col in DIR:
                neighbor = (row + d_row, col + d_col)

                if graph[neighbor[0]][neighbor[1]] != '#' and neighbor not in dist:
                    dist[neighbor] = dist[(row, col)] + 1
                    queue.append(neighbor)

        return dist

    def a_star(graph, robots, to_shelter):
        start_node = tuple(robots)
        cost = {start_node: 0}
        heap = [(max(to_shelter[robot] for robot in start_node), 0, start_node)]

        while heap:
            _, moves, node = heapq.heappop(heap)

            if moves > cost[node]:
                continue

            if all(to_shelter[robot] == 0 for robot in node):
                return moves

            for d_row, d_col in DIR:
                neighbor = tuple(
                    (row + d_row, col + d_col) if graph[row + d_row][col + d_col] != '#' else (row, col)
                    for row, col in node
                )

                if moves + 1 < cost.get(neighbor, float('inf')):
                    cost[neighbor] = moves + 1
                    estimate = moves + 1 + max(to_shelter[robot] for robot in neighbor)
                    heapq.heappush(heap, (estimate, moves + 1, neighbor))

        return None

    part_1, part_2 = 1, 1

    for graph in graphs:
        robots = [(row, col) for row, line in enumerate(graph) for col, value in enumerate(line) if value == '@']
        shelters = [(row, col) for row, line in enumerate(graph) for col, value in enumerate(line) if value == 'S']

        from_robots = bfs(graph, robots)
        part_1 *= sum(from_robots[shelter] for shelter in shelters)

        to_shelter = bfs(graph, shelters)
        part_2 *= a_star(graph, robots, to_shelter)

    print(part_1)
    print(part_2)
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def reddit_solution(file):
    start = time.perf_counter()
    ans1 = ans2 = 1; W = 1000

    for R in open(file).read().split('\n\n'):
        maze = {x+y*W:c for x,r in enumerate(R.splitlines())
                        for y,c in enumerate(r) if c != '#'}
        moves = {p:[p+d if p+d in maze else p
                        for d in (-1,1,-W,W)] for p in maze}
        todo =  list(p for p in maze if maze[p] == 'S')
        bots = tuple(p for p in maze if maze[p] == '@')
        dist = {p: 0 for p in todo}

        for u in todo:
            for v in moves[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    todo.append(v)

        ans1 *= sum(dist[p] for p in bots)

        h = lambda bots: max(dist[b] for b in bots)
        f = h(bots)
        seen = set()
        todo = [[] for _ in range(1000)]
        todo[f] = [bots]

        while h(bots):
            while not todo[f]: f += 1

            bots = todo[f].pop()

            if bots in seen: continue
            seen.add(bots)

            g = f - h(bots) + 1

            for next in zip(*(moves[b] for b in bots)):
                if next not in seen:
                    todo[g + h(next)].append(next)

        ans2 *= f

    print(ans1)
    print(ans2)
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else ''
    #my_solution(file)  # BFS takes too long
    #print('')
    optimized_solution(file)    # Claude wrote an A* solution
    print('')
    reddit_solution(file)