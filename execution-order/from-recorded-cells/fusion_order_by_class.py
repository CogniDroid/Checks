# Refers to: Self-Duality and Half-Duality, section 21 (the tables this cell made).
# Kept verbatim from a recorded notebook cell (cell 289 of the session export, 27 Dec 2026).
# NOT standalone: it uses names that earlier cells left in memory. Kept so that the file it
# made (results/fusion_order_by_class_inert.csv and _neutral.csv) has its code beside it. Paths are as they were then ('.cache/' = results/).

import inspect
df.to_csv(os.path.join(C,'fusion_order_by_class_inert.csv'),index=False)
dn.to_csv(os.path.join(C,'fusion_order_by_class_neutral.csv'),index=False)
src_cls = "# Growth class of a constellation from walks that enter and leave each star by different rays\n# (spectral radius of the walk matrix: 0 spherical, 1 flat, >1 hyperbolic). Used on .cache/fusion_rerun_draw.json (seed 2026).\nimport numpy as np\n" + inspect.getsource(rho) + inspect.getsource(cls)
open(os.path.join(C,'loop_class.py'),'w').write(src_cls)
print(sorted(f for f in os.listdir(C) if 'class' in f))