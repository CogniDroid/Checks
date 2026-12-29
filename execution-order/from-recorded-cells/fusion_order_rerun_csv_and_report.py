# Refers to: Before and Together: Execution Order in Stellar Resolution, section 3 (the tables this cell
# made).
# Kept verbatim from a recorded notebook cell (cell 271 of the session export, 27 Dec 2026).
# NOT standalone: it uses names that earlier cells left in memory. Kept so that the file it
# made (results/fusion_order_rerun.csv and the rerun report) has its code beside it. Paths are as they were then ('.cache/' = results/).

import csv
def sstar(C): return ' '.join(('' if p is None else p) + (t[0] + ('(' + ','.join(a if isinstance(a, str) else (a[0] if len(a) == 1 else a[0] + '(' + ','.join(a[1:]) + ')') for a in t[1:]) + ')' if len(t) > 1 else '')) for p, t in C[0])
with open('fusion_order_rerun.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['case', 'neutral_rays', 'A', 'M', 'B', 'competition', 'status_four_stars', 'clash', 'order_matters', 'verdict_differs', 'closed_result_exists', 'loop_status', 'loop_clash', 'loop_order_matters', 'loop_verdict_differs'])
    for i, c in enumerate(cases):
        for mode, res, kinds in (('inert', I4, kind_i), ('connecting', N4, kind_n)):
            o = res[i]; s = S.get(str(i)) if mode == 'inert' else None
            row = [i + 1, mode, sstar(c[0]), sstar(c[1]), sstar(c[2]), kinds[i], o['status']]
            row += ([any(x > 0 for x in o['fails']), not o['plain_keys_same'], not o['verdict_same'], o['closed_exists']] if o['status'] == 'judged' else ['', '', '', ''])
            if s and s['status'] == 'settled': row += ['settled', s['fails_any'], not s['plain_keys_same'], not s['verdict_same']]
            elif s: row += [s['status'], '', '', '']
            else: row += ['', '', '', '']
            w.writerow(row)

rep = """# Fusion order, redone on a new random draw (26 December 2026)

Why: the neutral-ray table of *Self-Duality and Half-Duality*, section 21, added up to 1,491 instead of 1,500, and the old run's output was not saved.

**Settings.** 1,500 cases of three one-star parts A, M, B, each star 1 to 3 rays. A ray is neutral with probability 0.2, as out(X), out(Y) or out(a); otherwise + or -, name p or q, argument X, Y, f(X), a or b, all uniform. Seed 2026. Eng's execution as in the old checker (`.cache/eng_exec.py`), up to four stars, three orders: all at once, A with M then B, M with B then A. Loop cases again at five and six stars; settled when the result stars agree at four, five and six in every order. Time limit 60 s per case. The neutral share 0.2 was chosen to match the old run (885 judged of 1,500; 13% neutral rays in loop cases); 0.2 gave 851 judged and 15% on a trial draw.

**Controls.** The 248 saved loop cases of the old run, re-classified with this code: all 248 settle and all four stored labels match in every case. 20 cases repeated in both modes, and 12 loop cases: identical results. Every table below sums to its total.

## 1. Beyond single cases (neutral rays inert, judged completely at four stars)

| Kind of case | Old count | New count | Order matters | Verdict at the end differs |
|---|---|---|---|---|
| No ray with partners in both others, no clash | 713 | 708 | never (old: never) | never (old: never) |
| No such ray, but a late clash | 4 | 2 | always (old: always) | never (old: never) |
| One ray with partners in both others | 165 | 146 | always (old: always) | in 46 (old: 48) |
| Competition and a late clash | 3 | 1 | always (old: always) | in 1 (old: never) |
| Total judged completely | 885 | 857 | | |

Left out because diagrams can grow beyond four stars: 643 (old 615).

## 2. Loops (the cases that settle by six stars)

Of the loop cases: settled 276 (old 248), not settled by six stars 297 (old 257), too slow 70 (old 110).

| Kind of case | No clash: plain same / differs | With a clash: plain same / differs | Verdict differs |
|---|---|---|---|
| No ray with two possible partners | 37 / 0 (old 40 / 0) | 12 / 0 (old 5 / 1) | 0 (old 0) |
| Another ray with two partners, not on two sides | 22 / 4 (old 7 / 0) | 2 / 2 (old 1 / 1) | 3 (old 0) |
| Competition with a ray's own copies only | 29 / 60 (old 23 / 63) | 9 / 18 (old 7 / 15) | 1 (old 2) |
| Competition across the stars | 0 / 70 (old 3 / 61) | 1 / 10 (old 0 / 21) | 12 (old 10) |

Verdict differs in 16 of 276 (old 12 of 248).

## 3. Neutral rays inert or connecting (judged at four stars)

| | Neutral inert (old) | Neutral inert (new) | Neutral can interact (old) | Neutral can interact (new) |
|---|---|---|---|---|
| Cases that grow without end | 615 | 643 | 852 | 880 |
| Cases judged completely | 885 | 857 | 639 | 620 |
| Too slow (60 s) | not stated | 0 | not stated (9 missing) | 0 |
| No competition, no clash: order of running matters | 0 of 713 | 0 of 708 | 108 of 509 | 104 of 506 |
| Some closed result exists | 338 of 885 | 398 of 857 | 196 of 639 | 252 of 620 |
| Verdict at the end differs | 48, all with competition | 47, all with competition | 19, all with competition | 15, all with competition |

The new neutral columns add up to 1,500.

## Which stated patterns hold

- No competition and no clash: order never matters, in all 708 cases without loops (old 713). Holds.
- Competition across the stars always breaks the plain results without loops: 147 of 147 (old 168 of 168). Holds.
- A late clash alone can make order matter: 2 cases (old 4). Holds.
- Neutral rays that connect make order matter without competition across the stars: 104 of 506 (old 108 of 509). Holds.
- **Breaks:** "associativity holds exactly when no ray has possible partners on two sides, its own copies counting as a side, and no unification clashes late", and "the verdict at the end stays steady wherever there is no competition". In 4 settled loop cases (11.6-style shape, listed in the CSV as cases 29, 129, 1008, 1146) a ray has two or three possible partners inside one other star, there is no clash, and the order matters; in 3 of them (29, 129, 1008) the verdict differs too. The old draw had no such case. Without loops, such rays never mattered (70 cases), since both partners always enter in the same stage.
- **A rule both runs fit:** order can matter only where some ray has two or more possible partners (anywhere, its own copies counting) or a unification clashes late; the verdict at the end can differ only where some ray has two or more possible partners. This is the condition of the Lean core (FusionOrder, FusionCopies).

Data: `fusion_order_rerun.csv`, one row per case and neutral mode. Draw and raw results: `.cache/fusion_rerun_draw.json`, `.cache/fusion_rerun_results.json`.
"""
rep = rep.replace(' (11.6-style shape, listed in the CSV as cases 29, 129, 1008, 1146)', ' (cases 29, 129, 1008 and 1146 in the CSV)')
open('REPORT.md', 'w').write(rep)
print('odd case ids (1-based):', [i + 1 for i in odd])
print(open('REPORT.md').read()[:400])