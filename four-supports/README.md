# four-supports

*Self-Duality and Half-Duality*, sections 8 and 9: the model on four supports, with entailment as preservation of s_0.

| Script | What it checks | Result against the document | Run time |
|---|---|---|---|
| `bv_seq.py` | Whether the "seq" of BV (Guglielmi) is one of the four self-dual connectives (section 9): every value of the atoms, BV's laws (A ⊗ B ⊸ A ◁ B ⊸ A ⅋ B, associativity, the rules q↓ and q↑) and three non-theorems (A ◁ B ⊸ B ◁ A, A ◁ B ⊸ A ⊗ B, A ⅋ B ⊸ A ◁ B); all sixteen rules on two bits. Six predictions. Writes `results/bv_seq.txt`. | Answers the Open question: none of the four; q↓ needs "or" on s_0, q↑ needs "and". Only the two rules that keep one argument satisfy BV's laws there. The first run's "seq medial" was the converse of q↓, not a BV law; see the header. | seconds |
