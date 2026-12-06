"""Ghost AI implementing classic arcade targeting and states."""

from typing import Dict, List, Set, Tuple

from ...d2_classes import Direction
from .m2_entities import Mover
from .m1_maze import CARDINAL, Maze


class Ghost(Mover):
    """Autonomous ghost with chase, flee, frightened, and eaten states."""

    PRIORITIES: Dict[str, Tuple[str, str, str, str]] = {
        "blinky": CARDINAL,
        "pinky": (
            Direction.LEFT,
            Direction.UP,
            Direction.RIGHT,
            Direction.DOWN,
        ),
        "inky": (
            Direction.DOWN,
            Direction.RIGHT,
            Direction.UP,
            Direction.LEFT,
        ),
        "clyde": (
            Direction.RIGHT,
            Direction.DOWN,
            Direction.LEFT,
            Direction.UP,
        ),
    }

    def __init__(
        self,
        name: str,
        spawn: Tuple[int, int],
        tile_size: int = 40,
        speed: int = 2,
    ) -> None:
        """Initialize ghost identity, home corner, and state timers."""
        super().__init__(spawn[0], spawn[1], Direction.UP, tile_size, speed)
        self.name: str = name
        self.spawn: Tuple[int, int] = spawn
        self.normal_speed: int = speed
        self.frightened_speed: int = max(1, speed // 2)
        self.is_edible: bool = False
        self.is_eaten: bool = False
        self.is_fleeing: bool = False
        self.frightened_timer: int = 0
        self.respawn_timer: int = 0

    def set_frightened(self, duration_frames: int = 420) -> None:
        """Turn ghost edible, slow down, and reverse direction."""
        if not self.is_eaten:
            self.is_edible = True
            self.frightened_timer = duration_frames
            self.speed = self.frightened_speed
            self.next_direction = Direction.OPPOSITES[self.direction]

    def mark_eaten(self) -> None:
        """Send eaten ghost eyes back to home corner at normal speed."""
        self.is_eaten = True
        self.is_fleeing = False
        self.is_edible = False
        self.frightened_timer = 0
        self.speed = self.normal_speed

    def reset(self) -> None:
        """Reset ghost immediately to its starting corner and chase mode."""
        self.set_pos(self.spawn[0], self.spawn[1])
        self.direction = Direction.UP
        self.next_direction = Direction.UP
        self.is_eaten = False
        self.is_fleeing = False
        self.is_edible = False
        self.frightened_timer = 0
        self.respawn_timer = 0
        self.speed = self.normal_speed

    def _get_target(
        self,
        player_pos: Tuple[int, int],
        player_dir: str,
        blinky_pos: Tuple[int, int],
    ) -> Tuple[int, int]:
        """Compute target tile based on ghost personality and state."""
        if self.is_eaten:
            return self.spawn

        px, py = player_pos
        p_dir: str = (
            player_dir if player_dir != Direction.NONE else Direction.RIGHT
        )
        dx, dy = Direction.VECTORS[p_dir]
        if self.name == "pinky":
            return px + 4 * dx, py + 4 * dy
        if self.name == "inky":
            ax: int = px + 2 * dx
            ay: int = py + 2 * dy
            return 2 * ax - blinky_pos[0], 2 * ay - blinky_pos[1]
        return px, py

    def _choose_direction(
        self,
        maze: Maze,
        gx: int,
        gy: int,
        player_pos: Tuple[int, int],
        player_dir: str,
        blinky_pos: Tuple[int, int],
        player_dist: Dict[Tuple[int, int], int],
        occupied: Set[Tuple[int, int]],
    ) -> None:
        """Pick best open corridor direction using BFS distance maps."""
        fleeing: bool = not self.is_eaten and (
            self.is_edible
            or (self.name == "clyde" and player_dist.get((gx, gy), 999) <= 8)
        )
        just_fled: bool = fleeing and not self.is_fleeing
        self.is_fleeing = fleeing

        forbidden: str = (
            Direction.NONE
            if just_fled
            else Direction.OPPOSITES[self.direction]
        )
        order: Tuple[str, str, str, str] = self.PRIORITIES[self.name]
        valid: List[str] = [
            d for d in order if d != forbidden and maze.can_move(gx, gy, d)
        ]
        if (
            not valid
            and forbidden != Direction.NONE
            and maze.can_move(gx, gy, forbidden)
        ):
            valid = [forbidden]
        if not valid:
            return

        if fleeing or (
            not self.is_eaten and self.name in ("blinky", "clyde")
        ):
            dist_map: Dict[Tuple[int, int], int] = player_dist
        else:
            tx, ty = self._get_target(player_pos, player_dir, blinky_pos)
            dist_map = maze.distance_map(tx, ty)

        best_dir: str = valid[0]
        best_cost: int = 999999
        for d in valid:
            dx, dy = Direction.VECTORS[d]
            npos: Tuple[int, int] = (gx + dx, gy + dy)
            dist: int = dist_map.get(npos, 999999)
            cost: int = -dist if fleeing else dist
            if not self.is_eaten and npos in occupied:
                cost += 3
            if cost < best_cost:
                best_cost = cost
                best_dir = d
        self.next_direction = best_dir

    def update(
        self,
        maze: Maze,
        player_pos: Tuple[int, int],
        player_dir: str,
        blinky_pos: Tuple[int, int],
        player_dist: Dict[Tuple[int, int], int],
        occupied: Set[Tuple[int, int]],
    ) -> None:
        """Update timers, decide turns at tile centers, and move."""
        if self.is_edible:
            self.frightened_timer -= 1
            if self.frightened_timer <= 0:
                self.is_edible = False
                self.speed = self.normal_speed

        if self.respawn_timer > 0:
            self.respawn_timer -= 1
            if self.respawn_timer == 0:
                self.reset()
            return

        gx, gy = self.grid_pos()
        if self.is_near_center():
            if self.is_eaten and (gx, gy) == self.spawn:
                self.set_pos(self.spawn[0], self.spawn[1])
                self.direction = Direction.NONE
                self.next_direction = Direction.NONE
                self.respawn_timer = 360
                return
            self._choose_direction(
                maze,
                gx,
                gy,
                player_pos,
                player_dir,
                blinky_pos,
                player_dist,
                occupied,
            )

        self.advance(maze)
