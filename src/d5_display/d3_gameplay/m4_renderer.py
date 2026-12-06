"""Graphics renderer using MLX-equivalent Pygame primitives."""

import os
from typing import Dict, List, Optional, Tuple

import pygame

from ...d1_helpers import Rgb
from ...d2_classes import Direction, TileType
from .m2_entities import Player
from .m3_ghost import Ghost
from .m1_maze import CARDINAL, Maze


class Renderer:
    """Pre-bakes maze walls and draws pacgums, player, and ghosts."""

    def __init__(
            self,
            screen: pygame.Surface,
            tile_size: int,
            width: int,
            height: int,
    ) -> None:
        """Load sprites and prepare off-screen surface for maze walls."""
        self.screen: pygame.Surface = screen
        self.tile_size: int = tile_size
        self.screen_w: int = width
        self.screen_h: int = height
        self.hud_height: int = self.screen_h // 100
        self.offset_x: int = 0
        self.offset_y: int = 0
        self.maze: Optional[Maze] = None

        self.tile_imgs: Dict[int, pygame.Surface] = {
            TileType.PACGUM: self._load_img("assets/pacgum's", "pacgum.png"),
            TileType.SUPER_PACGUM: self._load_img(
                "assets/pacgum's", "super_pacgum.png"
            ),
        }
        self.img_eyes: pygame.Surface = self._load_img(
            "assets/ghost/dead_eyes", "ghost_dead_eyes.png"
        )
        self.player_sprites: Dict[str, List[pygame.Surface]] = (
            self._load_player_sprites("assets/pacman")
        )
        self.ghost_sprites: Dict[str, Dict[str, List[pygame.Surface]]] = (
            self._load_ghost_sprites("assets/ghost")
        )
        self.maze_surface: pygame.Surface = pygame.Surface(
            (self.screen_w, self.screen_h)
        ).convert()

    def _load_img(self, *parts: str) -> pygame.Surface:
        """Load an image with alpha transparency."""
        return pygame.image.load(os.path.join(*parts)).convert_alpha()

    def _load_player_sprites(
        self, folder: str
    ) -> Dict[str, List[pygame.Surface]]:
        """Load Pac-Man animation frames for each cardinal direction."""
        sprites: Dict[str, List[pygame.Surface]] = {}
        for d in CARDINAL:
            low: str = d.lower()
            frames: List[pygame.Surface] = [
                self._load_img(folder, f"pacman_{low}_{state}.png")
                for state in ("closed", "half", "open")
            ]
            sprites[d] = [frames[0], frames[1], frames[2], frames[1]]
        sprites[Direction.NONE] = sprites[Direction.RIGHT]
        return sprites

    def _load_ghost_sprites(
        self, folder: str
    ) -> Dict[str, Dict[str, List[pygame.Surface]]]:
        """Load normal and frightened animation frames for all ghosts."""
        sprites: Dict[str, Dict[str, List[pygame.Surface]]] = {}
        for name in ("blinky", "pinky", "inky", "clyde"):
            sprites[name] = {
                d: [
                    self._load_img(folder, name, f"ghost_{name}_{d}_f{i}.png")
                    for i in (0, 1)
                ]
                for d in ("right", "left", "up", "down")
            }
        sprites["frightened"] = {
            col: [
                self._load_img(
                    folder, "frightened", f"ghost_frightened_{col}_f{i}.png"
                )
                for i in (0, 1)
            ]
            for col in ("blue", "white")
        }
        return sprites

    def set_maze(self, maze: Maze) -> None:
        """Center the new maze on screen and pre-bake its static walls."""
        self.maze = maze
        maze_w: int = maze.width * self.tile_size
        maze_h: int = maze.height * self.tile_size
        self.offset_x = max(0, (self.screen_w - maze_w) // 2)
        avail_h: int = self.screen_h - self.hud_height
        self.offset_y = max(
            self.hud_height, self.hud_height + (avail_h - maze_h) // 2
        )
        self._bake_walls(maze)

    def _fill_rect(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        color: Tuple[int, int, int],
    ) -> None:
        """Fill rectangular region pixel-by-pixel on maze_surface."""
        x0: int = max(0, x)
        y0: int = max(0, y)
        x1: int = min(self.screen_w, x + w)
        y1: int = min(self.screen_h, y + h)
        for py in range(y0, y1):
            for px in range(x0, x1):
                self.maze_surface.set_at((px, py), color)

    def _bake_walls(self, maze: Maze) -> None:
        """Pre-render maze background and walls once per level."""
        self._fill_rect(0, 0, self.screen_w, self.screen_h, Rgb.BLACK)
        ts: int = self.tile_size
        th: int = 2
        for y in range(maze.height):
            for x in range(maze.width):
                val: int = maze.walls[y][x]
                if val == 0:
                    continue
                px: int = self.offset_x + x * ts
                py: int = self.offset_y + y * ts
                if val == 15:
                    self._fill_rect(px, py, ts, ts, Rgb.BLOCK_BLUE)
                if val & 1:
                    self._fill_rect(px, py, ts, th, Rgb.WALL_BLUE)
                if val & 2:
                    self._fill_rect(
                        px + ts - th, py, th, ts, Rgb.WALL_BLUE
                    )
                if val & 4:
                    self._fill_rect(
                        px, py + ts - th, ts, th, Rgb.WALL_BLUE
                    )
                if val & 8:
                    self._fill_rect(px, py, th, ts, Rgb.WALL_BLUE)

    def _get_ghost_sprite(self, ghost: Ghost) -> pygame.Surface:
        """Select current animation frame for a ghost."""
        if ghost.is_eaten:
            return self.img_eyes
        f_idx: int = (ghost.anim_frame // 2) % 2
        if ghost.is_edible:
            flash: bool = (
                ghost.frightened_timer < 120
                and (ghost.frightened_timer // 15) % 2 == 1
            )
            col: str = "white" if flash else "blue"
            return self.ghost_sprites["frightened"][col][f_idx]
        g_dir: str = (
            "up"
            if ghost.direction == Direction.NONE
            else ghost.direction.lower()
        )
        return self.ghost_sprites[ghost.name][g_dir][f_idx]

    def render(self, player: Player, ghosts: List[Ghost]) -> None:
        """Draw pre-baked walls, remaining pacgums, player, and ghosts."""
        if self.maze is None:
            return
        self.screen.blit(self.maze_surface, (0, 0))
        ts: int = self.tile_size

        for (x, y), tile_type in self.maze.pacgums.items():
            self.screen.blit(
                self.tile_imgs[tile_type],
                (self.offset_x + x * ts, self.offset_y + y * ts),
            )

        p_sprite: pygame.Surface = self.player_sprites[player.facing][
            player.anim_frame % 4
        ]
        self.screen.blit(
            p_sprite,
            (
                self.offset_x + int(player.pixel_x),
                self.offset_y + int(player.pixel_y),
            ),
        )

        for ghost in ghosts:
            self.screen.blit(
                self._get_ghost_sprite(ghost),
                (
                    self.offset_x + int(ghost.pixel_x),
                    self.offset_y + int(ghost.pixel_y),
                ),
            )
