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


from heapq import heappop, heappush


def id_depth_first_search(*, actions, start, goal, heuristic, show_explored=False, show_frontier_rate=False, depth=None):
    """
    This dfs implementation is used only for iterative deepening a* below.
    Returns the solution or the new cost limit to be inserted into next dfs search

    show_explored: if True it will return the explored(closed) set too.
    show_frontier_rate: if True it will return the frontier size at each iteration.
    depth: this is used only when dfs is called in iterative deepening to a certain depth
    """

    # print("Depth: {}".format(depth))

    num_explored = 0
    frate = []

    start = HeuristicNode(state=start, parent=None, action=None)

    frontier = StackFrontier()
    frontier.add(start)
    encountered_costs = []
    explored = set()
    print("dfs in informed")
    while True:
        # when the search with the bound of cost finish without solution, returns the new bound which is the minimum from costs greater than current bound.
        if frontier.empty():
            return heappop(encountered_costs)
        frate.append(frontier.len())
        node = frontier.remove()
        # print('In frontier')
        num_explored += 1

        if node.state == goal:
            solution = node.path()
            # print(solution)
            extras = []
            if show_explored:
                extras.append(explored)
            if show_frontier_rate:
                extras.append(frate)
            return (solution, *extras) if extras else solution

        explored.add(node.state)
        if node.total_cost <= depth:
            for action, state in actions(node.state):
                if not frontier.contains_state(state) and state not in explored:
                    child = HeuristicNode(state=state, parent=node, action=action, estimated_cost=heuristic(state, goal))
                    frontier.add(child)
        else:
            heappush(encountered_costs, node.total_cost)


def iterative_deepening_a_star(*, actions, start, goal, heuristic, show_explored=False, show_frontier_rate=False):
    """
    show_explored: if True it will return the explored(closed) set too.
    show_frontier_rate: if True it will return the frontier size at each iteration
    of the cost-limited search that found the solution.
    """

    root_node = HeuristicNode(state=start, parent=None, action=None)
    depth = root_node.total_cost
    solution = None
    print("Iterative Deepening with A Star:")
    while True:
        solution = id_depth_first_search(
            actions=actions,
            start=start,
            goal=goal,
            depth=depth,
            heuristic=heuristic,
            show_explored=show_explored,
            show_frontier_rate=show_frontier_rate,
        )
        if isinstance(solution, int):
            depth = solution
            print("Depth id: {}".format(depth))
        else:
            break
    # print(solution)
    return solution
