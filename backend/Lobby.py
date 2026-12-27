import time
import uuid
from datetime import datetime
from threading import Lock, Thread


class RWLock:
    """
    Reading prefered Read-Write Lock
    """

    def __init__(self):
        self.w_lock = Lock()
        self.r_lock = Lock()
        self.num_r = 0

    def r_acquire(self):
        self.r_lock.acquire()
        self.num_r += 1
        if self.num_r == 1:
            self.w_lock.acquire()
        self.r_lock.release()

    def r_release(self):
        self.r_lock.acquire()
        self.num_r -= 1
        if self.num_r == 0:
            self.w_lock.release()
        self.r_lock.release()

    def w_acquire(self):
        self.w_lock.acquire()

    def w_release(self):
        self.w_lock.release()


class SongQueue:
    """
    Thread Safe Song Queue
    """

    def __init__(self):
        # The queue holds song ids (ints), not SongEntry objects, so a lobby's
        # state stays JSON-serializable (see Lobby.to_dict) and so entries are
        # re-read from the DB at send time rather than held stale in memory.
        self.queue_lock = RWLock()
        self.queue = list()

    def put(self, song_id):
        """
        Inserts a song id at the end of the queue
        """
        self.queue_lock.w_acquire()
        self.queue.append(song_id)
        self.queue_lock.w_release()

    def get(self):
        """
        Removes the first song id off the queue and returns it
        :returns: the first song id off the queue
        """
        self.queue_lock.w_acquire()
        song_id = self.queue.pop(0)
        self.queue_lock.w_release()

        return song_id

    def peek(self):
        """
        Get the first song id off the queue without modifying the queue
        :returns: first song id on the queue
        """
        self.queue_lock.r_acquire()
        song_id = self.queue[0]
        self.queue_lock.r_release()
        return song_id

    def remove(self, song_id):
        """
        Removes the first occurrence of song_id from the queue
        :param song_id: the song id to remove
        :returns: True if the id was found and removed, False otherwise
        """
        self.queue_lock.w_acquire()
        try:
            self.queue.remove(song_id)
            return True
        except ValueError:
            return False
        finally:
            self.queue_lock.w_release()

    def __len__(self):
        self.queue_lock.r_acquire()
        size = len(self.queue)
        self.queue_lock.r_release()

        return size

    def view(self):
        """
        Returns a copy of the queue
        :returns: a copy of the queue
        """
        self.queue_lock.r_acquire()
        queue = self.queue[:]
        self.queue_lock.r_release()

        return queue


class Lobby:
    def __init__(self, uuid):
        self.uuid = uuid
        self.created = datetime.now()
        self.song_queue = SongQueue()

        self.door_lock = Lock()
        # Both protected by self.door_lock
        self.participants = 0
        # Last time the lobby saw any activity. A lobby is reaped when it has
        # been idle (no join, leave, heartbeat or queue action) for too long.
        # This is the keep-alive signal: a client with the lobby open must
        # touch it (any API call, or /api/lobby/heartbeat) to stay alive.
        self.last_active = time.time()

    def touch(self):
        """
        Threadsafe way to mark the lobby as active right now.
        """
        with self.door_lock:
            self.last_active = time.time()

    def user_join(self):
        """
        Threadsafe way to notify the lobby that a user has joined
        """
        with self.door_lock:
            self.participants += 1
            self.last_active = time.time()

    def user_leave(self):
        """
        Threadsafe way to notify the lobby that a user has left
        """
        with self.door_lock:
            # Guard against going negative if leave is called more than join.
            if self.participants > 0:
                self.participants -= 1
            self.last_active = time.time()

    def is_idle(self, timeout):
        """
        Threadsafe check whether the lobby has been inactive for too long.
        :param timeout: seconds of inactivity before the lobby is idle
        :returns: True if the lobby has seen no activity within the timeout
        """
        with self.door_lock:
            return time.time() - self.last_active >= timeout

    def to_dict(self):
        d = dict()
        d["uuid"] = self.uuid
        d["creation_date"] = str(self.created)
        # view() returns a list of song ids, which is JSON-serializable
        d["song_queue"] = self.song_queue.view()
        with self.door_lock:
            d["participants"] = self.participants

        return d


class LobbyManager(Thread):
    def __init__(self, timeout=15 * 60, check_interval=2):
        super().__init__()
        self.timeout = timeout
        self.check_interval = check_interval
        self.running = True

        self.lobbies_lock = Lock()
        self.lobbies = dict()

    def lobby_exists(self, lobby_uuid):
        """
        Threadsafe check if a lobby exists by uuid
        :param lobby_uuid: the uuid of the lobby to check
        :returns: True if the lobby exists, false otherwise
        """
        self.lobbies_lock.acquire()

        lobby = self.lobbies.get(lobby_uuid, None)

        self.lobbies_lock.release()

        return lobby is not None

    def get_lobby(self, lobby_uuid):
        """
        Threadsafe gets a lobby based on uuid
        :param lobby_uuid: the uuid of the lobby to check
        :returns: a lobby
        """
        self.lobbies_lock.acquire()
        lobby = self.lobbies.get(lobby_uuid, None)
        self.lobbies_lock.release()

        return lobby

    def create_lobby(self, timeout=20):
        """
        Threadsafe creation of a lobby with a unique UUID
        :param timeout: seconds before timing out and failing
        :returns: A created lobby, or None if one could not be created in time
        """
        if self.lobbies_lock.acquire(timeout=timeout):
            lobby_uuid = str(uuid.uuid4())
            while lobby_uuid in self.lobbies:
                lobby_uuid = str(uuid.uuid4())

            lobby = Lobby(lobby_uuid)
            self.lobbies[lobby_uuid] = lobby

            self.lobbies_lock.release()
            return lobby

        return None

    def delete_lobby(self, lobby_uuid):
        """
        Threadsafe deletion of a lobby with a given UUID
        :param uuid: The UUID of the lobby
        """
        self.lobbies_lock.acquire()

        # NB: check membership inline rather than calling lobby_exists(),
        # which would re-acquire the (non-reentrant) lobbies_lock and deadlock.
        if lobby_uuid in self.lobbies:
            del self.lobbies[lobby_uuid]

        self.lobbies_lock.release()

    def stop(self):
        """
        Stops the monitoring of lobbies
        """
        self.running = False

    def run(self):
        """
        Do not run directly, use LobbyManager.start() instead.
        Monitors all the lobbies and deletes ones that have been idle for too long
        """
        while self.running:
            self.lobbies_lock.acquire()

            # Collect expired lobbies first; deleting while iterating the dict
            # raises "dictionary changed size during iteration".
            expired = [
                lobby_uuid
                for lobby_uuid, lobby in self.lobbies.items()
                if lobby.is_idle(self.timeout)
            ]
            for lobby_uuid in expired:
                del self.lobbies[lobby_uuid]

            self.lobbies_lock.release()

            time.sleep(self.check_interval)


Lobby_Manager = LobbyManager()
