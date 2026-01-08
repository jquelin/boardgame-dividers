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

import argparse
import importlib
import inspect
import pkgutil

from bg_dividers import games
from bg_dividers.base import Boardgame
from bg_dividers.logger import log


def discover_boardgames():
    """Dynamically discover all subclasses of Boardgame in bg_dividers/games."""

    log.info('Discovering supported boardgames')
    boardgames = {}

    # Iterate through all modules in the bg_dividers.games package
    for _, package_name, _ in pkgutil.iter_modules(games.__path__):
        module = importlib.import_module(f"{games.__name__}.{package_name}.{package_name}")
        for _, obj in inspect.getmembers(module, inspect.isclass):
            if issubclass(obj, Boardgame) and obj is not Boardgame:
                log.debug(f"Discovered boardgame: {obj.short_name}")
                boardgames[obj.short_name] = obj

    return boardgames


def main():
    """Main entry point for the boardgame dividers generator."""

    parser = argparse.ArgumentParser(
        description="Generate printable dividers for boardgame components."
    )
    subparsers = parser.add_subparsers(dest="boardgame", required=True)

    boardgames = discover_boardgames()
    for bgname, cls in boardgames.items():
        subparser = subparsers.add_parser(
            bgname,
            help=f"Generate dividers for {bgname}",
        )
        subparser.add_argument('-v', '--verbose', action='count', default=0,
                                help='Increase verbosity level')
        subparser.add_argument('-q', '--quiet', action='count', default=0,
                                help='Decrease verbosity level')

    log.info('Parsing command-line arguments')
    args = parser.parse_args()
    for _ in range(args.quiet):
        log.decrease_verbosity()
    for _ in range(args.verbose):
        log.increase_verbosity()
    bg = boardgames[args.boardgame](args)
    bg.generate()


if __name__ == "__main__":
    main()
