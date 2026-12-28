import mmap
import os
from pathlib import Path

# This file lives in backend/, so the repo root is one directory up.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_RESOURCES = os.path.join(BASE_DIR, "depth-ui", "build")

docs_dir = os.path.join(str(Path.home()), "Documents")
DB = os.path.join(docs_dir, "Depth.DB")

READ_SIZE = mmap.PAGESIZE

# LRCLIB lyrics source (https://lrclib.net). Looked-up lyrics are cached on the
# local disk so repeat requests do not hit the service again (see issue #58).
# LRCLIB_CACHE_DIR holds one JSON file per lookup. LRCLIB_MISS_TTL is how long,
# in seconds, a "not found" result stays cached before the client retries;
# found lyrics are cached forever because they do not change.
LRCLIB_CACHE_DIR = os.environ.get("LRCLIB_CACHE_DIR", os.path.join(docs_dir, "Depth.lrclib"))
LRCLIB_MISS_TTL = int(os.environ.get("LRCLIB_MISS_TTL", str(7 * 24 * 60 * 60)))

# Spotify source (optional). Set these in the environment to enable Spotify.
# See issue #58: the token storage and refresh strategy is still an open
# decision, so only the login redirect and config detection are wired up.
SPOTIFY_CLIENT_ID = os.environ.get("SPOTIFY_CLIENT_ID", "")
SPOTIFY_CLIENT_SECRET = os.environ.get("SPOTIFY_CLIENT_SECRET", "")
SPOTIFY_REDIRECT_URI = os.environ.get(
    "SPOTIFY_REDIRECT_URI", "http://127.0.0.1:5000/api/spotify/callback"
)
