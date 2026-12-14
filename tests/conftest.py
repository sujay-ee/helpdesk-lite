import sys
from pathlib import Path

# Let tests import tickets.py from the project root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
