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
from reportlab.graphics.shapes import Circle, Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm

from bg_dividers.base import Boardgame, Divider

class ODVDBT(Boardgame):
    short_name = "odvdbt"
    full_name = "Ordre de Veiel - Deck Building Tactique"

    def generate(self):
        print(f"Generating dividers for: {self.full_name}\n")

        filename = "out.pdf"

        margin_x = 10 * mm
        margin_y = 10 * mm

        c = canvas.Canvas(filename, pagesize=A4)
        page_width, page_height = A4

        nb_rows = int((page_height - 2*margin_y) / self.div_height)
        nb_cols = int((page_width  - 2*margin_x) / self.div_width)
        print(f"Fitting {nb_cols} x {nb_rows} dividers per page")

        current_x = margin_x
        current_y = page_height - margin_y
        for divider in self.get_dividers():
            d = divider.render()
            renderPDF.draw(d, c, current_x, current_y - d.height)

            current_x += self.div_width
            if current_x + self.div_width > page_width - margin_x:
                current_x = margin_x
                current_y -= d.height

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
        for expansion, name, colors in self.data["heroes"]:
            print('.', end='', flush=True)
            expansion = int(expansion)
            colors    = [config_colors[c] for c in colors.split('+')]
            div = HeroDivider(
                title=name, width=width, height=height, top=top,
                expansion=expansion, colors=colors)
            dividers.append(div)
        print()

        return dividers



class HeroDivider(Divider):

    def __init__(self, title: str, width: float, height: float, top: float,
                 expansion: int, colors: list[str]):
        super().__init__(title, width, height, top)
        self.expansion = expansion
        self.colors    = colors
        # for the hero color circles
        self.radius    = 1.5 * mm
        self.right     = 2.0 * mm
        self.padding   = 1.5 * mm
        self.stroke    = 0.5

    def render(self) -> Drawing:
        d = super().render()
        d = self._add_hero_circles(d)
        d = self._add_expansion_icon(d)
        return d


    def _add_expansion_icon(self, d: Drawing) -> Drawing:
        path = __file__.rsplit('/', 1)[0] + f"/icons/exp{self.expansion}.png"

        reader = ImageReader(path)
        iw, ih = reader.getSize()  # (width, height) in pixels

        scale = min((self.width-self.padding*2)/iw,
                    (self.height-self.padding*2)/ih)
        iw_scaled = iw * scale
        ih_scaled = ih * scale

        x = (self.width - iw_scaled) / 2
        y = (self.height - ih_scaled) / 2
        img = Image(x, y, iw_scaled, ih_scaled, path)
        d.add(img)
        return d

    def _add_hero_circles(self, d: Drawing) -> Drawing:
        # add circles for each hero color
        y = self.height + self.top / 2
        x = self.width - self.right - self.radius
        for color in reversed(self.colors):
            circle = Circle(
                x, y, self.radius,
                fillColor=color,
                strokeColor=colors.black,
                strokeWidth=self.stroke,
            )
            d.add(circle)
            x -= self.radius * 2 + self.padding

        return d
