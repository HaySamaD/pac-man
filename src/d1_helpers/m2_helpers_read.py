"""
    Provides file reading methodes including:
    - read the cinfig file
    - read the highscores file
"""

from .m1_colors_RGB import Color

from typing import Any, List, Dict, Tuple

import json


class Helper:
    """
        Handles safe reading of JSON configuration and highscore files.

        Methods:
            read_config_file: Reads configuration file content as a string.
            read_highscore_file: Loads highscore records from JSON file safely.
    """

    # =========== Read json file and return he content (str format) ===========
    def read_config_file(self, file_path: str) -> str:
        """
            Reads configuration file and returns its content as a string.

            Args:
                file_path (str): Path to the configuration file.

            Returns:
                str: Raw text content of the configuration file.

            Raises:
                Exception: If file does not exist or access is denied.
        """
        # ---------------------------------------------------------------------
        try:
            with open(file_path, 'r') as f:
                content: str = f.read()
            return content
        except (OSError, Exception):
            raise Exception(
                            f"{Color().RED}❌Error: '{file_path}' not exist or "
                            f"access denied{Color().WHITE}"
                           )
        # ---------------------------------------------------------------------

    # ==========================================================================
    def read_highscore_file(self, file_path: str) -> List[Any]:
        """
            Loads highscore JSON file and returns data as list of dictionaries.

            Args:
                file_path (str): Path to the highscore JSON file.

            Returns:
                List[Dict]: List of highscore dictionaries,
                                                        or empty list on error.
        """
        # ----------------------------------------------------------------------
        try:
            with open(file_path, 'r') as f:
                content: List[Dict] = json.load(f)
                if not isinstance(content, list):
                    print(
                        f"\n{Color.YELLOW}Warning: the higherscore file not a "
                        "list\n"
                        f"{Color.GREEN}replace to default value ---> []"
                        f"{Color().WHITE}"
                         )
                    return []
                return content
        except OSError:
            print(
                    f"\n{Color().YELLOW}❌Error: '{file_path}' not exist or "
                    "access denied\n"
                    f"{Color().GREEN}add default value []{Color().WHITE}"
                 )
            return []
        except json.JSONDecodeError:
            print(
                    f"\n{Color().YELLOW}Warning: {file_path}: wrong highscore "
                    f"JSON syntax\n"
                    f"{Color.GREEN}replace to default value ---> []"
                    f"{Color().WHITE}"
                 )
            return []
        # ----------------------------------------------------------------------

    # ==========================================================================
    def try_load_assets(self) -> None:
        # ----------------------------------------------------------------------
        assets: Tuple = (
                    "assets/ghost/blinky/ghost_blinky_down_f1.png",
                    "assets/ghost/blinky/ghost_blinky_left_f0.png",
                    "assets/ghost/blinky/ghost_blinky_left_f1.png",
                    "assets/ghost/blinky/ghost_blinky_right_f0.png",
                    "assets/ghost/blinky/ghost_blinky_right_f1.png",
                    "assets/ghost/blinky/ghost_blinky_up_f0.png",
                    "assets/ghost/blinky/ghost_blinky_up_f1.png",
                    "assets/ghost/blinky/ghost_blinky_down_f0.png",
                    "assets/ghost/clyde/ghost_clyde_down_f0.png",
                    "assets/ghost/clyde/ghost_clyde_left_f0.png",
                    "assets/ghost/clyde/ghost_clyde_left_f1.png",
                    "assets/ghost/clyde/ghost_clyde_right_f0.png",
                    "assets/ghost/clyde/ghost_clyde_right_f1.png",
                    "assets/ghost/clyde/ghost_clyde_up_f0.png",
                    "assets/ghost/clyde/ghost_clyde_up_f1.png",
                    "assets/ghost/clyde/ghost_clyde_down_f1.png",
                    "assets/ghost/dead_eyes/ghost_dead_eyes.png",
                    "assets/ghost/frightened/ghost_frightened_blue_f0.png",
                    "assets/ghost/frightened/ghost_frightened_blue_f1.png",
                    "assets/ghost/frightened/ghost_frightened_white_f0.png",
                    "assets/ghost/frightened/ghost_frightened_white_f1.png",
                    "assets/ghost/inky/ghost_inky_down_f0.png",
                    "assets/ghost/inky/ghost_inky_down_f1.png",
                    "assets/ghost/inky/ghost_inky_left_f0.png",
                    "assets/ghost/inky/ghost_inky_left_f1.png",
                    "assets/ghost/inky/ghost_inky_right_f0.png",
                    "assets/ghost/inky/ghost_inky_right_f1.png",
                    "assets/ghost/inky/ghost_inky_up_f0.png",
                    "assets/ghost/inky/ghost_inky_up_f1.png",
                    "assets/ghost/pinky/ghost_pinky_down_f0.png",
                    "assets/ghost/pinky/ghost_pinky_down_f1.png",
                    "assets/ghost/pinky/ghost_pinky_left_f0.png",
                    "assets/ghost/pinky/ghost_pinky_left_f1.png",
                    "assets/ghost/pinky/ghost_pinky_right_f0.png",
                    "assets/ghost/pinky/ghost_pinky_right_f1.png",
                    "assets/ghost/pinky/ghost_pinky_up_f0.png",
                    "assets/ghost/pinky/ghost_pinky_up_f1.png",
                    "assets/instructions/instructions.png",
                    "assets/pacgum's/pacgum.png",
                    "assets/pacgum's/super_pacgum.png",
                    "assets/pacman/pacman_down_closed.png",
                    "assets/pacman/pacman_down_half.png",
                    "assets/pacman/pacman_down_open.png",
                    "assets/pacman/pacman_left_closed.png",
                    "assets/pacman/pacman_left_half.png",
                    "assets/pacman/pacman_left_open.png",
                    "assets/pacman/pacman_right_closed.png",
                    "assets/pacman/pacman_right_half.png",
                    "assets/pacman/pacman_right_open.png",
                    "assets/pacman/pacman_up_closed.png",
                    "assets/pacman/pacman_up_half.png",
                    "assets/pacman/pacman_up_open.png"
                        )
        # ----------------------------------------------------------------------
        for i in assets:
            try:
                with open(i, "rb") as _:
                    pass
            except (FileNotFoundError, PermissionError):
                raise Exception(
                    f"{Color.RED}Error: '{i}' not exist or "
                    f"access denied{Color.WHITE}"
                )
        # ----------------------------------------------------------------------
