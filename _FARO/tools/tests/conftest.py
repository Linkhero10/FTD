import sys
from pathlib import Path


TOOLS_ROOT = Path(__file__).resolve().parents[1]
FTD_ROOT = Path(__file__).resolve().parents[3]
WORK_ROOT = FTD_ROOT / "Trabajo"
for path in (TOOLS_ROOT, WORK_ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

