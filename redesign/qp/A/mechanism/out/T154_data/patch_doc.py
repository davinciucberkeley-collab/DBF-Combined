import os
D = 'C:/Users/dillo/Downloads/Berkeley/Fall/Capstone/DBF-Combined/'
p = D + 'docs/integration/davinci-native-rebuild.md'
s = open(p, encoding='utf-8').read()
S = " (superseded 2026-12-08, see section 9)"
reps = [
 ("**Not yet proven.** No native solid has compiled, so no volume or bbox has been measured.", "."),
 ("- Steps 3 and 4 (limits, parametric link, concept A part set, comparison table) were **not run**.", "."),
 ("| A solid compiled and measured within 1 % | **NOT achieved** (plane syntax unknown) |", None),
 ("Whether `rect(10, 20)` and `circle(5)` are valid sketch calls is **unknown**: the compiler stops at the plane first.", "."),
 ("**Not run.** It depends on a first compiled solid.", None),
 ("Find the plane spelling. Any of these", None),
]
for a, tail in reps:
    assert a in s, a
    if a.startswith("| A solid"):
        b = a[:-2] + S + " |"
    elif a.startswith("**Not run.**"):
        b = "**Not run**" + S + ". It depends on a first compiled solid."
    elif a.startswith("Find the"):
        b = "Find the plane spelling" + S + ". Any of these"
    else:
        b = a[:-1] + S + "."
    s = s.replace(a, b, 1)
sec = open(D + 'redesign/qp/A/mechanism/out/T154_data/section9.md', encoding='utf-8').read()
if '## 9. 2026-12-08' not in s:
    s = s.rstrip('\n') + '\n' + sec
open(p, 'w', encoding='utf-8').write(s)
print('ok')
