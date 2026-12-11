
import os
from pathlib import Path

from matplotlib import font_manager as fm
import matplotlib as mpl
from matplotlib import rc

FONT_PATH = Path(__file__).parent / "fonts" / "Helvetica.ttf"

def apply_style():
    fm.fontManager.addfont(str(FONT_PATH))
    mpl.rcParams["font.family"] = "Helvetica"