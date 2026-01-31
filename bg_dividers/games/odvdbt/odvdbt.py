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
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import getAscent, getDescent, stringWidth
from reportlab.platypus import Paragraph


from bg_dividers.base import Boardgame, Divider
from bg_dividers.logger import log


# -- Constants
STAR_FULL  = "\u2605"
STAR_EMPTY = "\u2606"


# -- Classes

class ODVDBT(Boardgame):
    """Boardgame subclass for "Ordre de Veiel - Deck Building Tactique"."""

    short_name = "odvdbt"
    aliases    = ["ordre-de-veiel", "veiel"]
    full_name  = "Ordre de Veiel - Deck Building Tactique"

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
        dividers.extend(self._load_csv('heroes.csv', HeroDivider))
        dividers.extend(self._load_csv('colorized.csv', ColorizedDivider))
        dividers.extend(self._load_csv('bosses.csv', BossDivider))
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


class ExpansionDivider(Divider):
    """A divider with the expansion icon drawn semi-transparently in the bottom
    part.

    The following attributes need to be set by subclasses:
        - section:   the configuration section
        - expansion: the expansion number
    """
    def draw(self, c: canvas.Canvas, x: float, y: float):
        """Draw the divider on the given canvas at the specified position.

        Args:
            c: the canvas to draw on
            x: the bottom-left x coordinate of the divider
            y: the bottom-left y coordinate of the divider
        """
        super().draw(c, x, y)
        self._draw_expansion_icon(c, x, y)

    # -- Private methods

    def _draw_expansion_icon(self, c: canvas.Canvas, x: float, y: float):
        """Draw the expansion icon in the bottom of the divider,
        semi-transparent.

        Args:
            c: the canvas to draw on
            x: the bottom-left x coordinate of the divider
            y: the bottom-left y coordinate of the divider
        """
        config    = self.config

        # load image and get its size
        icondir   = self.config.bgdir / "icons"
        path      = icondir / f"expansion-{self.expansion}.png"
        reader = ImageReader(path)
        iw, ih = reader.getSize()  # (width, height) in pixels

        # padding is a fraction of the divider size
        padding = config.get('expansion', 'padding')
        padding_x = self.width * padding
        padding_y = self.height * padding

        # compute scaled size
        scale_x = (self.width - padding_x*2) / iw
        scale_y = (self.height - padding_y*2) / ih
        scale   = min(scale_x, scale_y)
        iw_scaled = iw * scale
        ih_scaled = ih * scale

        # center it in the bottom area
        x = x + (self.width - iw_scaled) / 2
        y = y + (self.height - ih_scaled) / 2

        # overlay image with transparency
        alpha = config.get('expansion', 'alpha')
        c.saveState()
        c.setFillAlpha(alpha)
        c.setStrokeAlpha(alpha)
        c.drawImage(path, x, y, width=iw_scaled, height=ih_scaled, mask="auto")
        c.restoreState()


class BossDivider(ExpansionDivider):
    def __init__(self, config, row: list[str]):
        self.section   = 'bosses'
        expansion, name = row
        title = "{crown} Boss – " + name
        super().__init__(config, title)
        self.expansion = expansion
        log.debug(f"Creating boss divider: {self.title} (expansion {self.expansion})")


class ColorizedDivider(Divider):
    def __init__(self, config, row: list[str]):
        self.section    = 'colorized'
        super().__init__(config, row[2])
        self.bg_top     = config.as_color(row[0])
        self.foreground = config.as_color(row[1])
        log.debug(f"Creating colorized divider: {self.title} ({self.bg_top} / {self.foreground})")


class HeroDivider(ExpansionDivider):
    def __init__(self, config, row: list[str]):
        self.section   = 'heroes'
        # unpack row
        (expansion, name, colors, difficulty, c_range, attack, defense, support,
         control, description) = row

        # initialize base class
        title = '{shield-' + difficulty + '}' + "Héros – " + name
        super().__init__(config, title)

        self.expansion = expansion
        self.name      = name
        self.colors    = [c.strip() for c in colors.split('+')]
        log.debug(f"Creating hero divider: {self.name} (expansion={self.expansion}, {'+'.join(self.colors)})")

        self.stats = {
            'attaque': int(attack),
            'défense': int(defense),
            'soutien': int(support),
            'contrôle': int(control),
        }
        self.range       = c_range
        self.description = description


    # -- Public methods

    def draw(self, c: canvas.Canvas, x: float, y: float):
        """Draw the divider on the given canvas at the specified position.

        Args:
            c: the canvas to draw on
            x: the bottom-left x coordinate of the divider
            y: the bottom-left y coordinate of the divider
        """
        super().draw(c, x, y)
        self._draw_hero_circles(c, x, y)
        self._draw_hero_stats(c, x, y)
        self._draw_hero_description(c, x, y)


    # -- Private methods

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
        padding_x = config.get('heroes', 'circles', 'padding_x') * mm
        padding_y = config.get('heroes', 'circles', 'padding_y') * mm
        radius    = config.get('heroes', 'circles', 'radius') * mm
        stroke    = config.get('heroes', 'circles', 'stroke') * mm
        y         = y + self.height + self.top / 2
        x         = x + self.width - padding_x - radius
        c.setLineWidth(stroke)
        c.setStrokeColor(colors.black)
        for color in reversed(self.colors):
            color = config.as_color(color)
            c.setFillColor(color)
            c.circle(x, y, radius, stroke=1, fill=1)
            x -= radius * 2 + padding_y

    def _draw_hero_description(self, c: canvas.Canvas, x: float, y: float):
        """Draw the hero description as a paragraph at the bottom of the divider.

        Args:
            c: the canvas to draw on
            x: the bottom-left x coordinate of the divider
            y: the bottom-left y coordinate of the divider
        """
        config = self.config

        styles = getSampleStyleSheet()
        style  = styles["Normal"]
        style.textColor = config.as_color('grey_medium')
        style.alignment = 4  # justified
        text   = self.description
        p      = Paragraph(text, style)

        width  = config.get('heroes', 'description', 'width') * mm
        height = config.get('heroes', 'description', 'height') * mm
        p.wrapOn(c, width, height)

        padx = config.get('heroes', 'description', 'padding_x') * mm
        pady = config.get('heroes', 'description', 'padding_y') * mm
        pos_x = x + padx
        pos_y = y + self.height - pady - p.height
        p.drawOn(c, x=pos_x, y=pos_y)


    def _draw_hero_stats(self, c: canvas.Canvas, x: float, y: float):
        """Draw the hero stats (attack, defense, support, control)
        as icons with numbers below the title.

        Args:
            c: the canvas to draw on
            x: the bottom-left x coordinate of the divider
            y: the bottom-left y coordinate of the divider
        """
        config = self.config

        font_name = self.config.get('font', 'name')
        font_size = self.config.get('heroes', 'stats', 'font_size')
        ascent  = getAscent(font_name)  * font_size / 1000.0
        descent = getDescent(font_name) * font_size / 1000.0
        text_height = ascent - descent
        w_label = max([stringWidth(l, font_name, font_size) for l in self.stats.keys()])
        w_stars = stringWidth(STAR_FULL*5, font_name, font_size)
        star_size = stringWidth(STAR_FULL, font_name, font_size)

        pad_x = config.get('heroes', 'stats', 'padding_x') * mm
        pad_y = config.get('heroes', 'stats', 'padding_y') * mm
        x_stars = x + self.width - pad_x - w_stars
        x_label = x_stars - w_label
        y_pos = y + self.height - pad_y

        c.setFont(font_name, font_size)
        c.setFillColor(colors.black)

        # draw range
        c.drawString(x_label, y_pos, 'portée')
        icon = 'swords' if self.range == 'melee' else 'bow'
        icondir = self.config.bgdir / "icons"
        path    = icondir / f"{icon}.png"
        reader = ImageReader(path)
        iw, ih = reader.getSize()  # (width, height) in pixels
        # compute scaled size
        scale = text_height / ih
        iw_scaled = iw * scale
        ih_scaled = ih * scale
        c.drawImage(path, x_stars, y_pos, width=iw_scaled, height=ih_scaled, mask="auto")


        y_pos -= text_height + 2


        for label, note in self.stats.items():
            # draw label
            c.drawString(x_label, y_pos, label)

            # draw stars
            full = int(note/2)
            half = 1 if note % 2 else 0
            empty = 5 - full - half
            x = x_stars
            for _ in range(full):
                c.drawString(x, y_pos, STAR_FULL)
                x += star_size
            if half:
                # since half star \u2BEA is not widely supported, we draw a
                # full star and overlay half of it with a white rectangle
                c.drawString(x, y_pos,STAR_FULL)
                c.setFillColor(colors.white)
                c.rect(x + star_size * 0.5,
                    y_pos + descent,
                    star_size * 0.5,
                    text_height,
                    fill=1,
                    stroke=0
                )
                c.setFillColor(colors.black)
                c.drawString(x, y_pos, STAR_EMPTY)
                x += star_size
            for _ in range(empty):
                c.drawString(x, y_pos, STAR_EMPTY)
                x += star_size

            y_pos -= text_height + 2  # add small vertical spacing

