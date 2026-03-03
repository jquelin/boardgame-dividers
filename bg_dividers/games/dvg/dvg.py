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

import csv
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Circle, Drawing, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import getAscent, getDescent, stringWidth
from reportlab.platypus import Paragraph


from bg_dividers.base import Boardgame, Divider
from bg_dividers.logger import log



# -- Classes

class DVGLeader(Boardgame):
    """Boardgame subclass for "DVG Leader"."""

    short_name = "dvg"
    full_name  = "DVG Leader"


    def get_dividers(self) -> list[Divider]:
        """Load the list of dividers for this boardgame.

        Returns:
            a list of Divider instances
        """
        log.info("Loading dividers list")
        dividers = []
        dividers.extend(self._load_csv('colorized.csv', ColorizedDivider))
        return dividers


    # -- Private methods

    def _load_csv(self, filename: str, cls) -> list[Divider]:
        """Load dividers from a CSV file.

        Args:
            filename: the name of the CSV file
            cls:      the Divider subclass to instantiate
        Returns:
            a list of Divider instances
        """

        log.info(f"Loading dividers from {filename}")

        config   = self.config
        csv_path = self.directory / filename

        dividers = []
        with open(csv_path) as csvfile:
            reader = csv.reader(csvfile)
            next(reader)
            for row in reader:
                divider = cls(config, row)
                dividers.append(divider)
        return dividers


class ColorizedDivider(Divider):
    def __init__(self, config, row: list[str]):
        # unpack the row into variables for clarity
        alias, text = row
        self.section = alias
        prefix = config.get(alias, 'prefix')
        title = prefix + ' – ' + text
        super().__init__(config, title)
#        self.bg_top     = config.as_color(config.get(alias, 'bg'))
#        self.foreground = config.as_color(config.get(alias, 'fg'))
        log.debug(f"Creating colorized divider: {self.title} ({self.bg_top} / {self.foreground})")

