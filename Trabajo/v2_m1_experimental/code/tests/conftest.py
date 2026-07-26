import sys
from pathlib import Path


WORK_ROOT = Path(__file__).resolve().parents[3]
if str(WORK_ROOT) not in sys.path:
    sys.path.insert(0, str(WORK_ROOT))

