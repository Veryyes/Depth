import os
import signal
import sys

from api import api
from configuration import STATIC_RESOURCES, docs_dir
from flask import Flask, abort, send_from_directory
from Lobby import Lobby_Manager

app = Flask(__name__, static_folder=STATIC_RESOURCES)
app.register_blueprint(api)


def setup():
    """
    Create the data directory and start the lobby monitor thread.

    This runs at import time, so it works under any launcher: the dev server
    (python app.py) and a WSGI server (gunicorn, uwsgi) that imports `app`.
    It is safe to call more than once per process. The monitor runs as a
    daemon thread so a WSGI worker can exit without waiting for it.
    """
    if not os.path.exists(docs_dir):
        os.makedirs(docs_dir)

    if not Lobby_Manager.is_alive():
        Lobby_Manager.daemon = True
        Lobby_Manager.start()


def install_signal_handlers():
    """
    Stop the lobby monitor on Ctrl-C / SIGTERM.

    Only for the dev server. A WSGI server manages its own signals, and
    signal handlers can only be set from the main thread anyway.
    """

    def handle_kill(sig, frame):
        Lobby_Manager.stop()
        sys.exit(1)

    signal.signal(signal.SIGINT, handle_kill)
    signal.signal(signal.SIGTERM, handle_kill)


# Start background work no matter how the app is launched.
setup()


@app.route("/", defaults={"path": "index.html"})
@app.route("/<path:path>")
def index(path):
    # Unknown /api paths are a 404, not the SPA shell.
    if path.startswith("api/"):
        abort(404)

    resource = os.path.join(app.static_folder, path)
    if os.path.isfile(resource):
        return send_from_directory(app.static_folder, path)

    # SPA fallback: serve index.html so client-side routes (e.g. /lobby)
    # work on refresh and deep links.
    return send_from_directory(app.static_folder, "index.html")


if __name__ == "__main__":
    install_signal_handlers()
    app.run()
