"""One matplotlib style for every plot that feeds the Explorer (X1, 2026-12-02).

    import plotstyle                      # (put redesign/site on sys.path)
    def build():                          # draw the figure with plain plt calls; no hard-coded colours
        fig, ax = plt.subplots(); ...; return fig
    plotstyle.save(build, '/path/name')   # -> name-dark.png and name-light.png, transparent, dpi 130 unless told

Colours are the Explorer tokens (redesign/site/site.css; the Explorer pages use the same ink / rule roles):
  light  :root block, site.css lines 97-114   --fg #121619 (109), --fg-2 #4B5563 (110), --fg-3 #6B7280 (111),
         --line-2 #CBD2DB (106), --line-3 #9AA4B1 (107), --accent #1F5FC7 (114)
  dark   site.css lines 134-139 (media query) and 151-156 ([data-theme=dark]):
         --fg #E6EAF0, --fg-2 #A7B0BD, --fg-3 #8891A0, --line-2 #313A46, --line-3 #4B5563, --accent #6EA8FE
Series cycle: the validated dataviz categorical 1-4 of redesign/qp/A/structures/fea_arm_figs.py SERIES (line 27),
extended with the three further hues below for plots that need more than four series.
Font: IBM Plex Sans if installed (it is the site font), else the fallbacks in FONTS.
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from cycler import cycler

TOKENS = {
    'light': dict(fg='#121619', fg2='#4B5563', fg3='#6B7280', line2='#CBD2DB', line3='#9AA4B1', accent='#1F5FC7'),
    'dark':  dict(fg='#E6EAF0', fg2='#A7B0BD', fg3='#8891A0', line2='#313A46', line3='#4B5563', accent='#6EA8FE'),
}
SERIES = ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#8a5cd0', '#d0488a', '#4aa8c0']
FONTS = ['IBM Plex Sans', 'Segoe UI', 'Helvetica', 'Arial', 'DejaVu Sans']
DPI = 130
THEMES = ('dark', 'light')


_cur = ['light']


def tok(theme=None):
    """Token dict for a theme (default: the one last passed to apply())."""
    return TOKENS[theme or _cur[0]]


def apply(theme):
    """Set matplotlib rcParams for 'dark' or 'light'."""
    t = TOKENS[theme]; _cur[0] = theme
    plt.rcdefaults()
    matplotlib.rcParams.update({
        'figure.facecolor': 'none', 'axes.facecolor': 'none', 'savefig.facecolor': 'none',
        'savefig.edgecolor': 'none', 'savefig.transparent': True, 'figure.dpi': 100,
        'text.color': t['fg'], 'axes.labelcolor': t['fg2'], 'axes.titlecolor': t['fg'],
        'axes.edgecolor': t['line3'], 'xtick.color': t['fg3'], 'ytick.color': t['fg3'],
        'xtick.labelcolor': t['fg3'], 'ytick.labelcolor': t['fg3'],
        'grid.color': t['line2'], 'grid.linewidth': 0.6, 'axes.grid': False,
        'legend.frameon': False, 'legend.labelcolor': t['fg2'],
        'axes.prop_cycle': cycler(color=SERIES),
        'font.family': 'sans-serif', 'font.sans-serif': FONTS,
        'axes.spines.top': False, 'axes.spines.right': False,
        'figure.titlesize': 11, 'figure.titleweight': 'bold',
    })


def save(fig_or_builder, path_without_ext, dpi=DPI):
    """Write <path>-dark.png and <path>-light.png. Pass a zero-argument function that draws and returns the
    figure (called once per theme after apply()); a ready figure is accepted too but is then drawn in whatever
    theme was active when it was built."""
    os.makedirs(os.path.dirname(os.path.abspath(path_without_ext)), exist_ok=True)
    out = []
    for th in THEMES:
        apply(th)
        fig = fig_or_builder() if callable(fig_or_builder) else fig_or_builder
        p = '%s-%s.png' % (path_without_ext, th)
        fig.savefig(p, dpi=dpi, transparent=True)
        plt.close(fig); out.append(p)
    return out
