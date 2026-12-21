"""Re-theme a stored white-background matplotlib PNG into the X1 -dark / -light pair (plotstyle tokens)
without re-running the simulation behind it (for record figures whose model code has moved on).

    python -I redesign/site/retheme_png.py <in.png>   ->  <in>-dark.png and <in>-light.png beside it

Each pixel is un-blended from white: alpha = 1 - min(r,g,b)/255, colour = (p - (1-alpha)*255)/alpha.
Grey pixels (text, axes, grid) take the theme ink (plotstyle TOKENS fg); coloured pixels (data series) keep
their un-blended colour, so the data drawn is unchanged; the background becomes transparent.
"""
import os, sys
import numpy as np
from PIL import Image
# ink colours copied from plotstyle.TOKENS (fg); plotstyle is not imported so this runs without matplotlib
TOKENS = {'dark': {'fg': '#E6EAF0'}, 'light': {'fg': '#121619'}}


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def retheme(src):
    p = np.asarray(Image.open(src).convert('RGB'), float)
    a = 1.0 - p.min(axis=2) / 255.0
    c = np.where(a[..., None] > 1e-3, (p - (1 - a[..., None]) * 255.0) / np.maximum(a[..., None], 1e-3), 0)
    sat = c.max(axis=2) - c.min(axis=2)
    grey = sat < 40
    base = os.path.splitext(src)[0]
    for theme in ('dark', 'light'):
        ink = hexrgb(TOKENS[theme]['fg'])
        out = c.copy(); out[grey] = ink
        img = np.dstack([np.clip(out, 0, 255), np.clip(a * 255, 0, 255)]).astype(np.uint8)
        Image.fromarray(img, 'RGBA').save('%s-%s.png' % (base, theme))
        print('wrote %s-%s.png' % (base, theme))


if __name__ == '__main__':
    for f in sys.argv[1:]:
        retheme(f)
