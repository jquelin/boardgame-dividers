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

from bg_dividers.base import Boardgame

class ODVDBT(Boardgame):
    short_name = "odvdbt"
    full_name = "Ordre de Veiel - Deck Building Tactique"

    def generate(self):
        data = self.get_divider_data()
        print(f"Generating dividers for {self.full_name} with data: {data}")
        # Implementation of the generation logic goes here

