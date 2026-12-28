"""
LRCLIB lyrics client with a local disk cache.

LRCLIB (https://lrclib.net) is a free, community-run lyrics service. It returns
plain lyrics and line-synced LRC lyrics for a track that you name by title,
artist, album, and length. This module looks up lyrics through its API and
stores each result on the local disk, so a repeat request does not call the
service again.

The disk cache keeps one JSON file for each lookup. A found result is cached
forever, because lyrics do not change. A "not found" result is cached for a
short time (LRCLIB_MISS_TTL), because LRCLIB can add the track later.

This module uses only the standard library, so it adds no dependency.
"""

import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Optional

from configuration import LRCLIB_CACHE_DIR, LRCLIB_MISS_TTL

LRCLIB_BASE_URL = "https://lrclib.net"
LRCLIB_GET_URL = LRCLIB_BASE_URL + "/api/get"

# LRCLIB asks every client to name itself in the User-Agent header. This value
# names the application and links to its source. It carries no personal data.
USER_AGENT = "Depth Karaoke (https://github.com/Veryyes/Depth)"

# The network request gives up after this many seconds.
REQUEST_TIMEOUT = 10


def _cache_key(track: str, artist: str, album: str, duration: Optional[int]) -> str:
    """Builds a stable cache key from the lookup fields."""
    parts = [
        track.strip().lower(),
        artist.strip().lower(),
        (album or "").strip().lower(),
        str(duration or ""),
    ]
    raw = "\x1f".join(parts)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _cache_path(key: str) -> str:
    return os.path.join(LRCLIB_CACHE_DIR, key + ".json")


def _read_cache(key: str) -> Optional[dict]:
    """
    Reads a cache entry.

    Returns the stored envelope ({"found", "result", "cached_at"}) when the
    entry is usable, or None when there is no entry or a miss entry has
    expired. A corrupt file is treated as no entry.
    """
    path = _cache_path(key)
    try:
        with open(path, encoding="utf-8") as handle:
            entry = json.load(handle)
    except (OSError, ValueError):
        return None

    if entry.get("found"):
        return entry

    # A miss entry is valid only until its time-to-live runs out.
    cached_at = entry.get("cached_at", 0)
    if time.time() - cached_at < LRCLIB_MISS_TTL:
        return entry
    return None


def _write_cache(key: str, found: bool, result: Optional[dict]) -> None:
    """Writes a cache entry. A write failure does not raise."""
    entry = {"found": found, "result": result, "cached_at": time.time()}
    try:
        os.makedirs(LRCLIB_CACHE_DIR, exist_ok=True)
        tmp = _cache_path(key) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as handle:
            json.dump(entry, handle)
        os.replace(tmp, _cache_path(key))
    except OSError:
        pass


def _normalize(raw: dict) -> dict:
    """Maps the LRCLIB record to the snake_case shape the API returns."""
    return {
        "id": raw.get("id"),
        "track_name": raw.get("trackName") or raw.get("name") or "",
        "artist_name": raw.get("artistName") or "",
        "album_name": raw.get("albumName") or "",
        "duration": raw.get("duration"),
        "instrumental": bool(raw.get("instrumental")),
        "plain_lyrics": raw.get("plainLyrics"),
        "synced_lyrics": raw.get("syncedLyrics"),
        "source": "lrclib",
    }


def _fetch(track: str, artist: str, album: str, duration: Optional[int]) -> Optional[dict]:
    """
    Calls LRCLIB GET /api/get.

    Returns the normalized record on success, or None when the track is not
    found (404) or when the request fails. The caller decides what to cache.
    """
    query = {"track_name": track, "artist_name": artist}
    if album:
        query["album_name"] = album
    if duration:
        query["duration"] = str(duration)

    url = LRCLIB_GET_URL + "?" + urllib.parse.urlencode(query)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})

    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        # 404 is a clean "not found". Any other status is a transient failure.
        if err.code == 404:
            return None
        raise LrclibError("LRCLIB request failed: {}".format(err.code)) from err
    except (urllib.error.URLError, ValueError, TimeoutError) as err:
        raise LrclibError("LRCLIB request failed") from err

    return _normalize(raw)


class LrclibError(Exception):
    """A transient failure talking to LRCLIB (network, timeout, 5xx)."""


def get_lyrics(
    track_name: str,
    artist_name: str,
    album_name: str = "",
    duration: Optional[int] = None,
    use_cache: bool = True,
) -> Optional[dict]:
    """
    Looks up lyrics for one track.

    Returns a dict with the fields of LyricsSchema, or None when no lyrics
    exist for the track. The disk cache is read first and written after a
    successful lookup. A transient network failure raises LrclibError and is
    not cached, so a later request can succeed.
    """
    track_name = (track_name or "").strip()
    artist_name = (artist_name or "").strip()
    if not track_name or not artist_name:
        return None

    key = _cache_key(track_name, artist_name, album_name, duration)

    if use_cache:
        entry = _read_cache(key)
        if entry is not None:
            return entry.get("result")

    result = _fetch(track_name, artist_name, album_name, duration)
    _write_cache(key, found=result is not None, result=result)
    return result
