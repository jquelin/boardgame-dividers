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
        dividers.extend(self.load_csv('colorized.csv', DVGDivider))
        return dividers


class DVGDivider(Divider):
    def __init__(self, config, row: list[str]):
        # unpack the row into variables for clarity
        alias, text = row
        self.section = alias
        prefix = config.get(alias, 'prefix')
        # the title is built from the prefix and the text, with some padding
        title = '{padx:2}' + prefix + ' – ' + text
        super().__init__(config, title)
        log.debug(f"Creating colorized divider: {self.title} ({self.bg_top} / {self.foreground})")

