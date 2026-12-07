*This project has been created as part of the 42 curriculum by ybajdou, aryahi.*

# Pac-Man

## Description

This project is a Python recreation of the classic arcade game **Pac-Man** using **Pygame**. It combines the core system, configuration parser, highscore manager, and UI developed by **ybajdou** with the gameplay engine, maze integration, BFS pathfinding, ghost AI, and MLX-style renderer developed by **aryahi**.

## Instructions

### Prerequisites

* Python 3.10 or higher
* Pygame library
* Pydantic library
* Pyinstaller library

### Installation & Execution

You can use the `Makefile` to manage the project easily:

* **Install dependencies:**
  ```bash
  make install
  ```

* **Run the game:**
  ```bash
  python3 pac-man.py config.json
  # Or use:
  make run
  ```

* **Run code checks (flake8 and mypy):**
  ```bash
  make lint
  ```

* **Clean temporary files:**
  ```bash
  make clean
  ```

* **Debug the code:**
  ```bash
  make debug
  ```
---

## Configuration File Structure

The game reads a custom JSON configuration file passed as a command-line argument. 

### Features of the Parser:
* **Comment Support:** Any line starting with `#` is ignored.
* **Safety & Defaults:** If any key is missing or has an invalid value, the program does not crash. It automatically uses safe default values and prints a clear warning message.

### Accepted Configuration Keys and Values:

1. `highscore_filename` (String):
   * **Description:** The name of the JSON file where highscores are saved.
   * **Accepted Values:** Any valid filename ending with `.json` (e.g., `"highscores.json"`).
   * **Default:** `"highscores.json"`

2. `levels_data` (List of Levels):
   * **Description:** Defines the settings for each game level (at least 10 levels required).
   * **Object Keys:**
     * `width` (Integer): Width of the maze. Must be between `14` and `46`. (Default: `46`)
     * `height` (Integer): Height of the maze. Must be between `10` and `22`. (Default: `22`)
     * `pacgum` (Integer): Number of small dots. Must be between `1` and the maximum map capacity. (Default: `42`)

3. `lives` (Integer):
   * **Description:** Number of lives the player starts with.
   * **Accepted Values:** Integer $\ge 3$.
   * **Default:** `3`

4. `points_per_pacgum` (Integer):
   * **Description:** Points earned when eating a normal pacgum.
   * **Accepted Values:** Integer $\ge 1$.
   * **Default:** `10`

5. `points_per_super_pacgum` (Integer):
   * **Description:** Points earned when eating a super-pacgum (power pellet).
   * **Accepted Values:** Integer $\ge 1$.
   * **Default:** `20`

6. `points_per_ghost` (Integer):
   * **Description:** Points earned when eating an edible ghost.
   * **Accepted Values:** Integer $\ge 1$.
   * **Default:** `40`

7. `seed` (Integer):
   * **Description:** Random seed used for maze generation on the first level.
   * **Accepted Values:** Integer $\ge 1$.
   * **Default:** `42`

8. `level_max_time` (Integer):
   * **Description:** Time limit in seconds for each level.
   * **Accepted Values:** Integer $\ge 1$.
   * **Default:** `90`

### Example of Custom `config.json`:
```json
{
  "highscore_filename": "highscores.json",
  "levels_data": [
                    {"width": 20, "height": 20, "pacgum": 42},
                    {"width": 20, "height": 20, "pacgum": 42},
                    {"width": 20, "height": 20, "pacgum": 42},
                    {"width": 20, "height": 20, "pacgum": 42},
                    {"width": 20, "height": 20, "pacgum": 42},
                    {"width": 20, "height": 20, "pacgum": 42},
                    {"width": 20, "height": 20, "pacgum": 42},
                    {"width": 20, "height": 20, "pacgum": 42},
                    {"width": 20, "height": 20, "pacgum": 42},
                    {"width": 20, "height": 20, "pacgum": 42}
                 ],
  "lives": 3,
  "points_per_pacgum": 10,
  "points_per_super_pacgum": 50,
  "points_per_ghost": 200,
  "seed": 42,
  "level_max_time": 90
}
```

---

## Highscore System Structure

The highscore system saves player results permanently in a JSON file.

### Structure of `highscores.json`:
The file stores a list of player objects. Each object contains:
* `name` (String): The player's name.
  * **Rules:** Maximum 10 characters long. Only letters, numbers, and spaces are allowed (`isalnum()` or `isspace()`). If invalid, it defaults to `"Player"`.
* `score` (Integer): The final score achieved.
  * **Rules:** Must be a non-negative integer ($\ge 0$).

### Why JSON?
We use a JSON file because it is simple, easy to read, built into Python (`json`), and saves scores permanently.

### How It Works:
1. **Loading:** Highscores are loaded automatically when the game starts.
2. **Ranking:** The system automatically sorts all scores from highest to lowest and keeps only the **Top 10** scores.
3. **Saving:** When a game ends (Win or Loss), the player types their name, and the updated list is instantly saved back to the JSON file.

### Example of `highscores.json`:
```json
[
  {
    "name": "Player1",
    "score": 1500
  },
  {
    "name": "Player2",
    "score": 1200
  }
]
```

---

## Maze Generation

We use the external `mazegenerator` package without changing its code.

### How It Works:
- `Maze` (`m1_maze.py`) generates the maze with `perfect=False` so corridors contain loops.
- Level 1 uses the `seed` from `config.json` for both wall generation and deterministic pacgum placement (`random.Random(seed)`); subsequent levels use random seeds.
- Wall bitmasks (`1`: up, `2`: right, `4`: down, `8`: left) are stored in `walls`, where `15` represents a solid wall block (used for the "42" center pattern).
- Collectibles are stored in a `pacgums` dictionary (`{(x, y): TileType}`) rather than a duplicate 2D grid, allowing O(1) consumption (`pop`) and direct remaining-count tracking (`len(pacgums)`).
- `can_move` prevents entities (Pac-Man and ghosts) from crossing maze boundaries, thin wall edges, or solid blocks.
- `find_nearest_open` places Pac-Man near the center (`player_spawn`) and the 4 ghosts/super-pacgums in the 4 corners (`ghost_spawns`), while regular pacgums are distributed across the remaining open paths.

---

## Implementation

This project is built in Python with Pygame using a modular structure and Pydantic validation.

### Technical Summary
- **Config & Highscores:** `Parser` reads the config file, skips `#` comment lines, and uses `Config` (Pydantic) with safe default values on errors. `HigherScore` loads, sorts, and saves the Top 10 scores in JSON.
- **Game Loop & UI:** `GameLoop` runs at 60 FPS, handles keyboard events, switches game states (`MENU`, `PLAY`, `PAUSE`, `HIGHSCORES`, `WIN`, `LOSS`), and renders screens and the `HUD` with `Printer`.
- **Movement & Collisions:** `Mover` (`m2_entities.py`) handles smooth pixel-by-pixel corridor movement, center alignment, and wall checks. `Player` (`m2_entities.py`) inherits from `Mover`, processes `Arrow` / `WASD` keys, consumes pacgums and super-pacgums, and updates the score.
- **Ghost AI & BFS:** `Maze.distance_map()` (`m1_maze.py`) computes BFS shortest-path distance maps (calculated once per frame for Pac-Man's position and shared across ghosts). `Ghost` (`m3_ghost.py`) inherits from `Mover` and drives `blinky`, `pinky`, `inky`, and `clyde` with distinct targets, frightened mode (`420` frames), and eaten respawn (`360` frames).
- **Rendering & Gameplay Facade:** `Renderer` (`m4_renderer.py`) bakes static walls once per level with `set_at()` and draws remaining pacgums and sprites with `blit()`. `Gameplay` (`m5_gameplay.py`) coordinates levels, timers, collisions, and built-in cheat shortcuts (`C`, `I`, `N`).

## General Software Architecture

The code is organized into clear packages:

* `d1_helpers`: Colors (`Rgb`, `Color`), static menus, instructions text, and safe file reading utilities.
* `d2_classes`: Pydantic validation models (`Config`, `Level`, `NameScore`) and dataclasses (`GameState`, `Player`, `Ghost`, `Position`).
* `d3_parsing_config_file`: Parses custom JSON config files and handles errors safely.
* `d4_parsing_highscores`: Reads and saves the Top 10 high scores in a JSON file.

* `d5_display`: UI rendering engine (`Printer`) for Main Menu, Highscores page, Instructions page, HUD, Pause, Win, Loss, and the modular gameplay package `d3_gameplay` (`m1_maze`, `m2_entities`, `m3_ghost`, `m4_renderer`, `m5_gameplay`).
* `d6_game_loop`: Handles keyboard events and game state transitions.

---

## Gameplay Mechanics & Ghost AI

### Controls
- **Move Pac-Man:** `Arrow Keys` (`Up`, `Down`, `Left`, `Right`) or `W`, `A`, `S`, `D`.
- **Cheat Mode (Evaluation):** Handled in `Gameplay.handle_event`:
  - `C`: Toggle Cheat Mode on/off.
  - `I`: Toggle Invincibility Mode (when Cheat Mode is active).
  - `N`: Skip immediately to the next level (when Cheat Mode is active).

### Ghost AI Behavior
All four ghosts navigate using **BFS shortest-path distance maps** (`Maze.distance_map`) without reversing direction at intersections (except when entering frightened/fleeing mode), while adding a small cost penalty (`+3`) for tiles occupied by other active ghosts to prevent stacking. To keep frame updates lightweight, Pac-Man's distance map is computed once per frame only when at least one active ghost is near a tile center:
- **Blinky (Red):** Targets Pac-Man's exact current tile directly.
- **Pinky (Pink):** Targets 4 tiles ahead of Pac-Man's movement direction to ambush corridors.
- **Inky (Cyan):** Computes an anchor tile 2 steps ahead of Pac-Man and doubles the vector from Blinky to that anchor (`target = 2 * ahead_pos - blinky_pos`).
- **Clyde (Orange):** Chases Pac-Man directly, but switches to fleeing when within 8 corridor cells (`BFS distance <= 8`).
- **Frightened & Eaten States:** Eating a super-pacgum slows ghosts to half speed and turns them edible (blue, flashing white during the final 2 seconds) for 7 seconds (`420` frames at 60 FPS). When eaten, ghost eyes return to their home corner and wait 6 seconds (`360` frames) before respawning.

### Graphics Rendering (MLX-Equivalent Primitives)
To respect the project's graphical constraints, `Renderer` (`m4_renderer.py`) uses only Pygame operations that mirror the **MiniLibX (`mlx`)** library:
- **Pixel-by-Pixel Wall Baking:** Static background and maze walls are drawn once per level onto an off-screen surface using `Surface.set_at()` (equivalent to `mlx_pixel_put`).
- **Sprite Blitting:** Only active collectibles from `maze.pacgums`, Pac-Man animation frames, and ghost sprites are drawn each frame using `Surface.blit()` (equivalent to `mlx_put_image_to_window`).

---

## Project Management

We organized our project work into clear steps:
- **Team Organization:** Split tasks between `ybajdou` (config, highscores, menus, HUD, main loop) and `aryahi` (maze generation, player/ghost AI, gameplay rendering).
- **Technical & Risk Analysis:** Chose OOP, wrapped `mazegenerator` (`perfect=False`), handled bad config files with safe defaults, and pre-rendered assets for fast performance.
- **Testing:** Tested error handling, cheat mode, and refactored the game loop into clean modules.
- **Timeline:** A Gantt chart that shows every task done by the team and the time duration for each task.

See the full details in [Project Management](./project_management).

---

## Resources & AI Usage

### References & Links

#### Core System & UI
* [Game Loop](https://www.pygame.fr/en/bb-01-game-loop/)
* [Display Text](https://gamedevacademy.org/display-text-pygame-tutorial-complete-guide/)
* [FPS Tutorial](https://gamedevacademy.org/pygame-fps-tutorial/)
* [Get the size of any screen](https://bugnet.io/blog/fix-pygame-fullscreen-resolution-wrong-size)
* [Load a image in pygame](https://gamedevacademy.org/pygame-image-load-tutorial-complete-guide/)

#### Gameplay, AI & Rendering
* **Pac-Man Ghost AI Personality & Targeting:** [The Pac-Man Dossier by Jamey Pittman](https://cs.au.dk/~ocaprani/GameAI/PacMan/The%20Pac-Man%20Dossier.pdf) & [Pac-Man Patterns — Ghost Movement](https://dev.to/code2bits/pac-man-patterns--ghost-movement-strategy-pattern-1k1a?_sp=ee6d56cc-48d7-4d2e-9df8-786ed73897a8)
* **BFS Pathfinding & Distance Maps:** [Breadth-First Search Distance Maps on Grids (Red Blob Games)](https://www.redblobgames.com/pathfinding/distance-to-any/)
* **MLX-Style Pixel Rendering (`set_at` & `blit`):** [pygame.Surface Reference Guide (Pygame Docs)](https://www.pygame.org/docs/ref/surface.html)

### AI Usage Disclosure
Throughout the development of this project, the AI was used exclusively as a supporting tool to better understand the general project requirements and architecture, as well as to generate custom test cases for verifying and testing the codebase's functionality.
