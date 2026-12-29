# Refers to: Before and Together: Execution Order in Stellar Resolution, section 4, "Diagrams one to one,
# and multiplicities" (multiplicities up to the symmetries of the pieces).
# Crosses results/symmetric_quotient_results.jsonl with the earlier runs (conditions_ab_results.jsonl,
# colours_ab_results.jsonl, colours_ab_competition.jsonl) and writes results/symmetric_quotient_table.csv.
import os, json, csv, collections
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
def load(n): return {x["case"]: x for x in map(json.loads, open(os.path.join(H, n)))}
new = load("symmetric_quotient_results.jsonl")
stars = load("conditions_ab_results.jsonl")
cols = {**load("colours_ab_results.jsonl"), **load("colours_ab_competition.jsonl")}
rows = collections.Counter()
for src, stagings, comp in ((stars, ("AM_then_B", "A_then_MB"), lambda x: "none"),
                            (cols, ("q_then_p", "p_then_q"), lambda x: x["kind"])):
    for i, x in src.items():
        for s in stagings:
            o, n = x.get(s), new[i][s]
            if not isinstance(o, dict) or n == "too slow":
                continue
            rows[(s, comp(x), "yes" if o["a"] and o["b"] else "no",
                  "same" if o["same_counts"] else "differ", "same" if n["same"] else "differ",
                  "yes" if n["max_group"] > 1 else "no")] += 1
with open(os.path.join(H, "symmetric_quotient_table.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["staging", "competition", "a_and_b", "counts_as_before", "counts_up_to_piece_symmetries",
                "some_piece_has_symmetry", "runs"])
    for k, v in sorted(rows.items()):
        w.writerow(list(k) + [v])
ab = [(k, v) for k, v in rows.items() if k[2] == "yes"]
print("runs with (a) and (b):", sum(v for _, v in ab))
print("  counts differ as before:", sum(v for k, v in ab if k[3] == "differ"))
print("  counts differ up to piece symmetries:", sum(v for k, v in ab if k[4] == "differ"))
