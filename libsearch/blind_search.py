from .data_structures import CostNode, Node, QueueFrontier, StackFrontier


def depth_first_search(*, actions, start, goal, show_explored=False, show_frontier_rate=False, depth=None):
    """
    show_explored: if True it will return the set of explored(closed) states: the ones that were expanded.
    show_frontier_rate: if True it will return the frontier size at each iteration.
    depth: this is used only when dfs is called in iterative deepening to a certain depth

    Returns solution alone, or a tuple of solution followed by whichever
    extras were requested, always in the order above.
    """

    # keep track of growth rate of the frontier
    frate = []
    # print("Depth: {}".format(depth))

    start = Node(state=start, parent=None, action=None)

    frontier = StackFrontier()
    frontier.add(start)
    explored = set()
    # with a depth limit, closed also holds the states past the limit, which are not expanded
    closed = explored if depth is None else set()
    print("Depth First Search:")
    while True:
        if frontier.empty():
            return None
        frate.append(frontier.len())
        node = frontier.remove()
        # print('In frontier')

        if node.state == goal:
            solution = node.path()
            # print(solution)
            extras = []
            if show_explored:
                extras.append(explored)
            if show_frontier_rate:
                extras.append(frate)
            return (solution, *extras) if extras else solution

        closed.add(node.state)
        # depth is set only when dfs is called in iterative deepening to a certain depth
        if depth is None or node.depth <= depth:  # or stops when left side is true
            explored.add(node.state)
            for action, state in actions(node.state):
                if not frontier.contains_state(state) and state not in closed:
                    child = Node(state=state, parent=node, action=action)
                    frontier.add(child)


def breadth_first_search(*, actions, start, goal, show_explored=False, show_frontier_rate=False):
    """
    show_explored: if True it will return the set of explored(closed) states: the ones that were expanded.
    show_frontier_rate: if True it will return the frontier size at each iteration.

    Returns solution alone, or a tuple of solution followed by whichever
    extras were requested, always in the order above.
    """
    frate = []
    start = Node(state=start, parent=None, action=None)
    frontier = QueueFrontier()
    frontier.add(start)
    explored = set()
    print("Breadth First Search:")
    while True:
        if frontier.empty():
            return None
        frate.append(frontier.len())
        node = frontier.remove()
        # print('In frontier')

        if node.state == goal:
            solution = node.path()
            extras = []
            if show_explored:
                extras.append(explored)
            if show_frontier_rate:
                extras.append(frate)
            return (solution, *extras) if extras else solution

        explored.add(node.state)

        for action, state in actions(node.state):
            if not frontier.contains_state(state) and state not in explored:
                child = Node(state=state, parent=node, action=action)
                frontier.add(child)


def iterative_deepening(*, actions, start, goal, show_explored=False, show_frontier_rate=False):
    """
    show_explored: if True it will return the set of explored(closed) states: the ones that were expanded.
    show_frontier_rate: if True it will return the frontier size at each iteration
    of the depth-limited search that found the solution.
    """
    print("Iterative deepening:")
    depth = 1
    solution = None
    while solution is None:
        solution = depth_first_search(
            actions=actions,
            start=start,
            goal=goal,
            depth=depth,
            show_explored=show_explored,
            show_frontier_rate=show_frontier_rate,
        )
        depth += 1
    # print(solution)
    return solution


def branch_and_bound(*, actions, start, goal, path_cost, show_explored=False):
    """
    show_explored: if True it will return the set of explored(closed) states: the ones that were expanded.
    """

    start = CostNode(state=start, parent=None, action=None)
    frontier = StackFrontier()
    frontier.add(start)
    explored = set()
    best_cost = float("inf")
    best_solution = None
    print("Branch and Bound:")
    while True:
        if frontier.empty():
            return (best_solution, explored) if show_explored else best_solution

        node = frontier.remove()
        print("Pickedup:", node.action, node.state, node.cost_from_start)
        if node.cost_from_start < best_cost:
            print("found node with less cost")
            if node.state == goal and node.parent:
                print("solution found")
                best_cost = node.cost_from_start
                best_solution = node.path()
                print("best solution: {}".format(best_solution))
                print("best cost: {}".format(best_cost))

            explored.add((node.action, node.state))

            for action, state in actions(node.action, node.state):
                if not frontier.contains_node(action, state) and (action, state) not in explored:
                    child = CostNode(state=state, parent=node, action=action, step_cost=path_cost(node.state, state))
                    print(child.action, child.cost_from_start)
                    frontier.add(child)
