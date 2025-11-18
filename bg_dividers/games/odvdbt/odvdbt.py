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

from reportlab.pdfgen import canvas
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Circle, Drawing, Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader

from bg_dividers.base import Boardgame, Divider

class ODVDBT(Boardgame):
    short_name = "odvdbt"
    full_name = "Ordre de Veiel - Deck Building Tactique"

    def generate(self):
        print(f"Generating dividers for: {self.full_name}\n")

        filename = "out.pdf"

        margin_x = 10 * mm
        margin_y = 15 * mm

        c = canvas.Canvas(filename, pagesize=A4)
        page_width, page_height = A4

        nb_rows = int((page_height - 2*margin_y) / self.div_height)
        nb_cols = int((page_width  - 2*margin_x) / self.div_width)
        print(f"Fitting {nb_cols} x {nb_rows} dividers per page")

        current_x = margin_x
        current_y = page_height - margin_y
        for divider in self.get_dividers():
            divider.draw(c, current_x, current_y - divider.height)

            current_x += self.div_width
            if current_x + self.div_width > page_width - margin_x:
                current_x = margin_x
                current_y -= divider.height

            if current_y - self.div_height < margin_y:
                current_x = margin_x
                current_y = page_height - margin_y
                c.showPage()
        c.showPage()  # end current page
        c.save()      # write the PDF to disk
        print(f"✅ PDF saved to {filename}")


    def get_dividers(self):
        width  = self.config["width"]  * mm
        height = self.config["height"] * mm
        top    = self.config["top"]    * mm

        config_colors = self.config["colors"]
        dividers = []
        print("Creating dividers")

        print("  - Heroes: ", end='')
        config = self.data["heroes"]["config"]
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



class HeroDivider(Divider):

    def __init__(self, title: str, width: float, height: float, top: float,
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

    def draw(self, c: canvas.Canvas, x: float, y: float):
        super().draw(c, x, y)
        self._draw_expansion_icon(c, x, y)
        self._draw_hero_circles(c, x, y)

    def _draw_expansion_icon(self, c: canvas.Canvas, x: float, y: float):
        path = __file__.rsplit('/', 1)[0] + f"/icons/exp{self.expansion}.png"

        reader = ImageReader(path)
        iw, ih = reader.getSize()  # (width, height) in pixels
        scale = (self.top - self.padding*2) / ih
        iw_scaled = iw * scale
        ih_scaled = ih * scale

        # overlay image with transparency
        x += self.padding
        y += self.height +self.padding
        c.drawImage(path, x, y, width=iw_scaled, height=ih_scaled, mask="auto")

    def _draw_hero_circles(self, c: canvas.Canvas, x: float, y: float):
        # add circles for each hero color
        y = y + self.height + self.top / 2
        x = x + self.width - self.right - self.radius
        c.setLineWidth(0.5)
        c.setStrokeColor(colors.black)
        for color in reversed(self.colors):
            c.setFillColor(color)
            c.circle(x, y, self.radius,
                     stroke=1, fill=1,
                     )
            x -= self.radius * 2 + self.padding

