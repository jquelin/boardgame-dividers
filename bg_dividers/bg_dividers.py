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

import importlib
import inspect
import pkgutil

from bg_dividers.base import Boardgame
from bg_dividers import games

def discover_boardgames():
    """Dynamically discover all subclasses of Boardgame in bg_dividers/games."""
    boardgames = {}

    # Iterate through all modules in the bg_dividers.games package
    for _, package_name, _ in pkgutil.iter_modules(games.__path__):
        module = importlib.import_module(f"{games.__name__}.{package_name}.{package_name}")
        for _, obj in inspect.getmembers(module, inspect.isclass):
            if issubclass(obj, Boardgame) and obj is not Boardgame:
                boardgames[obj.name] = obj

    return boardgames


def main():
    boardgames = discover_boardgames()

    print("Discovered boardgames:")
    for name in sorted(boardgames.keys()):
        print(f" - {name}")
        print(boardgames[name])
        bg = boardgames[name]()
        import json
        print(json.dumps(bg.get_divider_data(), indent=2))


    # Example: generate PDF for one of them
#    dominion = boardgames["Dominion"]()
#    data = dominion.get_divider_data()
#    print("Data:", data)


if __name__ == "__main__":
    main()
