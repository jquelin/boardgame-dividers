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

import configparser
from pathlib import Path
from importlib import resources
from reportlab.lib import colors
from reportlab.lib.units import mm

from bg_dividers.logger import log

class Config:
    def __init__(self, file: Path):
        log.info('Loading configuration')
        log.debug(f'Game configuration file: {file}')

        # Read configuration
        config = configparser.ConfigParser()
        config.read(file)
        self.config = config

        # Store important paths
        self.bgdir   = file.parent
        self.basedir = self.bgdir.parent.parent

        # Extract important information
        self._parse_dimensions()
        self._parse_layout()

    # -- Private methods

    def _extract_dimension(self, config, key: str):
        """Extract a dimension from configuration. It is stored both in
        millimeters and in points.

        Args:
            config: the configuration section
            key:    the dimension key
        """
        # read value in millimeters, and convert
        value_mm = config.getint(key)
        value    = value_mm * mm
        setattr(self, f'{key}_mm', value_mm)
        setattr(self, key, value)
        log.debug(f'Dimension: {key}={value_mm} ({value})')


    def _parse_dimensions(self):
        """Read dimensions from configuration."""
        dimensions = self.config['dimensions']
        for key in ['width', 'height', 'top']:
            self._extract_dimension(dimensions, key)

    def _parse_layout(self):
        """Read layout from configuration."""
        layout = self.config['layout']
        self.orientation = layout['orientation']
        log.debug(f'Layout: orientation={self.orientation}')
        for key in ['margin_x', 'margin_y']:
            self._extract_dimension(layout, key)

    # -- Public methods

    def as_color(self, color):
        """Convert a color name or hex code to a ReportLab color.

        Args:
            color: the color name or hex
        Returns:
            the ReportLab color object
        """

        if color[0] != '#':
            color = self.config['colors'][color]
        return colors.HexColor(color)


    def get(self, *args):
        """Get a configuration value.

        Args:
            section    : the configuration section
            subsection : the configuration subsection (optional)
            key        : the configuration key
        Returns:
            the configuration value as a string
        """
        # parse arguments
        if len(args) == 2:
            where, key = args
        elif len(args) == 3:
            section, subsection, key = args
            where = f'{section}.{subsection}'
        else:
            raise ValueError('Invalid number of arguments for get()')

        try:
            value = self.config[where][key]
        except KeyError as e:
            log.error(f'Configuration key not found: [{where}] / {key}')
            raise e

        # if value starts with an integer, return as float
        if value[0].isdigit():
            log.debug(f'Configuration: [{where}] {key}={value} (float)')
            return float(value)
        log.debug(f'Configuration: [{where}] {key}={value} (string)')
        return value
