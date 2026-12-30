myGraph = {'A': {'B':8, 'C':5, 'D':10, 'E':8},
        'B': {'A':8, 'C':7, 'D':6, 'E':6},
        'C': {'A':5, 'B':7, 'D':9, 'E':3},
        'D': {'A':10, 'B':6, 'C':9, 'E':4},
        'E': {'A':8, 'B':6, 'C':3, 'D':4}}

class Graph():

    def __init__(self, graph_dict=None):
        self.graph_dict = graph_dict or {}
    

    def path_cost(self, a, b):
        children = self.graph_dict.get(a)
        return children.get(b)
    #print(path_cost('A', 'E')) #should return 8


    def neighbors(self, node):
        """
        returns a list with elements pairs of actions and children of the node.
        ex. [('D-A', 'A'), ('D-B', 'B'), ('D-C', 'C'), ('D-E', 'E')]
        ex. The action D-A thus moving from D to A resulted to state 'A'
        """
        children = self.graph_dict.get(node) #returns the dict in the value of key: node
        result = []
        for child in children:
            result.append((node + '-' + child, child)) 
        return result
    #print(neighbors('D')) #returns list: [('D-A', 'A'), ('D-B', 'B'), ('D-C', 'C'), ('D-E', 'E')]

    def fullneighbors(self, action, state):
        """
        generation actions-states for Full Weighted Graphs ex. TSP: Traveling Salesman Problem
        ex. The state 'A' from action 'D-A' will generate children (tuples represent action that led to state (action, state) ):
            [('D-A-B', 'B'), ('D-A-C', 'C'), ('D-A-E', 'E')]
        ex2. The state 'D' from action 'A-B-C-E-D' will generate only one child - return to initial state:
             [('A-B-C-E-D-A', 'A')]
        """
        vertices = list(self.graph_dict)
        children = self.graph_dict.get(state)
        if action:
            #print("action")
            previous_visited = action.split('-')
            if len(previous_visited) == len(vertices): #if prior actions contains all state, thus visited once.
                previous_visited = previous_visited[1:] #remove first(source) to allow the generation of child to return on it
            #print("previous: {}".format(previous_visited))
            result = []
            for child in children:
                if child not in previous_visited:
                    result.append((action + '-' + child, child))
            return result
        else:
            result = []
            for child in children:
                result.append((state + '-' + child, child)) 
            return result


g = Graph(myGraph)
#print(g.path_cost('A', 'E')) #should return 8
#print(g.neighbors('D')) #returns list: ['A', 'B', 'C', 'E']
#print(g.fullneighbors('D-A','A')) # returns list: [('D-A-B', 'B'), ('D-A-C', 'C'), ('D-A-E', 'E')]
#print(g.fullneighbors('A-B-C-E-D','D')) # returns list [('A-B-C-E-D-A', 'A')]
#print(g.fullneighbors('A-B', 'B'))

from libsearch import branch_and_bound
def test_bb():
    actions, states = branch_and_bound(actions=g.fullneighbors, start='A', goal='A', path_cost=g.path_cost)
    tour = ['A'] + states
    # a valid tour: visits every city once and returns to the start
    assert tour[-1] == 'A' and sorted(tour[:-1]) == sorted(myGraph)
    # optimal cost; either direction of the cycle (A-B-D-E-C-A or A-C-E-D-B-A) is accepted
    assert sum(g.path_cost(a, b) for a, b in zip(tour, tour[1:])) == 26

def test_a_star_path_cost():
    from libsearch import a_star

    # The direct edge A-C has fewer moves, the way through B costs less.
    g = Graph({'A': {'C': 10, 'B': 2}, 'B': {'C': 3}, 'C': {}})

    def solve(**kwargs):
        return a_star(actions=g.neighbors, start='A', goal='C', heuristic=lambda state, goal: 0, **kwargs)

    assert solve() == (['A-C'], ['C'])
    assert solve(path_cost=g.path_cost) == (['A-B', 'B-C'], ['B', 'C'])
    # show_cost adds the total cost as the last extra
    assert solve(show_cost=True) == ((['A-C'], ['C']), 1)
    assert solve(path_cost=g.path_cost, show_explored=True, show_cost=True) == (
        (['A-B', 'B-C'], ['B', 'C']),
        {'A', 'B'},
        5,
    )


def test_best_first_search_path_cost():
    from libsearch import best_first_search

    # path_cost sets the reported cost, the heuristic alone picks the route.
    g = Graph({'A': {'C': 10, 'B': 2}, 'B': {'C': 3}, 'C': {}})

    def solve(**kwargs):
        return best_first_search(
            actions=g.neighbors,
            start='A',
            goal='C',
            heuristic=lambda state, goal: 0 if state == goal else 1,
            show_cost=True,
            **kwargs,
        )

    assert solve() == ((['A-C'], ['C']), 1)
    assert solve(path_cost=g.path_cost) == ((['A-C'], ['C']), 10)


def test_iterative_deepening_a_star_path_cost():
    from libsearch import iterative_deepening_a_star

    def solve(graph, path_cost=True, **kwargs):
        g = Graph(graph)
        if path_cost:
            kwargs['path_cost'] = g.path_cost
        return iterative_deepening_a_star(
            actions=g.neighbors, start='A', goal='C', heuristic=lambda state, goal: 0, **kwargs
        )

    # a goal over the cost limit is not accepted
    graph = {'A': {'C': 10, 'B': 2}, 'B': {'C': 3}, 'C': {}}
    assert solve(graph, path_cost=False, show_cost=True) == ((['A-C'], ['C']), 1)
    assert solve(graph, show_cost=True) == ((['A-B', 'B-C'], ['B', 'C']), 5)

    # B is reached first with cost 5, then through D with cost 2
    graph = {'A': {'D': 1, 'B': 5}, 'B': {'C': 5}, 'D': {'B': 1}, 'C': {}}
    assert solve(graph, show_cost=True) == ((['A-D', 'D-B', 'B-C'], ['D', 'B', 'C']), 7)

    # costs can be floats
    graph = {'A': {'C': 4.5, 'B': 1.5}, 'B': {'C': 1.25}, 'C': {}}
    assert solve(graph, show_cost=True) == ((['A-B', 'B-C'], ['B', 'C']), 2.75)

    # no route, also when the graph has a cycle
    assert solve({'A': {'B': 1}, 'B': {'A': 1}, 'C': {}}) is None


def test_informed_search_expands_each_state_once():
    from libsearch import a_star, best_first_search

    # in an open grid many paths of equal cost lead to the same state
    size = 5

    def actions(state):
        r, c = state
        cells = [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]
        return [(cell, cell) for cell in cells if 0 <= cell[0] < size and 0 <= cell[1] < size]

    for search in (a_star, best_first_search):
        expanded = []

        def recorded(state):
            expanded.append(state)
            return actions(state)

        result = search(
            actions=recorded, start=(0, 0), goal=(4, 4), heuristic=lambda state, goal: 0, show_explored=True
        )
        assert result is not None
        solution, explored = result
        assert len(expanded) == len(set(expanded))
        assert len(explored) == len(expanded)
        assert solution[1][-1] == (4, 4)


def test_explored_states_are_the_expanded_ones():
    import libsearch

    size = 4
    start, goal = (0, 0), (2, 1)
    expanded = []

    def actions(state):
        expanded.append(state)
        r, c = state
        cells = [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]
        return [(cell, cell) for cell in cells if 0 <= cell[0] < size and 0 <= cell[1] < size]

    def distance(state, goal):
        return abs(state[0] - goal[0]) + abs(state[1] - goal[1])

    for name, kwargs in (
        ('depth_first_search', {}),
        ('breadth_first_search', {}),
        ('best_first_search', {'heuristic': distance}),
        ('a_star', {'heuristic': distance}),
    ):
        expanded.clear()
        result = getattr(libsearch, name)(
            actions=actions, start=start, goal=goal, show_explored=True, **kwargs
        )
        assert result is not None
        _, explored = result
        assert explored == set(expanded), name
        assert len(explored) == len(expanded), name
        assert goal not in explored, name

    # only the last pass is reported, it starts at the last expansion of the start state
    for name, kwargs in (('iterative_deepening', {}), ('iterative_deepening_a_star', {'heuristic': distance})):
        expanded.clear()
        result = getattr(libsearch, name)(actions=actions, start=start, goal=goal, show_explored=True, **kwargs)
        assert result is not None
        last_pass = expanded[len(expanded) - 1 - expanded[::-1].index(start):]
        assert result[1] == set(last_pass), name


def test_branch_and_bound_explored():
    expanded = []

    def actions(action, state):
        expanded.append((action, state))
        return g.fullneighbors(action, state)

    _, explored = branch_and_bound(actions=actions, start='A', goal='A', path_cost=g.path_cost, show_explored=True)
    assert explored == set(expanded)
    assert len(explored) == len(expanded) == 61
