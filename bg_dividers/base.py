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
from importlib import resources
from pathlib import Path
import re
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib import pagesizes
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import getAscent, getDescent
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


from bg_dividers.config import Config
from bg_dividers.logger import log


class Boardgame:
    """Base class for all boardgames."""

    def __init__(self, args):
        log.info(f'Initializing boardgame base class: {self.short_name}')
        self.args = args

        # fetch module and directory
        self.module    = self.__module__.rsplit('.', 1)[0]
        self.directory = Path(resources.files(self.module))
        self.basedir   = self.directory.parent.parent
        log.debug(f'Boardgame dir:  {self.directory}')
        log.debug(f'Base directory: {self.basedir}')

        # load configuration
        config_file = self.directory / 'config.ini'
        self.config = Config(config_file)

        # load fonts
        self._load_fonts()


    # -- Public methods

    def generate(self):
        """Generate the dividers for this boardgame."""
        log.info(f"Generating dividers for: {self.full_name}")

        filename = "out.pdf"

        config = self.config
        margin_x = config.margin_x
        margin_y = config.margin_y

        # determine page size
        wanted_size = self.config.get('layout', 'size')
        try:
            page_size = getattr(pagesizes, wanted_size)
        except AttributeError:
            log.error(f"Unsupported page size: {wanted_size}")
            raise ValueError(f"Unsupported page size: {wanted_size}")

        # apply orientation if needed
        wanted_orientation = self.config.get('layout', 'orientation')
        if wanted_orientation == 'landscape':
            page_size = pagesizes.landscape(page_size)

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


    def load_csv(self, filename: str, cls) -> list:
        """Load dividers from a CSV file.

        Args:
            filename: the name of the CSV file (relative to the bg directory)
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


    # -- Private methods

    def _load_fonts(self):
        """Load all fonts provided by the package."""
        fonts_dir = self.basedir / 'fonts'
        log.info('Loading fonts')
        for font_file in fonts_dir.glob('*.ttf'):
            font_name = font_file.stem
            log.debug(f'Loading font: {font_name} from {font_file}')
            pdfmetrics.registerFont(TTFont(font_name, str(font_file)))


class Divider:
    """Class representing a divider.

    The `config.ini` file should have a section matching `self.section`. It
    also relies on the following keys in that section:
        - bg_top: the background color of the top section
        - bg_bottom: the background color of the bottom section
        - foreground: the color of the title text and icons

    """

    # -- Constructor

    def __init__(self, config, title):
        self.title  = title
        self.config = config
        # load the colors
        bg_top     = config.get(self.section, 'bg_top')
        bg_bottom  = config.get(self.section, 'bg_bottom')
        foreground = config.get(self.section, 'foreground')
        self.bg_top     = config.as_color(bg_top)
        self.bg_bottom  = config.as_color(bg_bottom)
        self.foreground = config.as_color(foreground)


    # -- Magic methods

    def __getattr__(self, name: str):
        """Delegate attribute access to the underlying config."""
        return getattr(self.config, name)


    # -- Public methods

    def draw(self, c: canvas.Canvas, x: float, y: float):
        """Draw the divider frames.

        Args:
            c: the ReportLab canvas
            x: the x coordinate of the bottom-left corner
            y: the y coordinate of the bottom-left corner
        """
        log.debug(f'Drawing divider {self}')
        self._draw_frames(c, x, y)
        self._draw_title(c, x, y)


    # -- Private methods

    def _draw_frames(self, c: canvas.Canvas, x: float, y: float):
        """Draw the divider frames.

        Args:
            c: the ReportLab canvas
            x: the x coordinate of the bottom-left corner
            y: the y coordinate of the bottom-left corner
        """
        log.debug('Drawing divider frames')
        config = self.config
        w = config.width
        h = config.height
        t = config.top

        # initialize stroke
        border = colors.black
        c.setLineWidth(1)

        # First draw the bottom rectangle
        c.setFillColor(self.bg_bottom)
        c.rect(x, y, w, h, stroke=1, fill=1)

        # Then draw the top rectangle
        c.setFillColor(self.bg_top)
        c.rect(x, y + h, w, t, stroke=1, fill=1)


    def _draw_title(self, c: canvas.Canvas, x: float, y: float):
        """Draw the divider title.

        Args:
            c: the ReportLab canvas
            x: the x coordinate of the bottom-left corner
            y: the y coordinate of the bottom-left corner
        """
        log.debug('Drawing divider title')

        # split string in chunk separated by curly braces
        chunks = re.split(r'(\{.*?\})', self.title)
        # remove empty chunks
        chunks = [chunk for chunk in chunks if chunk.strip()]

        # draw chunks one by one
        used = 0
        for chunk in chunks:
            # check if chunk is a command (enclosed in curly braces)
            # supported commands are:
            # - {padx:val} to add horizontal padding of val mm
            # - {icon:icon_name} to add an icon (from the icons directory)
            if chunk[0] == '{' and chunk[-1] == '}':
                inside = chunk[1:-1]
                cmd, arg = re.split(r':', inside)
                if cmd == 'padx':
                    used += float(arg) * mm
                elif cmd == 'icon':
                    icon = arg.strip()
                    dx = self._draw_title_icon(c, x, y, used, icon)
                    used += dx
                else:
                    log.warning(f'Unknown command in title: {cmd}')

            else:
                # just a regular text chunk, draw it and update the used width
                dx = self._draw_title_text(c, x, y, used, chunk)
                used += dx


    def _draw_title_icon(self, c: canvas.Canvas, x: float, y: float,
                         dx: float, icon: str) -> float:
        """Draw an icon on the divider title.

        Args:
            c: the ReportLab canvas
            x: the x coordinate of the bottom-left corner
            y: the y coordinate of the bottom-left corner
            dx: the width already used by previous elements
            icon: the icon name
        Returns:
            the width used by the icon (including padding)
        """
        log.debug(f'Drawing icon: "{icon}"')

        # Load icon image
        path = self.bgdir / "icons" / f"{icon}.png"
        reader = ImageReader(path)
        iw, ih = reader.getSize()  # (width, height) in pixels

        # Compute scaled size. Given the height of the top section, we scale
        # only according to height, and compute the width accordingly.
        padx = self.config.get('icons', 'padding_x') * mm
        pady = self.config.get('icons', 'padding_y') * mm
        scale = (self.top - pady*2) / ih
        iw_scaled = iw * scale
        ih_scaled = ih * scale

        # overlay image with transparency
        x += dx + padx
        y += self.height + pady
        c.drawImage(path, x, y, width=iw_scaled, height=ih_scaled, mask="auto")

        # return width used
        return iw_scaled + padx*2


    def _draw_title_text(self, c: canvas.Canvas, x: float, y: float,
                         dx: float, text: str) -> float:
        """Draw some text on the divider title.

        Args:
            c: the ReportLab canvas
            x: the x coordinate of the bottom-left corner
            y: the y coordinate of the bottom-left corner
            dx: the width already used by previous elements
            text: the text to draw
        Returns:
            the width used by the text
        """
        log.debug(f'Drawing text: "{text}"')

        # Extract dimensions
        config = self.config
        w = config.width
        h = config.height
        t = config.top

        # Load font and compute text height
        font_name = self.config.get('font', 'name')
        font_size = self.config.get('font', 'size')
        ascent  = getAscent(font_name)  * font_size / 1000.0
        descent = getDescent(font_name) * font_size / 1000.0
        text_height = ascent - descent
        baseline_y = (h + t/2) - text_height / 2
        c.setFont(font_name, font_size)
        c.setFillColor(self.foreground)
        c.drawString(x + dx, y + baseline_y, text)

        # return width used
        text_width = pdfmetrics.stringWidth(text, font_name, font_size)
        return text_width
