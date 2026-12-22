"""s13: measured rebuild time of each refresh target (demo topic 4, T-129).

Source: tools/refresh_stamps.json, field `secs` (the last measured build of each target, written by
tools/refresh.py). Targets with no measured build (film, sims: run by hand) are left out and named
in the footnote. Run from the repo root:
    python redesign/showcase/concept-a/highlights/make_s13_refresh_times.py
"""
import json
import pathlib
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('.')
stamps = json.loads((root / 'tools' / 'refresh_stamps.json').read_text(encoding='utf-8'))
rows, manual = [], []
for name, s in stamps.items():
    if not isinstance(s, dict):
        continue
    if s.get('history'):
        rows.append((name, float(s['secs']), s.get('at', '')))
    else:
        manual.append(name)
rows.sort(key=lambda r: r[1])
latest = max(r[2] for r in rows)
total = sum(r[1] for r in rows)


def fmt(sec):
    return '%.1f min' % (sec / 60) if sec >= 90 else '%d s' % round(sec)


INK, MUTED, BAR, GRID = '#1b1f24', '#5b6470', '#2f6fb0', '#e3e6ea'
fig, ax = plt.subplots(figsize=(10, 6.4), dpi=160)
names = [r[0] for r in rows]
mins = [r[1] / 60 for r in rows]
ax.barh(names, mins, color=BAR, height=0.62)
for y, r in enumerate(rows):
    ax.text(r[1] / 60 + 0.5, y, fmt(r[1]), va='center', ha='left', fontsize=9, color=INK)
ax.set_xlim(0, max(mins) * 1.14)
ax.set_xlabel('Last measured rebuild, minutes', color=MUTED, fontsize=10)
ax.tick_params(axis='y', length=0, labelsize=9.5, colors=INK)
ax.tick_params(axis='x', labelsize=9, colors=MUTED)
ax.xaxis.grid(True, color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
for side in ('top', 'right', 'left'):
    ax.spines[side].set_visible(False)
ax.spines['bottom'].set_color(GRID)
fig.suptitle('Rebuilding every output from the design: measured time per target',
             x=0.02, ha='left', fontsize=13, color=INK, fontweight='bold')
ax.set_title('%d targets, %.0f min in total when all are rebuilt one after another. '
             'A change rebuilds only the targets that depend on it.' % (len(rows), total / 60),
             loc='left', fontsize=9.5, color=MUTED, pad=10)
fig.text(0.02, 0.012,
         'Measured: tools/refresh_stamps.json, last build of each target, read %s. Not shown (run by hand, '
         'no measured build in the stamps): %s.' % (latest, ', '.join(sorted(manual)) or 'none'),
         fontsize=8, color=MUTED, ha='left')
fig.tight_layout(rect=(0, 0.035, 1, 0.95))
out = root / 'redesign' / 'showcase' / 'concept-a' / 'highlights' / 's13-refresh-measured-times.png'
fig.savefig(out)
print(out, len(rows), 'targets', '%.1f min total' % (total / 60), 'manual:', manual)
