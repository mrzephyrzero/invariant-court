# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 mrzephyrzero
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT / "src", ROOT / "examples"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
