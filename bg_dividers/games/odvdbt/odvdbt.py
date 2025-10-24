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

        dividers = []
        print("Creating dividers")

        print("  - Heroes: ", end='')
        for expansion, name, colors in self.data["heroes"]:
            print('.', end='', flush=True)
            div = Divider(title=name, width=width, height=height, top=top)
            dividers.append(div)
        print()

        return dividers





class ODVDBTDivider(Divider):
    def __init__(self, title: str, width: float, height: float):
        self.title  = title
        self.width  = width
        self.height = height

    def render(self, canvas):
        # Placeholder for rendering logic specific to ODVDBT
        pass
