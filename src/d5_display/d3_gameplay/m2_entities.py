"""Base grid movement controller and playable Pac-Man entity."""

from typing import Dict, Optional, Tuple

import pygame

from ...d2_classes import Config, Direction, GameState, TileType
from .m1_maze import Maze


class Mover:
    """Handles smooth pixel movement, turning, and wall alignment."""

    def __init__(
        self,
        x: int,
        y: int,
        direction: str,
        tile_size: int = 40,
        speed: int = 2,
    ) -> None:
        """Initialize grid position, pixel position, and animation."""
        self.x: int = x
        self.y: int = y
        self.direction: str = direction
        self.next_direction: str = direction
        self.tile_size: int = tile_size
        self.speed: int = speed
        self.pixel_x: float = float(x * tile_size)
        self.pixel_y: float = float(y * tile_size)
        self.anim_frame: int = 0
        self.anim_counter: int = 0

    def grid_pos(self) -> Tuple[int, int]:
        """Return nearest grid cell coordinates from pixel position."""
        return (
            int(round(self.pixel_x / self.tile_size)),
            int(round(self.pixel_y / self.tile_size)),
        )

    def set_pos(self, x: int, y: int) -> None:
        """Snap entity directly to tile (x, y)."""
        self.x = x
        self.y = y
        self.pixel_x = float(x * self.tile_size)
        self.pixel_y = float(y * self.tile_size)

    def is_near_center(self) -> bool:
        """Return True when aligned within one step of tile center."""
        gx, gy = self.grid_pos()
        return (
            abs(self.pixel_x - gx * self.tile_size) <= self.speed
            and abs(self.pixel_y - gy * self.tile_size) <= self.speed
        )

    def advance(self, maze: Maze) -> None:
        """Move one frame along corridors and handle turns cleanly."""
        gx, gy = self.grid_pos()
        tx: float = float(gx * self.tile_size)
        ty: float = float(gy * self.tile_size)

        if (
            self.next_direction != Direction.NONE
            and self.next_direction == Direction.OPPOSITES[self.direction]
        ):
            self.direction = self.next_direction
        elif (
            self.next_direction != self.direction
            and self.is_near_center()
            and maze.can_move(gx, gy, self.next_direction)
        ):
            self.pixel_x, self.pixel_y = tx, ty
            self.direction = self.next_direction

        dx, dy = Direction.VECTORS[self.direction]
        past_center: bool = (
            dx * (self.pixel_x - tx) + dy * (self.pixel_y - ty) >= 0
        )
        can_go: bool = not past_center or maze.can_move(gx, gy, self.direction)
        if self.direction != Direction.NONE and can_go:
            self.pixel_x += dx * self.speed
            self.pixel_y += dy * self.speed
            self.anim_counter += 1
            if self.anim_counter % 6 == 0:
                self.anim_frame = (self.anim_frame + 1) % 4
        else:
            self.pixel_x, self.pixel_y = tx, ty
            self.direction = Direction.NONE

        self.x, self.y = self.grid_pos()


class Player(Mover):
    """Playable Pac-Man handling keyboard input and eating pacgums."""

    KEY_MAP: Dict[int, str] = {
        pygame.K_UP: Direction.UP,
        pygame.K_w: Direction.UP,
        pygame.K_DOWN: Direction.DOWN,
        pygame.K_s: Direction.DOWN,
        pygame.K_LEFT: Direction.LEFT,
        pygame.K_a: Direction.LEFT,
        pygame.K_RIGHT: Direction.RIGHT,
        pygame.K_d: Direction.RIGHT,
    }

    def __init__(
        self,
        x: int,
        y: int,
        config: Config,
        tile_size: int = 40,
        speed: int = 2,
    ) -> None:
        """Initialize player controller and pacgum point values."""
        super().__init__(x, y, Direction.NONE, tile_size, speed)
        self.facing: str = Direction.RIGHT
        self.points: Dict[int, int] = {
            TileType.PACGUM: config.points_per_pacgum,
            TileType.SUPER_PACGUM: config.points_per_super_pacgum,
        }

    def handle_key(self, key: int) -> None:
        """Queue next direction from a keyboard key press."""
        if key in self.KEY_MAP:
            self.next_direction = self.KEY_MAP[key]

    def respawn(self, x: int, y: int) -> None:
        """Reset player position and movement state at spawn point."""
        self.set_pos(x, y)
        self.direction = Direction.NONE
        self.next_direction = Direction.NONE
        self.facing = Direction.RIGHT

    def update(self, maze: Maze, game_state: GameState) -> Optional[int]:
        """Move player, eat any pacgum on current tile, and update score."""
        self.advance(maze)
        if self.direction != Direction.NONE:
            self.facing = self.direction
        eaten: Optional[int] = maze.consume_pacgum(self.x, self.y)
        if eaten is not None:
            game_state.score += self.points[eaten]
        return eaten
