"""make_hangar_film_index.py - writes the two lists the hangar's film and pictures pages read:
../dbf-hangar/viewer/film/concept-a.json and ../dbf-hangar/viewer/pictures/concept-a.json.

    python -I redesign/site/make_hangar_film_index.py [VIEWER_DIR]

Pictures: the first 15 lightbox pictures of redesign/site/app.html (the current-design renders), captions as written there.

Source: redesign/showcase/concept-a/animation/a-build.json (written by render_build_a.py: stages, steps, frames, fps).
The clips themselves stay in this repo and are streamed from its public page (BASE); nothing is copied.
Short stage names are the ones the team reel uses (redesign/site/reel/reel.js, `stages`).
"""
import html, io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'showcase', 'concept-a', 'animation', 'a-build.json')
BASE = 'https://davinciucberkeley-collab.github.io/DBF-Combined/redesign/site/assets/animation/'
SHORT = ['Wing core and spar', 'Cage frame, motors, props', 'Raceways, pack tray, dampers', 'Fin ribs and fairings', 'Elevons and balance strips',
         'Fins: fairings, blocks, tubes', 'Landing feet', 'Servos, pushrods, horns', 'Avionics: pitot, ESC, FC', 'Pack, strap, bay cover']


GROUPS = (('Whole aircraft', 7), ('Close up', 8))


def pictures():
    page = io.open(os.path.join(HERE, 'app.html'), encoding='utf-8').read()
    found = re.findall(r'data-lightbox="(assets/renders/a-[^"?]+)(?:\?[^"]*)?" data-caption="([^"]*)"', page)
    assert len(found) == sum(n for _, n in GROUPS), 'render count changed: %d' % len(found)
    out, k = [], 0
    for group, n in GROUPS:
        for src, cap in found[k:k + n]:
            cap = html.unescape(cap)
            out.append(dict(group=group, src=src[len('assets/'):], title=re.split(r'[:.(,]', cap)[0].strip(), caption=cap))
        k += n
    return out


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    io.open(path, 'w', encoding='utf-8', newline='\n').write(json.dumps(obj, indent=1, ensure_ascii=False) + '\n')


def main():
    viewer = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'dbf-hangar', 'viewer')
    d = json.load(io.open(SRC, encoding='utf-8'))
    fps = d['fps']
    assert len(d['stages']) == len(SHORT), 'stage count changed: update SHORT from reel.js'
    stages = [dict(n=s['n'], title=SHORT[i], detail=s['title'], steps=len(s['steps']), seconds=round((s['frames'][1] - s['frames'][0] + 1) / fps, 1),
                   start=round(s['frames'][0] / fps, 1), clip='build/a-stage-%02d.mp4' % s['n'], poster='build/a-stage-%02d.webp' % s['n']) for i, s in enumerate(d['stages'])]
    idx = dict(design='concept-a-reborn', base=BASE, source='DBF-Combined redesign/showcase/concept-a/animation/a-build.json',
               build=dict(title='Build film', clip='build/a-build.mp4', poster='build/a-build-poster.webp', seconds=round(d['seconds'], 1), steps=len(d['steps']), stages=stages),
               flight=dict(title='Flight film', clip='a-how-it-flies.mp4', poster='a-poster.webp', note='Phase timing is illustrative.'))
    write(os.path.join(viewer, 'film', 'concept-a.json'), idx)
    pics = pictures()
    write(os.path.join(viewer, 'pictures', 'concept-a.json'), dict(design='concept-a-reborn', base=BASE.replace('animation/', ''), source='DBF-Combined redesign/site/app.html', pictures=pics))
    print('film: %d stages, %d steps, %.1f s; pictures: %d' % (len(stages), idx['build']['steps'], idx['build']['seconds'], len(pics)))


if __name__ == '__main__':
    sys.exit(main())
