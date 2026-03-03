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
from reportlab.lib.pagesizes import A3, A4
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

    def generate(self):
        log.info(f"Generating dividers for: {self.full_name}")

        filename = "out.pdf"

        config = self.config
        margin_x = config.margin_x
        margin_y = config.margin_y

        wanted_size = self.config.get('layout', 'size')
        if wanted_size == 'A3':
            page_size = A3
        elif wanted_size == 'A4':
            page_size = A4
        else:
            log.error(f"Unsupported page size: {wanted_size}")
            raise ValueError(f"Unsupported page size: {wanted_size}")

        c = canvas.Canvas(filename, pagesize=page_size)
        page_width, page_height = page_size

        config = self.config
        nb_rows = int((page_height - 2*margin_y) / config.height)
        nb_cols = int((page_width  - 2*margin_x) / config.width)
        log.debug(f"Fitting {nb_cols} x {nb_rows} dividers per page")

        current_x = margin_x
        current_y = page_height - margin_y
        for divider in self.get_dividers():
            bottom_y = current_y - divider.height - divider.top
            divider.draw(c, current_x, bottom_y)

            current_x += divider.width
            if current_x + divider.width > page_width - margin_x:
                current_x = margin_x
                current_y -= divider.height + divider.top

            if current_y - divider.height < margin_y:
                current_x = margin_x
                current_y = page_height - margin_y
                c.showPage()
        c.showPage()  # end current page
        c.save()      # write the PDF to disk
        log.info(f"✅ PDF saved to {filename}")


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

