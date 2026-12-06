"""Maze generation, collectibles storage, and BFS pathfinding."""

from collections import deque
import random
from typing import Deque, Dict, List, Optional, Set, Tuple

from mazegenerator import MazeGenerator

from ...d2_classes import Direction, TileType

CARDINAL: Tuple[str, str, str, str] = (
    Direction.UP,
    Direction.LEFT,
    Direction.DOWN,
    Direction.RIGHT,
)


class Maze:
    """Stores wall bitmasks, pacgums dictionary, spawns, and BFS."""

    def __init__(
        self,
        width: int,
        height: int,
        seed: int,
        max_pacgums: int,
    ) -> None:
        """Generate maze walls, spawn points, and collectible pacgums."""
        self.width: int = width
        self.height: int = height
        gen = MazeGenerator(size=(width, height), seed=seed, perfect=False)
        self.walls: List[List[int]] = gen.maze

        self.player_spawn: Tuple[int, int] = self.find_nearest_open(
            width // 2, height // 2
        )
        corners = (
            (0, 0),
            (width - 1, 0),
            (0, height - 1),
            (width - 1, height - 1),
        )
        self.ghost_spawns: List[Tuple[int, int]] = [
            self.find_nearest_open(cx, cy) for cx, cy in corners
        ]

        self.pacgums: Dict[Tuple[int, int], int] = {}
        self._place_pacgums(max_pacgums, seed)

    @property
    def remaining_pacgums(self) -> int:
        """Return total number of uneaten pacgums and super-pacgums."""
        return len(self.pacgums)

    def _place_pacgums(self, max_pacgums: int, seed: int) -> None:
        """Place regular pacgums in corridors and super-pacgums in corners."""
        corner_set: Set[Tuple[int, int]] = set(self.ghost_spawns)
        excluded: Set[Tuple[int, int]] = corner_set | {self.player_spawn}
        paths: List[Tuple[int, int]] = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if self.walls[y][x] != 15 and (x, y) not in excluded
        ]

        rng = random.Random(seed)
        count: int = min(max_pacgums, len(paths))
        for pos in rng.sample(paths, count):
            self.pacgums[pos] = TileType.PACGUM

        for pos in corner_set:
            if not self.is_wall(pos[0], pos[1]) and pos != self.player_spawn:
                self.pacgums[pos] = TileType.SUPER_PACGUM

    def is_in_bounds(self, x: int, y: int) -> bool:
        """Return True if (x, y) is inside maze boundaries."""
        return 0 <= x < self.width and 0 <= y < self.height

    def is_wall(self, x: int, y: int) -> bool:
        """Return True if (x, y) is out of bounds or a solid wall block."""
        return not self.is_in_bounds(x, y) or self.walls[y][x] == 15

    def can_move(self, x: int, y: int, direction: str) -> bool:
        """Return True if movement from (x, y) in direction is open."""
        if direction == Direction.NONE:
            return True
        if (
            not self.is_in_bounds(x, y)
            or self.walls[y][x] & Direction.WALL_BITS[direction]
        ):
            return False
        dx, dy = Direction.VECTORS[direction]
        return not self.is_wall(x + dx, y + dy)

    def consume_pacgum(self, x: int, y: int) -> Optional[int]:
        """Remove and return pacgum type at (x, y), or None if empty."""
        return self.pacgums.pop((x, y), None)

    def find_nearest_open(self, start_x: int, start_y: int) -> Tuple[int, int]:
        """Find closest non-wall tile starting from (start_x, start_y)."""
        sx: int = max(0, min(self.width - 1, start_x))
        sy: int = max(0, min(self.height - 1, start_y))
        queue: Deque[Tuple[int, int]] = deque([(sx, sy)])
        visited: Set[Tuple[int, int]] = {(sx, sy)}

        while queue:
            cx, cy = queue.popleft()
            if not self.is_wall(cx, cy):
                return cx, cy
            for d in CARDINAL:
                dx, dy = Direction.VECTORS[d]
                nx, ny = cx + dx, cy + dy
                if self.is_in_bounds(nx, ny) and (nx, ny) not in visited:
                    visited.add((nx, ny))
                    queue.append((nx, ny))
        return sx, sy

    def distance_map(
        self, target_x: int, target_y: int
    ) -> Dict[Tuple[int, int], int]:
        """Compute shortest corridor distance from every cell to target."""
        tx, ty = self.find_nearest_open(target_x, target_y)
        queue: Deque[Tuple[int, int]] = deque([(tx, ty)])
        dist: Dict[Tuple[int, int], int] = {(tx, ty): 0}

        while queue:
            cx, cy = queue.popleft()
            next_dist: int = dist[(cx, cy)] + 1
            for d in CARDINAL:
                dx, dy = Direction.VECTORS[d]
                nx, ny = cx + dx, cy + dy
                if (
                    self.is_in_bounds(nx, ny)
                    and (nx, ny) not in dist
                    and self.can_move(nx, ny, Direction.OPPOSITES[d])
                ):
                    dist[(nx, ny)] = next_dist
                    queue.append((nx, ny))
        return dist
