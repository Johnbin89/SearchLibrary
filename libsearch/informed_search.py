from .data_structures import HeuristicNode, ModPriorityQueue, StackFrontier


def a_star(
    *,
    actions,
    start,
    goal,
    heuristic,
    path_cost=None,
    show_explored=False,
    count_states=False,
    show_revisited=False,
    show_frontier_rate=False,
    show_cost=False,
):
    """
    path_cost: optional function path_cost(a, b) that returns the cost of moving from state a to its child state b.
    If it is not given, every move costs 1. The heuristic must use the same unit as path_cost.
    show_explored: if True it will return the explored(closed) set too.
    count_states: if True it will return the number of explored states. num_explored
    show_revisited: if True it will return the states reached again after being closed.
    show_frontier_rate: if True it will return the frontier size at each iteration.
    show_cost: if True it will return the total cost of the solution.

    Returns solution alone, or a tuple of solution followed by whichever
    extras were requested, always in the order above.
    """

    frate = []
    num_explored = 0
    start = HeuristicNode(state=start, parent=None, action=None)

    frontier = ModPriorityQueue()
    costs = {}
    frontier.add_task(start, start.total_cost)
    costs[start] = start.total_cost

    explored = set()
    revisited = []
    print("A Star:")
    while True:
        if frontier.empty():
            return None
        frate.append(frontier.len())
        node = frontier.pop_task()
        # the frontier can hold several nodes for a state, the first one out has the lowest priority value
        if node.state in explored:
            continue
        # print(node)
        num_explored += 1
        explored.add(node.state)

        if node.state == goal:
            solution = node.path()
            extras = []
            if count_states:
                extras.append(num_explored)
            if show_explored:
                extras.append(explored)
            if show_revisited:
                extras.append(revisited)
            if show_frontier_rate:
                extras.append(frate)
            if show_cost:
                extras.append(node.cost_from_start)
            return (solution, *extras) if extras else solution
        print("node state: {} , goal: {}".format(node.state, goal))
        print("Node cost: {}".format(node.total_cost))

        for action, state in actions(node.state):
            if state in explored:
                revisited.append(state)
                continue
            step_cost = path_cost(node.state, state) if path_cost else 1
            child = HeuristicNode(
                state=state, parent=node, action=action, step_cost=step_cost, estimated_cost=heuristic(state, goal)
            )
            if child not in costs or child.total_cost < costs[child]:
                if child in costs:
                    frontier.remove_task(child)
                costs[child] = child.total_cost
                frontier.add_task(child, child.total_cost)


def best_first_search(
    *,
    actions,
    start,
    goal,
    heuristic,
    path_cost=None,
    show_explored=False,
    count_states=False,
    show_revisited=False,
    show_frontier_rate=False,
    show_cost=False,
):
    """
    path_cost: optional function path_cost(a, b) that returns the cost of moving from state a to its child state b.
    If it is not given, every move costs 1. It sets the cost that show_cost returns. It does not change the search,
    which is guided only by the heuristic.
    show_explored: if True it will return the explored(closed) set too.
    count_states: if True it will return the number of explored states. num_explored
    show_revisited: if True it will return the states reached again after being closed.
    show_frontier_rate: if True it will return the frontier size at each iteration.
    show_cost: if True it will return the total cost of the solution.

    Returns solution alone, or a tuple of solution followed by whichever
    extras were requested, always in the order above.
    """

    frate = []
    num_explored = 0
    start = HeuristicNode(state=start, parent=None, action=None)

    frontier = ModPriorityQueue()
    costs = {}
    frontier.add_task(start, start.estimated_cost)
    costs[start] = start.estimated_cost

    explored = set()
    revisited = []
    print("Best First Search:")
    while True:
        if frontier.empty():
            return None
        frate.append(frontier.len())
        node = frontier.pop_task()
        # the frontier can hold several nodes for a state, the first one out has the lowest priority value
        if node.state in explored:
            continue
        # print(node)
        num_explored += 1
        explored.add(node.state)

        if node.state == goal:
            solution = node.path()
            extras = []
            if count_states:
                extras.append(num_explored)
            if show_explored:
                extras.append(explored)
            if show_revisited:
                extras.append(revisited)
            if show_frontier_rate:
                extras.append(frate)
            if show_cost:
                extras.append(node.cost_from_start)
            return (solution, *extras) if extras else solution
        print("node state: {} , goal: {}".format(node.state, goal))
        print("Node cost: {}".format(node.estimated_cost))

        for action, state in actions(node.state):
            if state in explored:
                revisited.append(state)
                continue
            step_cost = path_cost(node.state, state) if path_cost else 1
            child = HeuristicNode(
                state=state, parent=node, action=action, step_cost=step_cost, estimated_cost=heuristic(state, goal)
            )
            # print("Child cost: {}".format(child.estimated_cost))
            if child not in costs or child.estimated_cost < costs[child]:
                if child in costs:
                    frontier.remove_task(child)
                costs[child] = child.estimated_cost
                frontier.add_task(child, child.estimated_cost)


def id_depth_first_search(
    *,
    actions,
    start,
    goal,
    heuristic,
    depth,
    path_cost=None,
    show_explored=False,
    show_frontier_rate=False,
    show_cost=False,
):
    """
    This dfs implementation is used only for iterative deepening a* below.
    Returns a tuple (solution, next_limit):
    - when the goal is found within the limit: the solution with the requested extras, and None
    - when it is not: None, and the limit for the next search. The limit is None too when there is nothing left to search.

    depth: the cost limit. States with a greater total cost are not expanded.
    The other arguments are described in iterative_deepening_a_star.
    """

    frate = []

    start = HeuristicNode(state=start, parent=None, action=None, estimated_cost=heuristic(start, goal))

    frontier = StackFrontier()
    frontier.add(start)
    # the lowest cost from start found so far for each state, a state is searched again only if a cheaper path reaches it
    best_costs = {start.state: start.cost_from_start}
    next_limit = None
    explored = set()
    print("dfs in informed")
    while not frontier.empty():
        frate.append(frontier.len())
        node = frontier.remove()

        # a cheaper path to this state was found while the node was in the frontier
        if node.cost_from_start > best_costs[node.state]:
            continue

        # over the limit: the next limit is the minimum of the costs greater than the current one
        if node.total_cost > depth:
            explored.add(node.state)
            if next_limit is None or node.total_cost < next_limit:
                next_limit = node.total_cost
            continue

        if node.state == goal:
            solution = node.path()
            extras = []
            if show_explored:
                extras.append(explored)
            if show_frontier_rate:
                extras.append(frate)
            if show_cost:
                extras.append(node.cost_from_start)
            return ((solution, *extras) if extras else solution), None

        explored.add(node.state)
        for action, state in actions(node.state):
            step_cost = path_cost(node.state, state) if path_cost else 1
            cost = node.cost_from_start + step_cost
            if state not in best_costs or cost < best_costs[state]:
                best_costs[state] = cost
                child = HeuristicNode(
                    state=state, parent=node, action=action, step_cost=step_cost, estimated_cost=heuristic(state, goal)
                )
                frontier.add(child)

    return None, next_limit


def iterative_deepening_a_star(
    *, actions, start, goal, heuristic, path_cost=None, show_explored=False, show_frontier_rate=False, show_cost=False
):
    """
    path_cost: optional function path_cost(a, b) that returns the cost of moving from state a to its child state b.
    If it is not given, every move costs 1. The heuristic must use the same unit as path_cost.
    show_explored: if True it will return the explored(closed) set too.
    show_frontier_rate: if True it will return the frontier size at each iteration
    of the cost-limited search that found the solution.
    show_cost: if True it will return the total cost of the solution.

    Returns solution alone, or a tuple of solution followed by whichever
    extras were requested, always in the order above. Returns None if there is no solution.
    """

    depth = heuristic(start, goal)
    print("Iterative Deepening with A Star:")
    while True:
        solution, next_limit = id_depth_first_search(
            actions=actions,
            start=start,
            goal=goal,
            heuristic=heuristic,
            depth=depth,
            path_cost=path_cost,
            show_explored=show_explored,
            show_frontier_rate=show_frontier_rate,
            show_cost=show_cost,
        )
        if solution is not None or next_limit is None:
            return solution
        depth = next_limit
        print("Depth id: {}".format(depth))
