import mmap
import os
from pathlib import Path

# This file lives in backend/, so the repo root is one directory up.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_RESOURCES = os.path.join(BASE_DIR, "depth-ui", "build")

docs_dir = os.path.join(str(Path.home()), "Documents")
DB = os.path.join(docs_dir, "Depth.DB")

READ_SIZE = mmap.PAGESIZE
