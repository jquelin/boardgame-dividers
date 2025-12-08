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
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader

from bg_dividers.base import Boardgame, Divider
from bg_dividers.logger import log

class ODVDBT(Boardgame):
    short_name = "odvdbt"
    full_name = "Ordre de Veiel - Deck Building Tactique"

    def generate(self):
        log.info(f"Generating dividers for: {self.full_name}")

        filename = "out.pdf"

        config = self.config
        margin_x = config.margin_x
        margin_y = config.margin_y

        c = canvas.Canvas(filename, pagesize=A4)
        page_width, page_height = A4

        config = self.config
        nb_rows = int((page_height - 2*margin_y) / config.height)
        nb_cols = int((page_width  - 2*margin_x) / config.width)
        log.debug(f"Fitting {nb_cols} x {nb_rows} dividers per page")

        current_x = margin_x
        current_y = page_height - margin_y
        for divider in self.get_dividers():
            divider.draw(c, current_x, current_y - divider.height)

            current_x += divider.width
            if current_x + divider.width > page_width - margin_x:
                current_x = margin_x
                current_y -= divider.height

            if current_y - divider.height < margin_y:
                current_x = margin_x
                current_y = page_height - margin_y
                c.showPage()
        c.showPage()  # end current page
        c.save()      # write the PDF to disk
        log.info(f"✅ PDF saved to {filename}")


    def get_dividers(self) -> list:
        log.info("Loading dividers list")
        dividers = []
        dividers.extend(self._get_dividers_heroes())
        dividers.extend(self._get_dividers_iconized())
        return dividers


    # -- Private methods

    def _get_dividers_heroes(self) -> list:
        log.info("Loading heroes dividers")
        config = self.config

        heroes_csv = self.get_path('heroes.csv')
        dividers = []

        with open(heroes_csv) as csvfile:
            reader = csv.reader(csvfile)
            next(reader)
            for row in reader:
                divider = HeroDivider(config, row)
                dividers.append(divider)
        return dividers

        for expansion, name, colors in self.data["heroes"]["list"]:
            print('.', end='', flush=True)
            expansion = int(expansion)
            colors    = [config_colors[c] for c in colors.split('+')]
            div = HeroDivider(
                title=name, width=width, height=height, top=top,
                bg_top=config_colors[config["bg_top"]],
                bg_bottom=config_colors[config["bg_bottom"]],
                foreground=config_colors[config["foreground"]],
                expansion=expansion, colors=colors)
            dividers.append(div)
        print()

        return dividers

    def _get_dividers_iconized(self) -> list:
        log.info("Loading iconized dividers")
        config = self.config

        csv_path = self.get_path('iconized.csv')
        dividers = []

        with open(csv_path) as csvfile:
            reader = csv.reader(csvfile)
            next(reader)
            for row in reader:
                divider = IconizedDivider(config, row)
                dividers.append(divider)
        return dividers



class HeroDivider(Divider):
    def __init__(self, config, row: list[str]):
        super().__init__(row[1], config)
        self.section   = 'heroes'
        self.expansion = int(row[0])
        self.name      = row[1]
        self.colors    = [c.strip() for c in row[2].split('+')]
        log.debug(f"Creating HeroDivider: {self.name} (expansion={self.expansion}, {'+'.join(self.colors)})")


    def f__init__(self, title: str, width: float, height: float, top: float,
                 bg_top: str, bg_bottom: str, foreground: str,
                 expansion: int, colors: list[str]):
        super().__init__(title, width, height, top,
                         bg_top, bg_bottom, foreground)
        self.expansion = expansion
        self.colors    = colors
        # for the hero color circles
        self.radius    = 1.5 * mm
        self.right     = 2.0 * mm
        self.padding   = 1.5 * mm
        self.stroke    = 0.5

    # -- Public methods

    def draw(self, c: canvas.Canvas, x: float, y: float):
        """Draw the divider on the given canvas at the specified position.

        Args:
            c: the canvas to draw on
            x: the bottom-left x coordinate of the divider
            y: the bottom-left y coordinate of the divider
        """
        super().draw(c, x, y)
        self._draw_expansion_icon(c, x, y)
        self._draw_hero_circles(c, x, y)


    # -- Private methods

    def _draw_expansion_icon(self, c: canvas.Canvas, x: float, y: float):
        """Draw the expansion icon at the top-left of the divider.

        Args:
            c: the canvas to draw on
            x: the bottom-left x coordinate of the divider
            y: the bottom-left y coordinate of the divider
        """
        config    = self.config

        # load image and get its size
        directory = config.directory
        icondir   = directory / "icons"
        path      = icondir / f"exp{self.expansion}.png"
        reader = ImageReader(path)
        iw, ih = reader.getSize()  # (width, height) in pixels

        # compute scaled size
        padding_x = float(config.get('heroes', 'expansion', 'padding_x')) * mm
        padding_y = float(config.get('heroes', 'expansion', 'padding_y')) * mm
        scale = (self.top - padding_y*2) / ih
        iw_scaled = iw * scale
        ih_scaled = ih * scale

        # overlay image with transparency
        x += padding_x
        y += self.height + padding_y
        c.drawImage(path, x, y, width=iw_scaled, height=ih_scaled, mask="auto")


    def _draw_hero_circles(self, c: canvas.Canvas, x: float, y: float):
        """Draw colored circles representing the hero colors at the top-right
        of the divider.

        Args:
            c: the canvas to draw on
            x: the bottom-left x coordinate of the divider
            y: the bottom-left y coordinate of the divider
        """
        # add circles for each hero color
        config    = self.config
        padding_x = float(config.get('heroes', 'circles', 'padding_x')) * mm
        padding_y = float(config.get('heroes', 'circles', 'padding_y')) * mm
        radius    = float(config.get('heroes', 'circles', 'radius')) * mm
        stroke    = float(config.get('heroes', 'circles', 'stroke')) * mm
        y         = y + self.height + self.top / 2
        x         = x + self.width - padding_x - radius
        c.setLineWidth(stroke)
        c.setStrokeColor(colors.black)
        for color in reversed(self.colors):
            color = config.as_color(color)
            c.setFillColor(color)
            c.circle(x, y, radius, stroke=1, fill=1)
            x -= radius * 2 + padding_y

class IconizedDivider(Divider):
    def __init__(self, config, row: list[str]):
        super().__init__(row[2], config)
        self.section   = 'iconized'
        self.icon      = row[0]
        self.bg_top    = row[1]
        log.debug(f"Creating IconizedDivider: {self.title} ({self.icon}, {self.bg_top})")

    # -- Public methods

    def draw(self, c: canvas.Canvas, x: float, y: float):
        """Draw the divider on the given canvas at the specified position.

        Args:
            c: the canvas to draw on
            x: the bottom-left x coordinate of the divider
            y: the bottom-left y coordinate of the divider
        """
        super().draw(c, x, y)
        self._draw_icon(c, x, y)


    # -- Private methods
    #
    def _draw_icon(self, c: canvas.Canvas, x: float, y: float):
        """Draw the icon at the top-left of the divider.

        Args:
            c: the canvas to draw on
            x: the bottom-left x coordinate of the divider
            y: the bottom-left y coordinate of the divider
        """
        config    = self.config

        # load image and get its size
        directory = config.directory
        icondir   = directory / "icons"
        path      = icondir / f"{self.icon}.png"
        reader = ImageReader(path)
        iw, ih = reader.getSize()  # (width, height) in pixels

        # compute scaled size
        padding_x = float(config.get('iconized', 'icon', 'padding_x')) * mm
        padding_y = float(config.get('iconized', 'icon', 'padding_y')) * mm
        scale = (self.top - padding_y*2) / ih
        iw_scaled = iw * scale
        ih_scaled = ih * scale

        # overlay image with transparency
        left_x  = x + padding_x
        right_x = x + self.width - padding_x - iw_scaled
        y += self.height + padding_y
        c.drawImage(path, left_x, y, width=iw_scaled, height=ih_scaled, mask="auto")
        c.drawImage(path, right_x, y, width=iw_scaled, height=ih_scaled, mask="auto")

