"""Pick the 30 main-set problems used for SNOWBALL (04c, task 2): fixed seed, picked once, same 30 for every model and language.

    python scripts/make_snowball_30.py        # writes data/final/snowball_30.json (refuses to overwrite)
"""
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from config import load_config  # noqa: E402

out = ROOT / "data/final/snowball_30.json"
if out.exists():
    sys.exit(f"{out} exists already; it is picked once and not changed.")
splits = json.loads((ROOT / "data/final/splits.json").read_text(encoding="utf-8"))
ids = sorted((f"mgsm-rev2/{n}" if isinstance(n, int) else n for n in splits["main"]), key=lambda s: int(s.split("/")[1]))
pick = sorted(random.Random(load_config()["seed_salt"]).sample(ids, 30), key=lambda s: int(s.split("/")[1]))
out.write_text(json.dumps(pick, indent=1) + "\n", encoding="utf-8")
print(f"{len(pick)} of {len(ids)} main problems -> {out}")
