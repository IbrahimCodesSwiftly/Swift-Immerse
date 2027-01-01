from config.config import config
from .full_screen import process as full_screen
from .ambient_edge import process as ambient_edge

MODES = {
    "full_screen": full_screen,
    "ambient_edge": ambient_edge,
}

def process(frame):
    '''Run whichever mode is currently selected.'''
    return MODES[config["mode"].lower()](frame)