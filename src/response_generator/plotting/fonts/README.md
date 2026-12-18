# Fonts

Figures from the pipeline use Helvetica (see `apply_style()` in
`../config_plot.py`). Helvetica is a commercial typeface and its licence
does not allow redistribution, so the font files are not included in
this repository.

## Using Helvetica

Put your own licensed Helvetica files in this folder, e.g.

    Helvetica.ttf
    Helvetica-Bold.ttf
    Helvetica-Oblique.ttf
    Helvetica-BoldOblique.ttf

Any `.ttf` or `.otf` files here are registered with matplotlib when
`apply_style()` runs. Files in this folder are ignored by git.

## Without Helvetica

`apply_style()` falls back to the first available of Arial,
Liberation Sans, TeX Gyre Heros, and DejaVu Sans (always available
with matplotlib).