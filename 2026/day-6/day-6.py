import sys
import time

from math import isqrt
from collections import defaultdict

def my_solution(file):
    start = time.perf_counter()
    instructions = [line.strip() for line in open(file)]
    graph = {}

    class Node:
        def __init__(self, value, neighbors = None, x = None, y = None):
            self.value = value
            self.neighbors = neighbors if neighbors is not None else []
            self.x = x if x is not None else -1
            self.y = y if y is not None else -1

        def add_neighbor(self, node):
            self.neighbors.append(node)

        def set_x(self, x):
            self.x = x

        def set_y(self, y):
            self.y = y

        def get_x(self):
            return self.x

        def get_y(self):
            return self.y

        def get_id(self):
            return self.value

        def get_neighbors(self):
            return self.neighbors

        def print_node(self):
            return f'{self.value} ({self.x}, {self.y}) {[neighbor.get_id() for neighbor in self.neighbors]}'

    def get_node(id):
        if id not in graph:
            graph[id] = Node(id)

        return graph[id]

    def bfs_distance(origin):
        distances = {origin: 0}
        step = [origin]

        while step:
            frontier = []

            for node_id in step:
                for neighbor in get_node(node_id).get_neighbors():
                    neighbor_id = neighbor.get_id()

                    if neighbor_id not in distances:
                        distances[neighbor_id] = distances[node_id] + 1
                        frontier.append(neighbor_id)

            step = frontier

        return distances

    def subtract_nodes(node_a, node_b):
        return node_a.get_x() - node_b.get_x(), node_a.get_y() - node_b.get_y()
    
    for instruction in instructions:
        this_id = instruction.split('-')[0]
        this_node = get_node(this_id)
        neighbor_ids = instruction.split('-')[-1].split(',')

        for neighbor_id in neighbor_ids:
            get_node(neighbor_id).add_neighbor(this_node)
            this_node.add_neighbor(get_node(neighbor_id))

    edge_length = isqrt(len(graph))
    corners = [node for node_id, node in graph.items() if len(node.get_neighbors()) == 2]
    corner_a = corners[0]
    delta_a = bfs_distance(corner_a.get_id())
    corner_b = next(corner for corner in corners if delta_a[corner.get_id()] == edge_length - 1)
    delta_b = bfs_distance(corner_b.get_id())

    for node_id, node in graph.items():
        node.set_x((delta_a[node_id] + delta_b[node_id] - (edge_length - 1)) // 2)
        node.set_y((delta_a[node_id] - delta_b[node_id] + (edge_length - 1)) // 2)

    print(next(node for node_id, node in graph.items() if node.get_x() == (edge_length - 1) // 2 and node.get_y() == (edge_length - 1) // 2).print_node())

    absolute_nodes = {
        '1': (47, 30),
        '2': (29, 59),
        '3': (56, 35)
    }
    target_node_id = '2026'
    vector_a, vector_b, vector_c = subtract_nodes(get_node('2'), get_node('1')), subtract_nodes(get_node('3'), get_node('1')), subtract_nodes(get_node(target_node_id), get_node('1'))
    absvector_a, absvector_b = (absolute_nodes['2'][0] - absolute_nodes['1'][0], absolute_nodes['2'][1] - absolute_nodes['1'][1]), (absolute_nodes['3'][0] - absolute_nodes['1'][0], absolute_nodes['3'][1] - absolute_nodes['1'][1])
    determinant = vector_a[0] * vector_b[1] - vector_a[1] * vector_b[0]
    shape_vcvb = vector_c[0] * vector_b[1] - vector_c[1] * vector_b[0]
    shape_vavc = vector_a[0] * vector_c[1] - vector_a[1] * vector_c[0]
    print(f'{target_node_id} ({absolute_nodes['1'][0] + (shape_vcvb * absvector_a[0] + shape_vavc * absvector_b[0]) // determinant}, {absolute_nodes['1'][1] + (shape_vcvb * absvector_a[1] + shape_vavc * absvector_b[1]) // determinant})')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def reddit_solution(file):
    start = time.perf_counter()
    det = lambda u, v: u.real*v.imag - u.imag*v.real
    G = defaultdict(set)

    for line in open(file):
        u, *vs = eval(line.replace('-', ','))
        for v in vs: G[u].add(v); G[v].add(u)

    m = len(G)**0.5 - 1

    def find(s):
        todo, dist = {s}, {}

        for step in range(len(G)):
            dist |= {u: step for u in todo}
            todo = {v for u in todo for v in G[u]} - set(dist)

        return dist

    d = find(next(u for u in G if len(G[u])==2))
    e = find(next(u for u in G if len(G[u])==2 and d[u] == m))
    print(next(u for u in G if d[u] == e[u] == m))

    a, b, c, t = (complex(d[i],e[i]) for i in (1, 2, 3, 2026))
    u, v, w = det(b-t, c-t), det(c-t, a-t), det(a-t, b-t)
    print((u*(47+30j) + v*(29+59j) + w*(56+35j)) / (u+v+w))
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else ''
    my_solution(file)
    print('')
    reddit_solution(file)