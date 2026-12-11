
import os
from pathlib import Path

from matplotlib import font_manager as fm
import matplotlib as mpl
from matplotlib import rc

FONT_DIR = Path(__file__).parent / "fonts"

def apply_style():
#     fm.fontManager.addfont(str(FONT_PATH))
#     mpl.rcParams["font.family"] = "Helvetica"
    # just use helvetica if available, otherwise fall back to sans-serif
    for path in [*FONT_DIR.glob("*.ttf"), *FONT_DIR.glob("*.otf")]:
        fm.fontManager.addfont(str(path))
    mpl.rcParams["font.family"] = "sans-serif"
    mpl.rcParams["font.sans-serif"] = [
        "Helvetica", "Arial", "Liberation Sans", "TeX Gyre Heros", "DejaVu Sans",
    ]