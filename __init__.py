import sys
import os
# Ensure 'src' is on sys.path so imports like 'app' work in tests
_ROOT = os.path.dirname(__file__)
_SRC = os.path.join(_ROOT, "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
