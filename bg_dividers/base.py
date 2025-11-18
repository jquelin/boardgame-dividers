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
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import getAscent, getDescent
from reportlab.pdfgen import canvas


class Boardgame:
    def __init__(self, args):
        self.args     = args
        self.raw_data = self.get_data()
        self.data     = self.raw_data["data"]
        self.config   = self.raw_data["config"]

        self.div_height = self.config["height"] * mm
        self.div_width  = self.config["width"]  * mm

    def get_data(self) -> dict:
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


class Divider:
    def __init__(self, title: str, width: float, height: float, top: float,
                 bg_top: str, bg_bottom: str, foreground: str):
        self.title      = title
        self.width      = width
        self.height     = height
        self.top        = top
        self.bg_top     = bg_top or "#FFFFFF"
        self.bg_bottom  = bg_bottom or "#FFFFFF"
        self.foreground = foreground or "#000000"
        self.font_name  = "Helvetica"  # Default font
        self.font_size  = 14

    def draw(self, c: canvas.Canvas, x: float, y: float):
        w = self.width
        h = self.height
        t = self.top
        border = colors.black

        c.setLineWidth(1)
        # First draw the divider rectangles
        c.setFillColor(self.bg_bottom)
        c.rect(x, y, w, h, stroke=1, fill=1)
        c.setFillColor(self.bg_top)
        c.rect(x, y + h, w, t, stroke=1, fill=1)

        # Now draw the title text centered vertically in the top area
        ascent  = getAscent(self.font_name)  * self.font_size / 1000.0
        descent = getDescent(self.font_name) * self.font_size / 1000.0
        text_height = ascent - descent
        baseline_y = (h + t/2) - text_height / 2
        c.setFont(self.font_name, self.font_size)
        c.setFillColor(self.foreground)
        c.drawCentredString(x + w/2, y + baseline_y, self.title)
