from Song import Base, SongEntry
from sqlalchemy import create_engine, or_
from sqlalchemy.orm import sessionmaker


class DbManager:
    def __init__(self, sqlite_db_path):
        self.url = "sqlite:///{}".format(sqlite_db_path)
        self.engine = create_engine(self.url)
        self.connection = None
        self.session = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_value, exc_traceback):
        self.close()

    def connect(self):
        self.connection = self.engine.connect()
        session = sessionmaker(self.engine)
        self.session = session()
        Base.metadata.create_all(self.engine)

    def close(self):
        self.session.commit()
        self.session.close()
        self.connection.close()
        self.session = None

    def get_all_songs(self):
        return self.session.query(SongEntry).all()

    def get_songs(self, limit=None, offset=0):
        query = self.session.query(SongEntry).order_by(SongEntry.id)
        if offset:
            query = query.offset(offset)
        if limit is not None:
            query = query.limit(limit)
        return query.all()

    def count_songs(self):
        return self.session.query(SongEntry).count()

    def _search_filter(self, query):
        # Case-insensitive substring match on title or artist.
        pattern = "%{}%".format(query)
        return or_(SongEntry.title.ilike(pattern), SongEntry.artist.ilike(pattern))

    def search_songs(self, query, limit=None, offset=0):
        q = self.session.query(SongEntry).filter(self._search_filter(query)).order_by(SongEntry.id)
        if offset:
            q = q.offset(offset)
        if limit is not None:
            q = q.limit(limit)
        return q.all()

    def count_search_songs(self, query):
        return self.session.query(SongEntry).filter(self._search_filter(query)).count()

    def get_song_by_id(self, id):
        return self.session.query(SongEntry).filter(SongEntry.id == id).one_or_none()

    def get_songs_by_name(self, name):
        return self.session.query(SongEntry).filter(SongEntry.title == name).all()

    def get_songs_by_artist(self, name):
        return self.session.query(SongEntry).filter(SongEntry.artist == name).all()
