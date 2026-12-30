# Changelog

All notable changes to `libsearch` are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.1] - 2026-12-30

### Changed

- An explored state is now a state that was expanded, in every search function.
  Paths and costs do not change.
  - `show_explored` no longer includes the goal on `a_star` and
    `best_first_search`.
  - `show_explored` no longer includes the states over the limit on
    `iterative_deepening` and `iterative_deepening_a_star`.
  - `branch_and_bound` does not change. It continues after it finds a solution,
    so it expands the goal too.

### Removed

- **Breaking.** The `count_states` argument is removed from every search
  function. Use `show_explored=True` and `len(explored)` instead:

  ```python
  solution, explored = a_star(..., show_explored=True)
  num_explored = len(explored)
  ```

  On `depth_first_search`, `breadth_first_search`, `a_star` and
  `best_first_search`, this number is 1 lower than `count_states` in 0.3.0,
  because it does not count the goal. _goal is not expanded_ .

## [0.3.0] - 2026-12-29

### Added

- `a_star`, `best_first_search` and `iterative_deepening_a_star` accept an
  optional `path_cost(a, b)` function for **moves with different costs**. Without
  it, every move costs 1 as before.
  - `a_star` and `iterative_deepening_a_star` use it to find the cheapest path.
  - `best_first_search` uses it only for the total that `show_cost` returns. The
    heuristic alone still picks the path.
- `show_cost` returns the total cost of the solution, on the same three
  functions. It is always the last value returned.

### Changed

- `a_star` and `best_first_search` expand each state only once. The values from
  `count_states`, `show_revisited` and `show_frontier_rate` differ from 0.2.0 on
  some problems.
- `iterative_deepening_a_star` starts with `heuristic(start, goal)` as its first
  cost limit instead of 0, which saves a pass.
- The values from `show_explored` and `show_frontier_rate` on
  `iterative_deepening_a_star` differ from 0.2.0 on some problems, because of the
  path fix listed under Fixed.
- The internal helper `id_depth_first_search` returns `(solution, next_limit)`,
  and its `depth` argument is required.

### Fixed

- `a_star` and `best_first_search` skip a state that is already explored when it
  leaves the frontier. Before, the same state was expanded many times, and
  `a_star` ran out of memory on large open mazes.
- `iterative_deepening_a_star` no longer returns a path that is longer than
  necessary. It accepts the goal only within the cost limit, and it searches a
  state again when a cheaper path reaches it.
- `iterative_deepening_a_star` returns `None` when there is no solution. Before,
  it raised an `IndexError`.
- `iterative_deepening_a_star` works with a heuristic that returns floats.
  Before, it returned the next cost limit instead of a solution.

## [0.2.0] - 2026-10-04

### Changed

- **Breaking** for code importing `libsearch.data_structures` directly. The
  search functions are unaffected.  

  Node classes in `libsearch.data_structures` use dataclasses and inheritance:
  - `Node` is the base class, used by the blind search algorithms. It holds `state`,
    `parent`, `action` and `depth`: the number of steps from the root, and
    provides `path()`.
    - `Node.path()` returns `(actions, states)` from the root, replacing the same code loop reuse in each search function.
    - `Node.depth` is always set, and the `enable_depth` argument is removed.
    - `find_depth` is removed.
  - `CostNode(Node)` adds `cost_from_start`, used by `branch_and_bound`.
  - `HeuristicNode(CostNode)` adds `estimated_cost` and `total_cost`, used by
    the informed searches.
  - `WeightNode` is replaced by `CostNode`. Pass the edge cost as
    `step_cost=` instead of assigning `cost` afterwards.
  - `HeuristicNode.cost` is replaced by `estimated_cost` (h, used by
    `best_first_search`) and `total_cost` (f = `cost_from_start` +
    `estimated_cost`, used by `a_star` and `iterative_deepening_a_star`). The
    `cost=` argument is replaced by `estimated_cost=`.

### Fixed

- `branch_and_bound` no longer re-expands the root after each improved solution.
  The solution's own node is marked explored instead, so with
  `show_explored=True` the set now also contains each tour that improved the
  best cost.

## [0.1.1] - 2026-09-27

### Changed

- `branch_and_bound` changed frontier to LIFO (`StackFrontier`) instead of
  a FIFO (`QueueFrontier`) one. It now reaches a complete solution early, so `best_cost` prunes
  partial paths during the search rather than only discarding complete ones at
  the end. (Now expands the last childs added first)
    - On random 8-city TSP graphs this expands about 7x fewer nodes, keeps
  the frontier at 22 nodes instead of 5,040, and runs in about 12 ms instead of
  2 s.
- `Node.depth` and `HeuristicNode.cost_from_start` are computed from the
  parent's value in O(1) instead of by walking up to the root in O(depth).
  - Building a path of depth d drops from O(d²) to O(d).

## [0.1.0] - 2026-09-26

First release since 0.0.5.post1 in November 2020. It publishes the source
changes that were committed at the time but never released, and adds opt-in
instrumentation for inspecting how a search progressed.

### Changed

- **Breaking.** Every search function now takes keyword-only parameters instead
  of `**kwargs`. `actions`, `start` and `goal` are required, as are `heuristic`
  for the heuristic searches and `path_cost` for `branch_and_bound`.
- **Breaking.** `StackFrontier` and `QueueFrontier` hold the frontier in a
  `collections.deque` rather than a `list`.

### Added

- `show_frontier_rate` returns the size of the frontier at each iteration, for
  studying how the frontier grows during a search. Available on
  `depth_first_search`, `breadth_first_search`, `iterative_deepening`, `a_star`,
  `best_first_search` and `iterative_deepening_a_star`. For the two
  iterative-deepening functions it describes the pass that found the solution,
  not all passes combined. Not available on `branch_and_bound`.
- `show_revisited` returns the states that were reached again after having been
  closed, on `a_star` and `best_first_search`.
- `StackFrontier.len()` and `ModPriorityQueue.len()` report the current frontier
  size.
- `StackFrontier.contents()` prints the action and state of everything currently
  queued.

### Fixed

- `branch_and_bound` builds child nodes as `WeightNode` instead of `Node`.
  Children carry an accumulated path cost, which `Node` does not model.
- `StackFrontier.remove()` pops from a deque instead of rebuilding the list with
  a slice, making each removal O(1) rather than O(n) in the size of the
  frontier.

### Compatibility

Returned arguments are unchanged for every flag combination that existed in
0.0.5.post1. A call with no flags returns the solution alone, `count_states`
appends `num_explored`, `show_explored` appends the closed set, and both
together return a 3-tuple as before.

The values added in this release appear only when their own flag is set. When
several are requested they always arrive in the same order:

```
solution, num_explored, explored, revisited, frate
```

## [0.0.5.post1] - 2020-11-22

Last release of the original series. See the git history for detail.
