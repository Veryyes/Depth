from configuration import DB
import json

from flask import Blueprint, request, make_response, stream_with_context, abort

from DbManager import DbManager

api = Blueprint('api', __name__)
from Lobby import Lobby_Manager

class DepthResponse:
    SUCC = "SUCCESS"
    ERROR = "ERROR"

    def __init__(self, type, message="", data=""):
        self.type = type
        self.message = message
        self.data = data

    def to_dict(self):
        response = dict()
        response['type'] = self.type
        response['message'] = self.message
        response['data'] = self.data
        return response

    def to_json(self):
        return json.dumps(self.to_dict())

INVALID_LOBBY_UUID_RES = (DepthResponse(DepthResponse.ERROR, message="Invalid Lobby UUID").to_json(), 400)

# Lobby Support
@api.route('/api/lobby/', methods=['POST'])
def handle_lobby():
    '''
    Generates a new lobby and returns the UUID of the newly created lobby
    sets the cookie "lobby_token" to the lobby UUID
    '''
    if request.method == 'GET':
        # TODO show public lobbies when we implement private/public lobbies
        abort(404)
    elif request.method == 'POST':
        lobby = Lobby_Manager.create_lobby()
        if lobby is None:
            # Return before touching lobby.uuid / set_cookie, which would
            # have raised AttributeError on the None (timeout) path.
            return DepthResponse(DepthResponse.ERROR, message="Failed to create new lobby. Try again in a few seconds.").to_json(), 500

        res = DepthResponse(DepthResponse.SUCC, message="Successfully created a lobby", data=lobby.to_dict()).to_json(), 200
        resp = make_response(res)
        resp.set_cookie('lobby_token', lobby.uuid)
        return resp

    abort(404)

# TODO Test
@api.route('/api/lobby/<string:lobby_uuid>')
def join_lobby(lobby_uuid): 
    '''
    "Joins" the lobby. i.e. sets the lobby_token cookie to the lobby uuid so future API requests are accepted
    '''
    lobby = Lobby_Manager.get_lobby(lobby_uuid)
    if lobby is None:
        return INVALID_LOBBY_UUID_RES

    res = DepthResponse(DepthResponse.SUCC, data=lobby.to_dict()).to_json(), 200
    resp = make_response(res)
    resp.set_cookie('lobby_token', lobby.uuid)
    return resp

# Song Queuing
@api.route('/api/queue', methods=['GET', 'POST', 'DELETE'])
def song_queue():
    lobby_token = request.cookies.get('lobby_token')

    lobby = Lobby_Manager.get_lobby(lobby_token)
    if lobby is None:
        return INVALID_LOBBY_UUID_RES

    if request.method == 'GET': # TODO Test
        queue = lobby.song_queue.view()
        with DbManager(DB) as db:
            queue = [db.get_song_by_id(song_id).to_dict() for song_id in queue]
        
        return DepthResponse(DepthResponse.SUCC, data=queue).to_json(), 200

    elif request.method == 'POST': # TODO Test
        # Accepts one or more `songs` form fields, each a song id.
        song_ids = request.form.getlist('songs')
        if not song_ids:
            return DepthResponse(DepthResponse.ERROR, message="No songs provided").to_json(), 400

        errors = []
        with DbManager(DB) as db:
            for raw_id in song_ids:
                try:
                    song_id = int(raw_id)
                except (TypeError, ValueError):
                    errors.append(raw_id)
                    continue

                song = db.get_song_by_id(song_id)
                if song is None:
                    errors.append(song_id)
                else:
                    # Queue the id, not the ORM object (see SongQueue contract).
                    lobby.song_queue.put(song_id)

        if len(errors) == len(song_ids):
            return DepthResponse(DepthResponse.ERROR, message="Unable to queue songs", data=errors).to_json(), 400
        if len(errors) > 0:
            return DepthResponse(DepthResponse.SUCC, message="Unable to queue some songs", data=errors).to_json(), 200

        return DepthResponse(DepthResponse.SUCC, message="Songs queued").to_json(), 200

    elif request.method == 'DELETE':
        args = request.args
        raise NotImplementedError

# Song Listing
DEFAULT_SONG_LIMIT = 50
MAX_SONG_LIMIT = 200

@api.route('/api/songs', methods=['GET'])
def list_songs():
    '''
    Returns a paginated list of songs.
    Query params:
      limit  - max number of songs to return (default 50, capped at 200)
      offset - number of songs to skip (default 0)
    '''
    try:
        limit = int(request.args.get('limit', DEFAULT_SONG_LIMIT))
    except (TypeError, ValueError):
        limit = DEFAULT_SONG_LIMIT
    try:
        offset = int(request.args.get('offset', 0))
    except (TypeError, ValueError):
        offset = 0

    limit = max(1, min(limit, MAX_SONG_LIMIT))
    offset = max(0, offset)

    with DbManager(DB) as db:
        songs = []
        for song in db.get_songs(limit=limit, offset=offset):
            song_dict = song.to_dict()
            # Do not leak filesystem paths to clients.
            del song_dict['lyrics_path']
            del song_dict['audio_path']
            songs.append(song_dict)

        total = db.count_songs()

    data = {
        "songs": songs,
        "total": total,
        "limit": limit,
        "offset": offset,
    }
    return DepthResponse(DepthResponse.SUCC, data=data).to_json(), 200

# Song Searching
@api.route('/api/search', methods=['GET'])
def search():
    query = request.args.get('q')
    raise NotImplementedError

# Song Data
# TODO Test
@api.route('/api/song/<int:id>/metadata')
def song_metadata(id):
    '''
    Queries the metadata of a song given the id and returns it
    '''
    with DbManager(DB) as db:
        song = db.get_song_by_id(id)

    if song is None:
        return DepthResponse(DepthResponse.ERROR, message="Invalid song ID", data=id).to_json(), 404

    song_dict = song.to_dict()
    song_dict['lyrics_data'] = song.lyrics_data()
    # Good practice to not leak things about the filesystem to random users
    del song_dict['lyrics_path']
    del song_dict['audio_path']

    return DepthResponse(DepthResponse.SUCC, data=song_dict).to_json(), 200

# TODO Test
@api.route('/api/song/<int:id>/data')
def song_data(id):
    '''
    Queries the audio of a song given the id and streams it
    '''
    with DbManager(DB) as db:
        song = db.get_song_by_id(id)

        if song is None:
            return DepthResponse(DepthResponse.ERROR, message="Invalid song ID", data=id).to_json(), 404

        return api.response_class(stream_with_context(song.audio_data()))