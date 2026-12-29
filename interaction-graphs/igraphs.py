# Refers to: Finite and Infinite: Rules, Games and the Self, sections 2, 4, 6 and 14; Self-Duality and Half-Duality,
# section 6. A small library: Seiller's interaction graphs with complex weights (Mathematical Informatics, sections
# 9.2, 9.3 and 10.1). Library, no output.
#
# A graph is (V, W): V a frozenset of vertex names, W a dict {(s, t): weight}, one entry per ordered pair (parallel
# edges are summed). Execution F::G: the graph on the symmetric difference of the vertex sets whose edges are the
# alternating paths (edges taken from F and G in turn) that start and end there and pass only through the shared
# vertices, weighted by the product of their edges, summed. Measurement: the alternating cycles in the shared
# vertices, each counted by m(w) = -log(1 - w); summed, -log det(1 - F G) restricted to the shared vertices
# (Seiller's Lemma 9.3.1). We return det(1 - F G), so that two records compare without a branch of the logarithm.
# Flip F*: every edge reversed, every weight conjugated.
import numpy as np
def graph(V, W): return (frozenset(V), {k: complex(v) for k, v in W.items() if v != 0})
def mat(G, rows, cols):
    V, W = G; M = np.zeros((len(rows), len(cols)), dtype=complex)
    for i, s in enumerate(rows):
        for j, t in enumerate(cols):
            M[i, j] = W.get((s, t), 0)
    return M
def execute(F, G):
    VF, VG = F[0], G[0]; C = sorted(VF & VG, key=str)
    SF = sorted(VF - VG, key=str); SG = sorted(VG - VF, key=str); S = SF + SG
    nC = len(C)
    if nC == 0:
        W = dict(F[1]); W.update(G[1]); return graph(VF | VG, W)
    T = np.zeros((2 * nC, 2 * nC), dtype=complex)        # states: C after F (next G), C after G (next F)
    T[:nC, nC:] = mat(G, C, C); T[nC:, :nC] = mat(F, C, C)
    Entry = np.zeros((len(S), 2 * nC), dtype=complex)
    Entry[:len(SF), :nC] = mat(F, SF, C); Entry[len(SF):, nC:] = mat(G, SG, C)
    Exit = np.zeros((2 * nC, len(S)), dtype=complex)
    Exit[:nC, len(SF):] = mat(G, C, SG); Exit[nC:, :len(SF)] = mat(F, C, SF)
    Direct = np.zeros((len(S), len(S)), dtype=complex)
    Direct[:len(SF), :len(SF)] = mat(F, SF, SF); Direct[len(SF):, len(SF):] = mat(G, SG, SG)
    M = Direct + Entry @ np.linalg.solve(np.eye(2 * nC) - T, Exit)
    W = {(S[i], S[j]): M[i, j] for i in range(len(S)) for j in range(len(S)) if abs(M[i, j]) > 1e-15}
    return graph(S, W)
def det_record(F, G):
    """det(1 - F G) on the shared vertices: the closed record is -log of it (1 when nothing closes)."""
    C = sorted(F[0] & G[0], key=str)
    if not C: return 1 + 0j
    return complex(np.linalg.det(np.eye(len(C)) - mat(F, C, C) @ mat(G, C, C)))
def flip(F): return graph(F[0], {(t, s): np.conj(w) for (s, t), w in F[1].items()})
def same(F, G, tol=1e-9):
    if F[0] != G[0]: return False
    keys = set(F[1]) | set(G[1])
    return all(abs(F[1].get(k, 0) - G[1].get(k, 0)) <= tol * (1 + abs(F[1].get(k, 0))) for k in keys)
def entry(F, s, t): return F[1].get((s, t), 0)
def rename(F, ren): return graph({ren.get(v, v) for v in F[0]}, {(ren.get(s, s), ren.get(t, t)): w for (s, t), w in F[1].items()})
def random_graph(rng, V, density=0.6, scale=0.35):
    V = list(V); W = {}
    for s in V:
        for t in V:
            if rng.random() < density:
                W[(s, t)] = scale * (rng.normal() + 1j * rng.normal()) / np.sqrt(2)
    return graph(V, W)
