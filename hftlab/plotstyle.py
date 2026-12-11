"""Shared matplotlib style for the notebooks and course figures.

    from hftlab.plotstyle import use, BLUE, RED, GREY, INK
    use()
"""
from __future__ import annotations

INK, BLUE, RED, GREY, LIGHT, TINT = "#14110f", "#1d2bd8", "#d81e5b", "#8a8f98", "#e6e8f0", "#eef0fb"


def use() -> None:
    import logging

    import matplotlib
    import matplotlib.pyplot as plt
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)  # glyph-fallback noise
    plt.rcParams.update({
        "font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "axes.titlesize": 11,
        "axes.titleweight": "semibold", "axes.titlelocation": "left",
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GREY,
        "axes.grid": True, "grid.color": LIGHT, "grid.linewidth": 0.8, "axes.axisbelow": True,
        "legend.frameon": False, "figure.figsize": (7.2, 3.2), "figure.dpi": 110,
        "axes.prop_cycle": matplotlib.cycler(color=[BLUE, RED, GREY, INK]),
    })
