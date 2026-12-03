"""H-231 (registered): C on the Voynich holdout, EVA and GLYPH_V1. Output: results/h231.json"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "src/anatomy_leak.py").read_text().split("out = {}")[0]
ns = {"__file__": str(ROOT / "src/anatomy_leak.py")}
exec(compile(src, "anatomy_leak_defs", "exec"), ns)
res = {}
for scheme in ("eva", "glyph"):
    for cur in (None, "A", "B"):
        t = voy_text.build(scheme, comma_is_space=True, only_holdout=True)
        lines = [[tuple(w) for w in ln] for ln, m in zip(t.lines, t.meta) if cur is None or m["currier"] == cur]
        res[f"{scheme}|{cur}"] = ns["leak"](lines)
res["H231_holds"] = bool(res["eva|None"]["C"] >= 0.27 and res["glyph|None"]["C"] >= 0.27)
(ROOT / "results/h231.json").write_text(json.dumps(res, indent=1))
for k, v in res.items():
    print(k, v)
