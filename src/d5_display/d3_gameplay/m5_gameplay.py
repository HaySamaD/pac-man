"""Unified gameplay facade connecting GameLoop with Maze and entities."""

import random
from typing import Dict, List, Optional, Set, Tuple

import pygame
from pygame.event import Event

from ...d2_classes import Config, GameState, TileType
from .m2_entities import Player
from .m3_ghost import Ghost
from .m1_maze import Maze
from .m4_renderer import Renderer

GHOST_NAMES: Tuple = ("blinky", "pinky", "inky", "clyde")


class Gameplay:
    """Facade class used by GameLoop to run and render active gameplay."""

    def __init__(
        self,
        screen: pygame.Surface,
        config: Config,
        game_state: GameState,
        width: int,
        height: int
    ) -> None:
        """Initialize gameplay subsystems and start Level 1."""
        self.config: Config = config
        self.game_state: GameState = game_state
        self.tile_size: int = 40
        self.speed: int = 2
        self.frame_counter: int = 0
        self.session_active: bool = True
        self.cheat_on: bool = False
        self.invincible: bool = False

        self.renderer: Renderer = Renderer(
                                            screen,
                                            self.tile_size,
                                            width,
                                            height,
                                            )
        self.player: Player = Player(
            0, 0, self.config, self.tile_size, self.speed
        )
        self.maze: Maze
        self.ghosts: List[Ghost] = []
        self.start_new_game()

    def start_new_game(self) -> None:
        """Reset game metrics and load Level 1 with configured seed."""
        self.game_state.score = 0
        self.game_state.lives = self.config.lives
        self.game_state.level = 1
        self.session_active = True
        self._load_level(1)

    def _load_level(self, level_num: int) -> None:
        """Build maze for 1-based level_num and spawn all entities."""
        lvl = self.config.levels_data[level_num - 1]
        seed: int = (
            self.config.seed
            if level_num == 1
            else random.randint(1000, 999999)
        )
        self.maze = Maze(lvl.width, lvl.height, seed, lvl.pacgum)
        self.renderer.set_maze(self.maze)
        self.ghosts = [
            Ghost(name, spawn, self.tile_size, self.speed)
            for name, spawn in zip(GHOST_NAMES, self.maze.ghost_spawns)
        ]
        self._reset_positions()
        self.game_state.time_left = self.config.level_max_time
        self.frame_counter = 0

    def _reset_positions(self) -> None:
        """Respawn player at center and ghosts at their corners."""
        self.player.respawn(*self.maze.player_spawn)
        for ghost in self.ghosts:
            ghost.reset()

    def _lose_life(self) -> bool:
        """Decrement lives unless invincible; return True on game over."""
        if self.invincible:
            return False
        self.game_state.lives -= 1
        if self.game_state.lives <= 0:
            self.game_state.status = "LOSS"
            self.session_active = False
            return True
        return False

    def _advance_level(self) -> None:
        """Load next level or mark WIN if all levels are finished."""
        if self.game_state.level < len(self.config.levels_data):
            self.game_state.level += 1
            self._load_level(self.game_state.level)
        else:
            self.game_state.status = "WIN"
            self.session_active = False

    def handle_event(self, event: Event) -> None:
        """Handle player movement keys and cheat shortcuts."""
        if event.type != pygame.KEYDOWN:
            return
        self.player.handle_key(event.key)
        if event.key == pygame.K_c:
            self.cheat_on = not self.cheat_on
            if not self.cheat_on:
                self.invincible = False
        elif self.cheat_on and event.key == pygame.K_i:
            self.invincible = not self.invincible
        elif self.cheat_on and event.key == pygame.K_n:
            self._advance_level()

    def _check_collisions(self) -> None:
        """Resolve overlaps between player and active ghosts."""
        thresh_sq: float = (self.tile_size * 0.7) ** 2
        for ghost in self.ghosts:
            if ghost.is_eaten:
                continue
            dx: float = self.player.pixel_x - ghost.pixel_x
            dy: float = self.player.pixel_y - ghost.pixel_y
            same_tile: bool = (
                ghost.x == self.player.x and ghost.y == self.player.y
            )
            if dx * dx + dy * dy <= thresh_sq or same_tile:
                if ghost.is_edible:
                    ghost.mark_eaten()
                    self.game_state.score += self.config.points_per_ghost
                elif not self.invincible:
                    if not self._lose_life():
                        self._reset_positions()
                    break

    def _update_ghosts(self) -> None:
        """Compute shared player distance map and update all 4 ghosts."""
        p_pos: Tuple[int, int] = (self.player.x, self.player.y)
        blinky_pos: Tuple[int, int] = (self.ghosts[0].x, self.ghosts[0].y)
        player_dist: Dict[Tuple[int, int], int] = (
            self.maze.distance_map(p_pos[0], p_pos[1])
            if any(
                g.respawn_timer == 0 and g.is_near_center()
                for g in self.ghosts
            )
            else {}
        )
        for ghost in self.ghosts:
            occupied: Set[Tuple[int, int]] = {
                (g.x, g.y)
                for g in self.ghosts
                if g is not ghost and not g.is_eaten
            }
            occupied.discard(p_pos)
            ghost.update(
                self.maze,
                p_pos,
                self.player.direction,
                blinky_pos,
                player_dist,
                occupied,
            )

    def update_and_render(self) -> None:
        """Run one gameplay tick and render the current frame."""
        if not self.session_active:
            self.start_new_game()

        self.frame_counter += 1
        if self.frame_counter % 60 == 0:
            self.game_state.time_left -= 1
            if self.game_state.time_left <= 0:
                if self._lose_life():
                    return
                self.game_state.time_left = self.config.level_max_time
                self._reset_positions()

        eaten: Optional[int] = self.player.update(self.maze, self.game_state)
        if eaten == TileType.SUPER_PACGUM:
            for ghost in self.ghosts:
                ghost.set_frightened(420)

        self._update_ghosts()
        self._check_collisions()
        if self.session_active and self.maze.remaining_pacgums <= 0:
            self._advance_level()

        self.renderer.render(self.player, self.ghosts)
