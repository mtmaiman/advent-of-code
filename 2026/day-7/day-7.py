import sys
import time

from z3 import Real, SolverFor

def my_solution(file):
    start = time.perf_counter()
    nodes = {}

    for line in open(file):
        if line.strip():
            key, *rule = ''.join(char for char in line if not char.islower()).replace('SHOVEL', '?').split()
            nodes.setdefault(key, {'x': None, 'y': None, 'rules': []})['rules'].append(rule)

            for node_id in rule:
                if ',' not in node_id and node_id not in nodes:
                    nodes[node_id] = {'x': None, 'y': None, 'rules': []}

    while not (nodes['?']['x'] is not None and nodes['X']['x'] is not None):
        prev_state = {node_id: (node['x'], node['y']) for node_id, node in nodes.items()}

        for node_id, node in nodes.items():
            rules = node['rules']
                
            for rule in rules:
                if ',' in rule[0]:
                    if len(rule) == 1:   # coordinate
                        node['x'], node['y'] = map(int, rule[0].split(','))
                    elif rule[1] in nodes:   # offset
                        if nodes[rule[1]]['x'] is not None: # finding node
                            node['x'], node['y'] = (nodes[rule[1]][axis] + int(coordinate) for axis, coordinate in zip('xy', rule[0].split(',')))
                        elif node['x'] is not None: # finding offset node
                            nodes[rule[1]]['x'], nodes[rule[1]]['y'] = (node[axis] - int(coordinate) for axis, coordinate in zip('xy', rule[0].split(',')))
                elif rule[0] in nodes and rule[1] in nodes:   # between
                    if nodes[rule[0]]['x'] is not None and nodes[rule[1]]['x'] is not None: # finding midpoint node
                        node['x'] = nodes[rule[0]]['x'] + (nodes[rule[1]]['x'] - nodes[rule[0]]['x']) // 2
                        node['y'] = nodes[rule[0]]['y'] + (nodes[rule[1]]['y'] - nodes[rule[0]]['y']) // 2
                    elif nodes[rule[0]]['x'] is not None and node['x'] is not None: # finding endpoint node rule[1]
                        nodes[rule[1]]['x'] = nodes[rule[0]]['x'] + (node['x'] - nodes[rule[0]]['x']) * 2
                        nodes[rule[1]]['y'] = nodes[rule[0]]['y'] + (node['y'] - nodes[rule[0]]['y']) * 2
                    elif nodes[rule[1]]['x'] is not None and node ['x'] is not None:    # finding endpoint node rule[0]
                        nodes[rule[0]]['x'] = nodes[rule[1]]['x'] + (node['x'] - nodes[rule[1]]['x']) * 2
                        nodes[rule[0]]['y'] = nodes[rule[1]]['y'] + (node['y'] - nodes[rule[1]]['y']) * 2
                    elif node['x'] is not None:   # finding a node with two missing points but a cross-reference to offset
                        left_node, right_node = rule
                        matched_rule = next(((endpoint_a, endpoint_b, offset_rule) for endpoint_a, endpoint_b in ((left_node, right_node), (right_node, left_node))
                                             for offset_rule in nodes[endpoint_a]['rules']
                                             if len(offset_rule) == 2 and ',' in offset_rule[0] and offset_rule[1] == endpoint_b), None)    # get the matching offset rule with both endpoints from between
                        if matched_rule:
                            endpoint_a, endpoint_b, offset_rule = matched_rule
                            delta_x, delta_y = map(int, offset_rule[0].split(','))
                            nodes[endpoint_a]['x'], nodes[endpoint_a]['y'] = node['x'] + delta_x // 2, node['y'] + delta_y // 2
                            nodes[endpoint_b]['x'], nodes[endpoint_b]['y'] = node['x'] - delta_x // 2, node['y'] - delta_y // 2

        if {node_id: (node['x'], node['y']) for node_id, node in nodes.items()} == prev_state: # nothing happened
            break

    print(f'{nodes["?"]["x"]}, {nodes["?"]["y"]}')
    print(f'{nodes["X"]["x"]}, {nodes["X"]["y"]}')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def solver_solution(file):
    start = time.perf_counter()
    nodes = {}

    for line in open(file):
        if line.strip():
            key, *rule = ''.join(char for char in line if not char.islower()).replace('SHOVEL', '?').split()
            nodes.setdefault(key, {'x': None, 'y': None, 'rules': []})['rules'].append(rule)

            for node_id in rule:
                if ',' not in node_id and node_id not in nodes:
                    nodes[node_id] = {'x': None, 'y': None, 'rules': []}

    X = {node_id: Real(f'{node_id}_x') for node_id in nodes}
    Y = {node_id: Real(f'{node_id}_y') for node_id in nodes}
    S = SolverFor('QF_LRA')

    for node_id, node in nodes.items():
        for rule in node['rules']:
            if ',' in rule[0]:
                delta_x, delta_y = map(int, rule[0].split(','))

                if len(rule) == 1:                                          # at
                    S.add(X[node_id] == delta_x, Y[node_id] == delta_y)
                else:                                                       # offset
                    S.add(X[node_id] == X[rule[1]] + delta_x, Y[node_id] == Y[rule[1]] + delta_y)
            else:                                                           # between
                endpoint_a, endpoint_b = rule
                S.add(2 * X[node_id] == X[endpoint_a] + X[endpoint_b], 2 * Y[node_id] == Y[endpoint_a] + Y[endpoint_b])

    S.check()
    model = S.model()
    print(f'{model[X['?']]}, {model[Y['?']]}')
    print(f'{model[X['X']]}, {model[Y['X']]}')
    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

def reddit_solution(file):
    start = time.perf_counter()
    C, P, Z = lambda s: complex(*eval(s)), {}, 'ZZZZZ'\
    
    for line in [*open(file), 'SHOVEL', 'X']:
        match line.split():
            case a,_,_,c:     E = {a: 1,       Z: C(c)}  # at
            case a,_,c,_,b:   E = {a: 1, b:-1, Z: C(c)}  # from
            case a,_,_,b,_,c: E = {a: 2, b:-1, c:-1}     # between
            case a,:          E = {a:-1}

        while (p := min(E, default=Z)) < Z:
            F = P.setdefault(p, E)
            E = {q: v for q in E | F if q != p and (
                    v := E.get(q, 0) - F.get(q, 0) * E[p] / F[p])}

        if line in ('SHOVEL', 'X'): print(E[Z].real, E[Z].imag)

    print(f'{(time.perf_counter() - start) * 1000:.6f} ms')

if __name__ == '__main__':
    file = sys.argv[1] if len(sys.argv) > 1 else ''
    my_solution(file)
    print('')
    solver_solution(file)
    print('')
    reddit_solution(file)