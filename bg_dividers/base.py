#
# This file is part of boardgame-dividers
#
# This software is copyright (c) 2025 by Jerome Quelin.
#
# This is free software; you can redistribute it and/or modify it under
# the terms of GPLv3 or later.  This software is distributed in the hope
# that it will be useful, but WITHOUT ANY WARRANTY; without even
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# General Public License for more details.
#

import json
from importlib import resources


class Boardgame:
    def __init__(self, args):
        self.args = args

    def get_divider_data(self) -> dict:
        """
        Default implementation that loads config.json from the subclass's package.

        Returns:
            dict: The loaded configuration data.
        """
        # Figure out the subclass’s package name, e.g. "bg_dividers.games.dominion"
        module_name = self.__module__.rsplit('.', 1)[0]

        # Locate and open config.json within that package
        try:
            with resources.files(module_name).joinpath("config.json").open("r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"No config.json found for {self.__class__.__name__} in {module_name}"
            )

        return data


    def generate(self):
        raise NotImplementedError("Subclasses must implement the generate method.")
