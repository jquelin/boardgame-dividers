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

class Config:
    def __init__(self, file: Path):
        module_name = self.__module__.rsplit('.', 1)[0]
        default = Path(resources.files(module_name).joinpath('default.ini'))
        config = configparser.ConfigParser()
        config.read([default, file])
        print(config['layout']['orientation'])
        self.config = config

        # read dimensions
        self.width  = int(config['dimensions']['width'])
        self.height = int(config['dimensions']['height'])
        self.top    = int(config['dimensions']['top'])

        # read layout
        self.orientation = config['layout']['orientation']
