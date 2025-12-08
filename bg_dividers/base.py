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

from importlib import resources
import json
from pathlib import Path
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import getAscent, getDescent
from reportlab.pdfgen import canvas

from bg_dividers.config import Config
from bg_dividers.logger import log

class Boardgame:
    """Base class for all boardgames."""

    def __init__(self, args):
        log.info(f'Initializing boardgame base class: {self.short_name}')
        self.args     = args
        # reading configuration
        config_file = self.get_path('config.ini')
        self.config = Config(config_file)


    # -- Public methods

    def get_path(self, filename: str) -> Path:
        """Given a filename, return a Path object pointing to it inside the
        boardgame directory

        Args:
            filename: the name of the filename to find
        Returns:
            a Path object with the full path to the file
        """
        # Figure out the subclass’s package name, e.g. "bg_dividers.games.dominion"
        module_name = self.__module__.rsplit('.', 1)[0]
        # Locate the filename within that package.
        return Path(resources.files(module_name).joinpath(filename))


    def generate(self):
        """Generate the dividers for this boardgame."""
        raise NotImplementedError("Subclasses must implement the generate method.")


class Divider:
    def __init__(self, title, config):
        self.title  = title
        self.config = config

    def __getattr__(self, name: str):
        return getattr(self.config, name)

    def draw(self, c: canvas.Canvas, x: float, y: float):
        config = self.config
        w = config.width
        h = config.height
        t = config.top

        border = colors.black

        c.setLineWidth(1)
        # First draw the divider rectangles
        bg_bottom = config.get(self.section, 'colors', 'bg_bottom')
        bg_bottom = config.as_color(bg_bottom)
        c.setFillColor(bg_bottom)
        c.rect(x, y, w, h, stroke=1, fill=1)
        bg_top = getattr(self, 'bg_top',
                         config.get(self.section, 'colors', 'bg_top'))
        bg_top = config.as_color(bg_top)
        c.setFillColor(bg_top)
        c.rect(x, y + h, w, t, stroke=1, fill=1)

        # Now draw the title text centered vertically in the top area
        font_name = "Helvetica"
        font_size = 14
        ascent  = getAscent(font_name)  * font_size / 1000.0
        descent = getDescent(font_name) * font_size / 1000.0
        text_height = ascent - descent
        baseline_y = (h + t/2) - text_height / 2
        c.setFont(font_name, font_size)
        foreground = getattr(self, 'foreground',
                             config.get(self.section, 'colors', 'foreground'))
        foreground = config.as_color(foreground)
        c.setFillColor(foreground)
        c.drawCentredString(x + w/2, y + baseline_y, self.title)
