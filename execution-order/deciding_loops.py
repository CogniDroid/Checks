# Refers to: Before and Together: Execution Order in Stellar Resolution, section 7, "Deciding the two
# conditions", and section 4, "Staging by colours", "When they can be decided".
# Exact form (Claude's), staged by colours in Eng's reading, the first-stage links free to loop:
#  - No vanished partner holds exactly when each of finitely many links of the later colours has a witness: a
#    correct saturated first-stage diagram holding one end free, and one holding the other, still matching. A
#    witness is a finite diagram, so a search by size finds them all when the condition holds.
#  - No lost partner fails exactly when one clash is found: two such diagrams whose free rays no longer match.
#    A search by size finds it when the condition fails. Its sufficient form read off the stars (no ray of the
#    later colours with a partner shares a variable with a ray of the first colours in its star) decides it
#    when that form holds.
#  - So, with loops among the first-stage links, a run is decided when the first stage is finite (its correct
#    diagrams run out), or when (a) is refuted by a clash, or when the sufficient form of (a) holds and (b) has
#    its witnesses; otherwise these searches need not end.
# Predictions, written before the run (the seed-2026 colour stagings that finished, both orders; the earlier
# values of (a) and (b) up to six stars; first-stage runs cut at 10 stars and 20 s):
#  Y1. Of the 724 runs with a cycle among the first-stage links, at least 90% are decided in one of the three
#      ways; the rest stay undecided at these sizes.
#  Y2. No run is found both with a finite first stage and with a free turn in it (a check of the code).
#  Y3. In every run decided to meet both conditions, staged and joint agreed before, as sets, and with
#      multiplicities in every such run where they agreed with multiplicities or up to the symmetries of the
#      pieces (section 4).
# Outcome (written after the run, predictions untouched): Y2 and Y3 held; Y1 failed, a guess too high: 640 of
# the 724 are decided (88.4%), 171 with a finite first stage, 4 by a clash, 465 by the sufficient form of (a)
# and witnesses for (b); the 84 undecided all have a free turn in the first stage, with (a) not read off the
# stars in 38 and (b) without witnesses up to six stars in 69. The largest correct first-stage diagram of the
# 171 finite first stages has 3 stars in 158, 4 in 10, 5 in 2 and 7 in one (case 1493, p first), where (a)
# and (b) are the same at seven and eight stars as at six (checked by hand in a cell, colours_ab.check_colours).
# Writes results/deciding_loops.txt. About 50 minutes.
import os, json, signal, importlib.util, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
wre = load('whether_runs_end')
dc = {'__file__': os.path.join(HERE, 'deciding_conditions.py'), '__name__': 'lib'}
src = open(dc['__file__']).read(); exec(src[:src.index('def tup(t)')], dc)
has_cycle, a_readable = dc['has_cycle'], dc['a_readable']
m0 = wre.NS['matchable']
def head(r): return r[1][0]
ORDERS = {'q_then_p': ({'q'}, {'p'}), 'p_then_q': ({'p'}, {'q'})}
class Slow(Exception): pass
def _al(s, f): raise Slow()
def work(job):
    i, name, v = job
    C, D = ORDERS[name]; PHI = wre.cases[i][0] + wre.cases[i][1] + wre.cases[i][2]
    wre.matchable = lambda r1, r2: head(r1) in C and head(r2) in C and m0(r1, r2)
    out = dict(case=i, order=name, a=v['a'], b=v['b'], same_sets=v['same_sets'], same_counts=v['same_counts'],
               readable=a_readable(PHI, C, D))
    turn = wre.free_turn(PHI, wre.partners(PHI))
    out['free_turn'] = turn is not None
    signal.signal(signal.SIGALRM, _al); signal.alarm(20)
    try:
        r = wre.exact(PHI, cap=10)
        out['first_finite'] = r is not None
    except Slow:
        out['first_finite'] = False
    finally:
        signal.alarm(0)
    return out
if __name__ == '__main__':
    out = []; ok = {1: True, 2: True, 3: True}
    def line(s=''): out.append(s); print(s, flush=True)
    def fail(k, m): ok[k] = False; line('  FAIL Y%d: %s' % (k, m))
    jobs = []
    for fn in ('colours_ab_results.jsonl', 'colours_ab_competition.jsonl'):
        for l in open(os.path.join(HERE, 'results', fn)):
            r = json.loads(l); PHI = wre.cases[r['case']][0] + wre.cases[r['case']][1] + wre.cases[r['case']][2]
            for name, (C, D) in ORDERS.items():
                v = r[name]
                if v != 'too slow' and has_cycle(PHI, C): jobs.append((r['case'], name, v))
    sym = {}
    for l in open(os.path.join(HERE, 'results', 'symmetric_quotient_results.jsonl')):
        r = json.loads(l)
        for name in ORDERS:
            if isinstance(r.get(name), dict): sym[(r['case'], name)] = r[name]['same']
    line('runs with a cycle among the first-stage links: %d' % len(jobs))
    with mp.get_context('fork').Pool(4) as pool:
        res = list(pool.imap_unordered(work, jobs))
    fin = [r for r in res if r['first_finite']]
    clash = [r for r in res if not r['first_finite'] and not r['a']]
    both = [r for r in res if not r['first_finite'] and r['a'] and r['readable'] and r['b']]
    undec = [r for r in res if not r['first_finite'] and r['a'] and not (r['readable'] and r['b'])]
    line('first stage finite: %d; (a) refuted by a clash: %d; sufficient form of (a) and (b) witnessed: %d; '
         'undecided: %d (of them (a) not read off the stars %d, (b) without witnesses up to six stars %d)'
         % (len(fin), len(clash), len(both), len(undec), sum(not r['readable'] for r in undec),
            sum(not r['b'] for r in undec)))
    dec = len(fin) + len(clash) + len(both)
    line('Y1: decided %d of %d (%.1f%%)' % (dec, len(res), 100.0 * dec / len(res)))
    if dec < 0.9 * len(res): fail(1, 'fewer than 90%')
    bad = [(r['case'], r['order']) for r in res if r['first_finite'] and r['free_turn']]
    line('Y2: finite first stage with a free turn: %s' % bad)
    if bad: fail(2, 'both')
    meet = [r for r in fin if r['a'] and r['b']] + both
    nos = [(r['case'], r['order']) for r in meet if not r['same_sets']]
    noc = [(r['case'], r['order']) for r in meet if not r['same_counts'] and not sym.get((r['case'], r['order']), False)]
    line('Y3: decided to meet both conditions: %d; result sets differing: %s; counts differing even up to the '
         'symmetries of the pieces: %s' % (len(meet), nos, noc))
    if nos or noc: fail(3, 'see lists')
    line()
    for k in (1, 2, 3): line('Y%d: %s' % (k, 'held' if ok[k] else 'FAILED'))
    with open(os.path.join(HERE, 'results', 'deciding_loops.txt'), 'w') as fh: fh.write('\n'.join(out) + '\n')
