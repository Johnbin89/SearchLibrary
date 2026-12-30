"""
Carry a cargo from the start point to the goal point of a delivery map.

The map is an array of strings, one string per row:

    "W" is water (closed cell, the search can not move there)
    "B" is a box
    "E" is the goal point
    "S" is the start point
    "." is an empty cell

The allowed actions are:

    "U" -- Up (north)
    "D" -- Down (south)
    "L" -- Left (west)
    "R" -- Right (east)
    "B" -- Load or unload the cargo in (out) a box

"B" is allowed only on a box cell. The boxes are linked: cargo put into one box
can be taken out of any box.

The cost of each action is in minutes:

    move with the cargo: 2
    move without the cargo: 1
    load or unload: 1

Usage: python delivery.py [output.png]

The .png output is optional and needs pillow: pip install -r requirements.txt
"""

import sys

WATER = "W"
BOX = "B"
GOAL = "E"
START = "S"
EMPTY = "."

DELIVERY_MAP_1 = [
    "S...",
    "....",
    "B.WB",
    "..WE",
]

DELIVERY_MAP_2 = [
    "S...",
    "....",
    "B..B",
    "..WE",
]


class DeliveryMap:
    """
    A delivery map. A state is (position, loaded):

        position: the current (row, col)
        loaded: True while the cargo is carried, False while it is in the boxes

    The search starts on the start point and ends on the goal point, both loaded.
    """

    def __init__(self, rows):
        if not rows:
            raise ValueError("map is empty")
        self.rows = list(rows)
        self.height = len(self.rows)
        self.width = len(self.rows[0])

        starts, goals = [], []
        self.water = set()
        self.boxes = set()
        for i, row in enumerate(self.rows):
            if len(row) != self.width:
                raise ValueError(f"row {i} has length {len(row)}, expected {self.width}")
            for j, cell in enumerate(row):
                if cell == WATER:
                    self.water.add((i, j))
                elif cell == BOX:
                    self.boxes.add((i, j))
                elif cell == START:
                    starts.append((i, j))
                elif cell == GOAL:
                    goals.append((i, j))
                elif cell != EMPTY:
                    raise ValueError(f"unknown cell {cell!r} at row {i}, col {j}")

        if len(starts) != 1:
            raise ValueError("map must have exactly one start point (S)")
        if len(goals) != 1:
            raise ValueError("map must have exactly one goal point (E)")
        self.start = (starts[0], True)
        self.goal = (goals[0], True)

        self.solution = None
        self.explored = set()

    def neighbors(self, state):
        """Return the (action, state) pairs reachable in one action."""
        position, loaded = state
        row, col = position
        candidates = [
            ("U", (row - 1, col)),
            ("D", (row + 1, col)),
            ("L", (row, col - 1)),
            ("R", (row, col + 1)),
        ]
        result = [
            (action, ((r, c), loaded))
            for action, (r, c) in candidates
            if 0 <= r < self.height and 0 <= c < self.width and (r, c) not in self.water
        ]
        if position in self.boxes:
            result.append(("B", (position, not loaded)))
        return result

    def path_cost(self, a, b):
        """Return the minutes needed to go from state a to its neighbor state b."""
        position_a, loaded = a
        position_b, _ = b
        if position_a == position_b:
            return 1  # load or unload
        return 2 if loaded else 1

    def heuristic(self, state, goal):
        """
        Estimate the minutes left: the Manhattan distance to the goal.
        It counts 1 minute per cell, the cheapest move, so it never overestimates.
        """
        (row, col), _ = state
        (goal_row, goal_col), _ = goal
        return abs(row - goal_row) + abs(col - goal_col)

    def path_cells(self):
        """Return the set of cells the solution visits."""
        return {position for position, _ in self.solution[1]} if self.solution else set()

    def print(self):
        """Print the map. "*" marks the solution path, boxes on the path stay "B"."""
        path = self.path_cells()
        print()
        for i, row in enumerate(self.rows):
            print("".join("*" if cell == EMPTY and (i, j) in path else cell for j, cell in enumerate(row)))
        print()

    def output_image(self, filename, show_explored=False):
        from PIL import Image, ImageDraw

        cell_size = 50
        cell_border = 2
        colors = {
            WATER: (52, 120, 200),
            BOX: (160, 110, 60),
            START: (255, 0, 0),
            GOAL: (0, 171, 28),
            EMPTY: (237, 240, 252),
        }
        path = self.path_cells()
        explored = {position for position, _ in self.explored}

        img = Image.new("RGB", (self.width * cell_size, self.height * cell_size), "black")
        draw = ImageDraw.Draw(img)
        for i, row in enumerate(self.rows):
            for j, cell in enumerate(row):
                fill = colors[cell]
                if cell == EMPTY and (i, j) in path:
                    fill = (220, 235, 113)
                elif cell == EMPTY and show_explored and (i, j) in explored:
                    fill = (212, 97, 85)
                draw.rectangle(
                    [
                        (j * cell_size + cell_border, i * cell_size + cell_border),
                        (
                            (j + 1) * cell_size - cell_border,
                            (i + 1) * cell_size - cell_border,
                        ),
                    ],
                    fill=fill,
                )
        img.save(filename)


def main():
    if len(sys.argv) not in (1, 2):
        sys.exit("Usage: python delivery.py [output.png]")

    from libsearch import iterative_deepening_a_star
    # from libsearch import a_star  # alternative search algorithm

    m = DeliveryMap(DELIVERY_MAP_2)
    print("Map:")
    m.print()
    print(f"Boxes: {sorted(m.boxes)}")

    result = iterative_deepening_a_star(
        actions=m.neighbors,
        start=m.start,
        goal=m.goal,
        heuristic=m.heuristic,
        path_cost=m.path_cost,
        show_explored=True,
        show_cost=True,
    )
    if result is None:
        sys.exit("No way to carry the cargo from S to E")

    m.solution, m.explored, minutes = result
    print(f"Actions: {''.join(m.solution[0])}")
    print(f"States: {m.solution[1][1:]}")
    print(f"Steps: {len(m.solution[0])}")
    print(f"Minutes: {minutes}")
    print(f"States explored: {len(m.explored)}")
    m.print()

    if len(sys.argv) == 2:
        m.output_image(sys.argv[1], show_explored=True)


if __name__ == "__main__":
    main()
