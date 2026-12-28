from urllib.parse import urlencode

from configuration import DB, SPOTIFY_CLIENT_ID, SPOTIFY_REDIRECT_URI
from DbManager import DbManager
from flask import Blueprint, make_response, redirect, request, stream_with_context
from Lobby import Lobby_Manager
from lrclib import LrclibError, get_lyrics
from pydantic import ValidationError
from schemas import (
    DepthResponse,
    LobbySchema,
    LyricsSchema,
    PaginationParams,
    QueueRequest,
    SongMetadataSchema,
    SongPageSchema,
    SongSchema,
)

api = Blueprint("api", __name__)

INVALID_LOBBY_RES = (DepthResponse.err(message="Invalid or expired lobby").to_json(), 404)


def _lobby_response(lobby, message=""):
    """Build a DepthResponse for a lobby and set the session cookies."""
    data = LobbySchema.model_validate(lobby.to_dict()).model_dump()
    return DepthResponse.ok(message=message, data=data).to_json(), 200


# Lobby Support
@api.route("/api/lobby/", methods=["POST"])
def handle_lobby():
    """
    Hosts a new lobby. Body JSON: {"name": <str>, "username": <str>}.
    Returns the lobby (with its 4-letter join code) and sets the
    lobby_token and username cookies.
    """
    data_in = request.get_json(silent=True) or {}
    name = (data_in.get("name") or "").strip()
    username = (data_in.get("username") or "").strip()
    if not username:
        return DepthResponse.err(message="A username is required").to_json(), 400

    lobby = Lobby_Manager.create_lobby(name=name, host=username)
    if lobby is None:
        return DepthResponse.err(
            message="Failed to create new lobby. Try again in a few seconds."
        ).to_json(), 500

    resp = make_response(_lobby_response(lobby, message="Created a lobby"))
    resp.set_cookie("lobby_token", lobby.code)
    resp.set_cookie("username", username)
    return resp


@api.route("/api/lobby/join", methods=["POST"])
def join_lobby():
    """
    Joins a lobby by code. Body JSON: {"code": <str>, "username": <str>}.
    Sets the lobby_token and username cookies.
    """
    data_in = request.get_json(silent=True) or {}
    code = (data_in.get("code") or "").strip().upper()
    username = (data_in.get("username") or "").strip()
    if not username:
        return DepthResponse.err(message="A username is required").to_json(), 400

    lobby = Lobby_Manager.get_lobby(code)
    if lobby is None:
        return DepthResponse.err(message="Invalid lobby code").to_json(), 404

    lobby.add_participant(username)
    resp = make_response(_lobby_response(lobby, message="Joined the lobby"))
    resp.set_cookie("lobby_token", lobby.code)
    resp.set_cookie("username", username)
    return resp


@api.route("/api/lobby", methods=["GET"])
def current_lobby():
    """Returns the current lobby, found from the lobby_token cookie."""
    lobby = Lobby_Manager.get_lobby(request.cookies.get("lobby_token"))
    if lobby is None:
        return INVALID_LOBBY_RES

    lobby.touch()
    return _lobby_response(lobby)


# Leaving a lobby is an explicit action: it removes the participant and clears
# the cookies. Browsers that just close the tab will not call this; those
# lobbies are reaped by the idle timeout instead.
@api.route("/api/lobby/leave", methods=["POST"])
def leave_lobby():
    lobby = Lobby_Manager.get_lobby(request.cookies.get("lobby_token"))
    if lobby is None:
        return INVALID_LOBBY_RES

    username = request.cookies.get("username", "")
    if username and username == lobby.host:
        # When the host leaves, close the whole lobby. Everyone else is kicked
        # on their next poll of GET /api/lobby (it returns an invalid lobby).
        Lobby_Manager.delete_lobby(lobby.code)
        message = "Lobby closed by host"
    else:
        lobby.remove_participant(username)
        message = "Left the lobby"

    resp = make_response(DepthResponse.ok(message=message).to_json(), 200)
    resp.delete_cookie("lobby_token")
    resp.delete_cookie("username")
    return resp


# Keep-alive: a client with the lobby open pings this so the lobby is not
# reaped as idle while nobody is queuing songs.
@api.route("/api/lobby/heartbeat", methods=["POST"])
def lobby_heartbeat():
    lobby = Lobby_Manager.get_lobby(request.cookies.get("lobby_token"))
    if lobby is None:
        return INVALID_LOBBY_RES

    lobby.touch()
    return DepthResponse.ok(message="Heartbeat received").to_json(), 200


# Song Queuing
@api.route("/api/queue", methods=["GET", "POST", "DELETE"])
def song_queue():
    lobby_token = request.cookies.get("lobby_token")

    lobby = Lobby_Manager.get_lobby(lobby_token)
    if lobby is None:
        return INVALID_LOBBY_RES

    # Any queue interaction counts as activity and keeps the lobby alive.
    lobby.touch()

    if request.method == "GET":  # TODO Test
        with DbManager(DB) as db:
            songs = []
            for song_id in lobby.song_queue.view():
                song = db.get_song_by_id(song_id)
                if song is not None:
                    songs.append(SongSchema.model_validate(song.to_dict()).model_dump())

        return DepthResponse.ok(data=songs).to_json(), 200

    elif request.method == "POST":  # TODO Test
        # Body is JSON: {"songs": [<id>, ...]}. Pydantic checks the shape.
        try:
            payload = QueueRequest.model_validate(request.get_json(silent=True) or {})
        except ValidationError as err:
            return DepthResponse.err(
                message="Invalid queue request", data=err.errors(include_url=False)
            ).to_json(), 400

        if not payload.songs:
            return DepthResponse.err(message="No songs provided").to_json(), 400

        errors = []
        with DbManager(DB) as db:
            for song_id in payload.songs:
                song = db.get_song_by_id(song_id)
                if song is None:
                    errors.append(song_id)
                else:
                    # Queue the id, not the ORM object (see SongQueue contract).
                    lobby.song_queue.put(song_id)

        if len(errors) == len(payload.songs):
            return DepthResponse.err(message="Unable to queue songs", data=errors).to_json(), 400
        if errors:
            return DepthResponse.ok(
                message="Unable to queue some songs", data=errors
            ).to_json(), 200

        return DepthResponse.ok(message="Songs queued").to_json(), 200

    elif request.method == "DELETE":
        # Body is JSON: {"songs": [<id>, ...]}. Removes those ids from the queue.
        try:
            payload = QueueRequest.model_validate(request.get_json(silent=True) or {})
        except ValidationError as err:
            return DepthResponse.err(
                message="Invalid queue request", data=err.errors(include_url=False)
            ).to_json(), 400

        if not payload.songs:
            return DepthResponse.err(message="No songs provided").to_json(), 400

        removed = []
        not_found = []
        for song_id in payload.songs:
            if lobby.song_queue.remove(song_id):
                removed.append(song_id)
            else:
                not_found.append(song_id)

        return DepthResponse.ok(
            message="Removed songs from the queue",
            data={"removed": removed, "not_found": not_found},
        ).to_json(), 200


# Song Listing
@api.route("/api/songs", methods=["GET"])
def list_songs():
    """
    Returns a paginated list of songs.
    Query params:
      limit  - max number of songs to return (default 50, capped at 200)
      offset - number of songs to skip (default 0)
    """
    try:
        params = PaginationParams(
            limit=request.args.get("limit", 50),
            offset=request.args.get("offset", 0),
        )
    except ValidationError:
        params = PaginationParams()

    with DbManager(DB) as db:
        # SongSchema drops lyrics_path / audio_path, so paths never leak.
        songs = [
            SongSchema.model_validate(song.to_dict())
            for song in db.get_songs(limit=params.limit, offset=params.offset)
        ]
        total = db.count_songs()

    page = SongPageSchema(songs=songs, total=total, limit=params.limit, offset=params.offset)
    return DepthResponse.ok(data=page.model_dump()).to_json(), 200


# Song Searching
@api.route("/api/search", methods=["GET"])
def search():
    """
    Searches songs by a substring of the title or artist (case-insensitive).
    Query params:
      q      - the search text (required)
      limit  - max number of songs to return (default 50, capped at 200)
      offset - number of songs to skip (default 0)
    """
    query = request.args.get("q", "").strip()
    if not query:
        return DepthResponse.err(message="Missing search query 'q'").to_json(), 400

    try:
        params = PaginationParams(
            limit=request.args.get("limit", 50),
            offset=request.args.get("offset", 0),
        )
    except ValidationError:
        params = PaginationParams()

    with DbManager(DB) as db:
        songs = [
            SongSchema.model_validate(song.to_dict())
            for song in db.search_songs(query, limit=params.limit, offset=params.offset)
        ]
        total = db.count_search_songs(query)

    page = SongPageSchema(songs=songs, total=total, limit=params.limit, offset=params.offset)
    return DepthResponse.ok(data=page.model_dump()).to_json(), 200


# Lyrics (LRCLIB). Looks up synced and plain lyrics for a track and caches the
# result on the local disk. Used by the YouTube overlay (#81) and the planned
# Spotify source (#58).
@api.route("/api/lyrics", methods=["GET"])
def lyrics():
    """
    Looks up lyrics for a track from LRCLIB.
    Query params:
      track    - the track title (required)
      artist   - the artist name (required)
      album    - the album name (optional, improves the match)
      duration - the track length in seconds (optional, improves the match)
    """
    track = request.args.get("track", "").strip()
    artist = request.args.get("artist", "").strip()
    if not track or not artist:
        return DepthResponse.err(message="Missing 'track' or 'artist'").to_json(), 400

    album = request.args.get("album", "").strip()
    duration_raw = request.args.get("duration", "").strip()
    duration = None
    if duration_raw:
        try:
            duration = int(float(duration_raw))
        except ValueError:
            duration = None

    try:
        result = get_lyrics(track, artist, album_name=album, duration=duration)
    except LrclibError:
        return DepthResponse.err(message="Lyrics service is unavailable").to_json(), 502

    if result is None:
        return DepthResponse.err(message="No lyrics found").to_json(), 404

    data = LyricsSchema.model_validate(result).model_dump()
    return DepthResponse.ok(data=data).to_json(), 200


# Song Data
# TODO Test
@api.route("/api/song/<int:id>/metadata")
def song_metadata(id):
    """
    Queries the metadata of a song given the id and returns it
    """
    with DbManager(DB) as db:
        song = db.get_song_by_id(id)

        if song is None:
            return DepthResponse.err(message="Invalid song ID", data=id).to_json(), 404

        # SongMetadataSchema keeps lyrics_data and drops the filesystem paths.
        meta = SongMetadataSchema.model_validate(
            {**song.to_dict(), "lyrics_data": song.lyrics_data()}
        )

    return DepthResponse.ok(data=meta.model_dump()).to_json(), 200


# TODO Test
@api.route("/api/song/<int:id>/data")
def song_data(id):
    """
    Queries the audio of a song given the id and streams it
    """
    with DbManager(DB) as db:
        song = db.get_song_by_id(id)

        if song is None:
            return DepthResponse.err(message="Invalid song ID", data=id).to_json(), 404

        return api.response_class(stream_with_context(song.audio_data()))


# Spotify source (#58). Scaffold only: config detection and the login
# redirect. The callback (token exchange), token storage, and the Web
# Playback SDK are still open; see the issue.
SPOTIFY_AUTH_URL = "https://accounts.spotify.com/authorize"
SPOTIFY_SCOPES = "streaming user-read-email user-read-private"


@api.route("/api/spotify/config", methods=["GET"])
def spotify_config():
    """Reports whether the server has Spotify credentials configured."""
    return DepthResponse.ok(
        data={"configured": bool(SPOTIFY_CLIENT_ID), "client_id": SPOTIFY_CLIENT_ID}
    ).to_json(), 200


@api.route("/api/spotify/login", methods=["GET"])
def spotify_login():
    """Redirects to Spotify's authorize page (authorization code flow)."""
    if not SPOTIFY_CLIENT_ID:
        return DepthResponse.err(message="Spotify is not configured on the server").to_json(), 503

    params = urlencode(
        {
            "client_id": SPOTIFY_CLIENT_ID,
            "response_type": "code",
            "redirect_uri": SPOTIFY_REDIRECT_URI,
            "scope": SPOTIFY_SCOPES,
        }
    )
    return redirect("{}?{}".format(SPOTIFY_AUTH_URL, params))


@api.route("/api/spotify/callback", methods=["GET"])
def spotify_callback():
    """
    OAuth redirect target. Not implemented: exchanging the code for tokens
    and storing them is an open decision (#58).
    """
    return DepthResponse.err(message="Spotify login callback is not implemented yet").to_json(), 501
