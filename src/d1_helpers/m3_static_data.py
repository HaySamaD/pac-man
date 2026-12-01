"""
    Provides static constants including:
    - default config
    - menu options
    - game instructions.
"""

from typing import List


# use this data if we have a wrong config file (file not found or acces denied)
DEFAULT_CONFIG = {

                "highscore_filename": "highscores.json",

                "levels_data": [
                                {"width": 20, "height": 20, "pacgum": 42}
                                for _ in range(10)
                               ],

                "lives": 3,

                "points_per_pacgum": 10,

                "points_per_super_pacgum": 20,

                "points_per_ghost": 40,

                "seed": 42,

                "level_max_time": 300

                }

# ------------------------- the main menu options --------------------------
MENU: List[str] = ["Start Game", "View Highscores", "Instructions", "Exit"]

# ------ the pause options ------
PAUSE = ["Resume", "Go to menu"]
