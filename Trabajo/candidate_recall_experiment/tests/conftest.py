from __future__ import annotations

import sys
from pathlib import Path


EXPERIMENT_ROOT = Path(__file__).resolve().parents[1]
WORK_ROOT = EXPERIMENT_ROOT.parent

sys.path.insert(0, str(EXPERIMENT_ROOT / "src"))
sys.path.insert(0, str(WORK_ROOT))

from shared.ftd_paths import FTDPaths

PATHS = FTDPaths.from_start(EXPERIMENT_ROOT)
PROJECT_ROOT = PATHS.project
sys.path.insert(0, str(PATHS.v1 / "src"))
