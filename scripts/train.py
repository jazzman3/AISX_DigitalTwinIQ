import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from twin.engine import train_linear
m=train_linear();(ROOT/"models"/"synthetic_ridge.json").write_text(json.dumps(m,indent=2))
(ROOT/"evidence"/"benchmark.json").write_text(json.dumps(m["evaluation"],indent=2))
print(json.dumps(m["evaluation"],indent=2))
