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

from bg_dividers.logger import log

class Config:
    def __init__(self, file: Path):
        log.info('Loading configuration')
        log.debug(f'Game configuration file: {file}')

        # Locate default configuration
        module_name = self.__module__.rsplit('.', 1)[0]
        default = Path(resources.files(module_name).joinpath('default.ini'))
        log.debug(f'Default configuration file: {default}')

        # Read configuration
        log.debug('Reading configuration files')
        config = configparser.ConfigParser()
        config.read([default, file])
        self.config = config

        # read dimensions
        dimensions = config['dimensions']
        for key in ['width', 'height', 'top']:
            val = dimensions.getint(key)
            setattr(self, key, val)
            log.debug(f'Dimension: {key}={val}')

        # read layout
        layout = config['layout']
        self.orientation = layout['orientation']
        log.debug(f'Layout: orientation={self.orientation}')
        for key in ['margin_x', 'margin_y']:
            val = layout.getint(key)
            setattr(self, key, val)
            log.debug(f'Layout: {key}={val}')
