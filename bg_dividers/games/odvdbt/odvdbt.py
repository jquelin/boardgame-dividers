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

from bg_dividers.base import Boardgame

class ODVDBT(Boardgame):
    name = "Ordre de Veiel - Deck Building Tactique"

    def get_divider_data(self):
        # Safely read config.json located in the same package
        with resources.files(__package__).joinpath("config.json").open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data
