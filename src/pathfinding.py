"""
Project 3 — pathfinding agent.

The grid uses 0 for a free cell and 1 for an obstacle. Movement is 4-connected
(east, south, west, north). BFS and A* both find a shortest path. A* is guided
by Manhattan distance, which is admissible on this grid, so it stays optimal
while usually expanding fewer nodes. DFS finds a path but does not guarantee
the shortest one.
"""

from __future__ import annotations

import heapq
import random
import time
from collections import deque
from dataclasses import dataclass, field

NEIGHBORS = ((0, 1), (1, 0), (0, -1), (-1, 0))


@dataclass
class Grid:
    cells: list[list[int]]
    start: tuple[int, int]
    goal: tuple[int, int]

    @property
    def rows(self) -> int:
        return len(self.cells)

    @property
    def cols(self) -> int:
        return len(self.cells[0])

    def passable(self, cell: tuple[int, int]) -> bool:
        row, col = cell
        return 0 <= row < self.rows and 0 <= col < self.cols and self.cells[row][col] == 0

    def neighbors(self, cell: tuple[int, int]) -> list[tuple[int, int]]:
        row, col = cell
        found = []
        for d_row, d_col in NEIGHBORS:
            nxt = (row + d_row, col + d_col)
            if self.passable(nxt):
                found.append(nxt)
        return found


@dataclass
class SearchResult:
    algorithm: str
    found: bool
    path: list[tuple[int, int]] = field(default_factory=list)
    explored: list[tuple[int, int]] = field(default_factory=list)
    elapsed_seconds: float = 0.0

    @property
    def nodes_explored(self) -> int:
        return len(self.explored)

    @property
    def steps(self) -> int:
        return max(0, len(self.path) - 1)

    def path_text(self) -> str:
        if not self.found:
            return "[]"
        return "[" + ", ".join(f"({row},{col})" for row, col in self.path) + "]"


def manhattan(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _reconstruct(parent: dict[tuple[int, int], tuple[int, int] | None], goal: tuple[int, int]) -> list[tuple[int, int]]:
    path = []
    node: tuple[int, int] | None = goal
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return path


def _finish(algorithm: str, found: bool, path: list[tuple[int, int]], explored: list[tuple[int, int]], started: float) -> SearchResult:
    return SearchResult(
        algorithm=algorithm,
        found=found,
        path=path,
        explored=explored,
        elapsed_seconds=time.perf_counter() - started,
    )


def bfs(grid: Grid) -> SearchResult:
    started = time.perf_counter()
    queue = deque([grid.start])
    parent: dict[tuple[int, int], tuple[int, int] | None] = {grid.start: None}
    explored: list[tuple[int, int]] = []
    while queue:
        node = queue.popleft()
        explored.append(node)
        if node == grid.goal:
            return _finish("BFS", True, _reconstruct(parent, node), explored, started)
        for nxt in grid.neighbors(node):
            if nxt not in parent:
                parent[nxt] = node
                queue.append(nxt)
    return _finish("BFS", False, [], explored, started)


def dfs(grid: Grid) -> SearchResult:
    started = time.perf_counter()
    stack = [grid.start]
    parent: dict[tuple[int, int], tuple[int, int] | None] = {grid.start: None}
    explored: list[tuple[int, int]] = []
    while stack:
        node = stack.pop()
        explored.append(node)
        if node == grid.goal:
            return _finish("DFS", True, _reconstruct(parent, node), explored, started)
        for nxt in reversed(grid.neighbors(node)):
            if nxt not in parent:
                parent[nxt] = node
                stack.append(nxt)
    return _finish("DFS", False, [], explored, started)


def astar(grid: Grid) -> SearchResult:
    started = time.perf_counter()
    counter = 0
    open_heap: list[tuple[int, int, int, tuple[int, int]]] = []
    heapq.heappush(open_heap, (manhattan(grid.start, grid.goal), counter, 0, grid.start))
    parent: dict[tuple[int, int], tuple[int, int] | None] = {grid.start: None}
    best_cost = {grid.start: 0}
    explored: list[tuple[int, int]] = []
    closed: set[tuple[int, int]] = set()
    while open_heap:
        _, _, cost, node = heapq.heappop(open_heap)
        if node in closed:
            continue
        if cost != best_cost.get(node):
            continue
        closed.add(node)
        explored.append(node)
        if node == grid.goal:
            return _finish("A*", True, _reconstruct(parent, node), explored, started)
        for nxt in grid.neighbors(node):
            tentative = cost + 1
            if tentative < best_cost.get(nxt, 10**9):
                best_cost[nxt] = tentative
                parent[nxt] = node
                counter += 1
                heapq.heappush(
                    open_heap,
                    (tentative + manhattan(nxt, grid.goal), counter, tentative, nxt),
                )
    return _finish("A*", False, [], explored, started)


ALGORITHMS = {"BFS": bfs, "DFS": dfs, "A*": astar}


def path_is_valid(grid: Grid, path: list[tuple[int, int]]) -> bool:
    if not path or path[0] != grid.start or path[-1] != grid.goal:
        return False
    for cell in path:
        if not grid.passable(cell) and cell not in (grid.start, grid.goal):
            return False
        if grid.cells[cell[0]][cell[1]] == 1:
            return False
    for left, right in zip(path, path[1:]):
        if manhattan(left, right) != 1:
            return False
    return True


def render(grid: Grid, path: list[tuple[int, int]] | None = None) -> str:
    on_path = set(path or [])
    lines = []
    for row in range(grid.rows):
        symbols = []
        for col in range(grid.cols):
            cell = (row, col)
            if cell == grid.start:
                symbols.append("S")
            elif cell == grid.goal:
                symbols.append("G")
            elif grid.cells[row][col] == 1:
                symbols.append("#")
            elif cell in on_path:
                symbols.append("*")
            else:
                symbols.append(".")
        lines.append(" ".join(symbols))
    return "\n".join(lines)


def sample_grid() -> Grid:
    """Small grid in the style of the course brief. S is (0,0) and G is (2,4)."""
    return Grid(
        [
            [0, 0, 0, 1, 0],
            [1, 0, 0, 0, 0],
            [0, 1, 0, 0, 0],
        ],
        (0, 0),
        (2, 4),
    )


def random_grid(rows: int, cols: int, obstacle_prob: float, seed: int) -> Grid:
    rng = random.Random(seed)
    start = (0, 0)
    goal = (rows - 1, cols - 1)
    cells = [[1 if rng.random() < obstacle_prob else 0 for _ in range(cols)] for _ in range(rows)]
    cells[start[0]][start[1]] = 0
    cells[goal[0]][goal[1]] = 0
    return Grid(cells, start, goal)


def solvable_random_grid(rows: int = 20, cols: int = 20, obstacle_prob: float = 0.28) -> Grid:
    for seed in range(1, 200):
        grid = random_grid(rows, cols, obstacle_prob, seed)
        if bfs(grid).found:
            return grid
    raise RuntimeError("Could not build a solvable random grid.")


def average_time(algorithm, grid: Grid, repeats: int = 40) -> tuple[SearchResult, float]:
    result = algorithm(grid)
    started = time.perf_counter()
    for _ in range(repeats):
        result = algorithm(grid)
    elapsed = (time.perf_counter() - started) / repeats
    result.elapsed_seconds = elapsed
    return result, elapsed


def compare(grid: Grid, repeats: int = 40) -> list[SearchResult]:
    results = []
    for algorithm in (bfs, dfs, astar):
        result, _ = average_time(algorithm, grid, repeats=repeats)
        results.append(result)
    return results


def format_comparison(title: str, grid: Grid, results: list[SearchResult]) -> str:
    lines = [
        title,
        render(grid, next(result.path for result in results if result.algorithm == "A*")),
        "",
        f"{'Algorithm':<12}{'Found':<8}{'Steps':<8}{'Nodes':<10}{'Avg time (ms)':<16}Path",
    ]
    for result in results:
        lines.append(
            f"{result.algorithm:<12}{str(result.found):<8}{result.steps:<8}{result.nodes_explored:<10}"
            f"{result.elapsed_seconds * 1000:<16.4f}{result.path_text()}"
        )
    return "\n".join(lines)


def save_figures(sample: Grid, sample_results: list[SearchResult], large: Grid, large_results: list[SearchResult], output_dir) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap

    output_dir.mkdir(parents=True, exist_ok=True)
    colors = ListedColormap(["#f7f4ec", "#2b2b2b", "#f3d36b", "#2f6fed", "#1f8a3b", "#c5362b"])

    def paint(grid: Grid, result: SearchResult):
        image = [[0 for _ in range(grid.cols)] for _ in range(grid.rows)]
        for row, col in result.explored:
            image[row][col] = 2
        for row, col in result.path:
            image[row][col] = 3
        for row in range(grid.rows):
            for col in range(grid.cols):
                if grid.cells[row][col] == 1:
                    image[row][col] = 1
        image[grid.start[0]][grid.start[1]] = 4
        image[grid.goal[0]][grid.goal[1]] = 5
        return image

    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
    for ax, result in zip(axes, sample_results):
        ax.imshow(paint(sample, result), cmap=colors, vmin=0, vmax=5)
        ax.set_title(f"{result.algorithm}: {result.steps} steps, {result.nodes_explored} nodes")
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(output_dir / "project3_sample_paths.png", dpi=140)
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    for ax, result in zip(axes, large_results):
        ax.imshow(paint(large, result), cmap=colors, vmin=0, vmax=5)
        ax.set_title(f"{result.algorithm}: {result.steps} steps, {result.nodes_explored} nodes")
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(output_dir / "project3_large_paths.png", dpi=140)
    plt.close(fig)

    labels = [result.algorithm for result in large_results]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    axes[0].bar(labels, [result.nodes_explored for result in large_results], color=["#4c78a8", "#f58518", "#54a24b"])
    axes[0].set_title("Nodes explored on the 20x20 grid")
    axes[0].set_ylabel("Nodes")
    axes[1].bar(labels, [result.elapsed_seconds * 1000 for result in large_results], color=["#4c78a8", "#f58518", "#54a24b"])
    axes[1].set_title("Average search time")
    axes[1].set_ylabel("Milliseconds")
    fig.tight_layout()
    fig.savefig(output_dir / "project3_comparison.png", dpi=140)
    plt.close(fig)


def run_demo(output_dir=None) -> str:
    sample = sample_grid()
    sample_results = compare(sample, repeats=50)
    large = solvable_random_grid()
    large_results = compare(large, repeats=30)
    sample_by_name = {result.algorithm: result for result in sample_results}
    large_by_name = {result.algorithm: result for result in large_results}
    text = "\n\n".join(
        [
            format_comparison("Sample grid from the course brief (4-connected moves)", sample, sample_results),
            format_comparison("Larger 20x20 obstacle grid (same three algorithms)", large, large_results),
            "Reading the comparison:",
            "- BFS expands layer by layer, so its path length is optimal.",
            "- A* ranks cells by steps so far plus Manhattan distance. That heuristic never overestimates a 4-connected step, so A* is also optimal.",
            (
                f"- On the sample grid, BFS and A* both take {sample_by_name['BFS'].steps} steps "
                f"and expand {sample_by_name['BFS'].nodes_explored} and {sample_by_name['A*'].nodes_explored} nodes. "
                f"DFS also takes {sample_by_name['DFS'].steps} steps there, after expanding {sample_by_name['DFS'].nodes_explored} nodes."
            ),
            (
                f"- On the 20x20 grid, BFS and A* both take {large_by_name['BFS'].steps} steps. "
                f"A* expands {large_by_name['A*'].nodes_explored} nodes and BFS expands {large_by_name['BFS'].nodes_explored}."
            ),
            (
                f"- DFS takes {large_by_name['DFS'].steps} steps on the 20x20 grid and expands "
                f"{large_by_name['DFS'].nodes_explored} nodes. A smaller node count is not a better path: "
                "DFS stops at the first path it finds, and that path can be longer."
            ),
            "- The brief's sample coordinate list skips cells. This program prints every legal 4-connected step.",
        ]
    )
    if output_dir is not None:
        save_figures(sample, sample_results, large, large_results, output_dir)
    return text + "\n"
