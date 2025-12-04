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

import colorlog
import logging

# create our logger
log = colorlog.getLogger('bg_dividers')

# add the color console handler
colors = colorlog.default_log_colors
colors['DEBUG'] = 'blue'
#colors['INFO']  = 'white'
formatter = colorlog.ColoredFormatter(
    '%(log_color)s%(asctime)s %(levelname)s %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    log_colors=colors
)
handler = colorlog.StreamHandler()
handler.setFormatter(formatter)
log.addHandler(handler)

# set default log level
log.setLevel(logging.DEBUG)

