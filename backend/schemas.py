"""
Pydantic schemas for the API boundary.

These models give the backend clear types and built-in validation. The
SQLAlchemy models in Song.py stay the storage layer. At the API boundary
each payload is validated into one of these schemas, so every response has
a known, checked shape.

This module imports only pydantic. It does not import SQLAlchemy, so the
schemas are testable on their own.
"""

from typing import Annotated, Any, ClassVar, List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, field_validator


class SongSchema(BaseModel):
    """A song as returned to clients. Filesystem paths are not included."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: Optional[str] = None
    artist: Optional[str] = None
    genre: str = ""
    rating: Optional[float] = None


class SongMetadataSchema(SongSchema):
    """A song with its lyrics text, returned by the metadata endpoint."""

    lyrics_data: str


class SongPageSchema(BaseModel):
    """One page of songs, returned by the list endpoint."""

    songs: List[SongSchema]
    total: int
    limit: int
    offset: int


class LobbySchema(BaseModel):
    """A lobby as returned to clients. The queue holds song ids."""

    code: str
    name: str = ""
    host: str = ""
    creation_date: str
    song_queue: List[int]
    participants: List[str] = []


class PaginationParams(BaseModel):
    """Query parameters for the list endpoint. Values are clamped."""

    limit: int = 50
    offset: int = 0

    @field_validator("limit")
    @classmethod
    def clamp_limit(cls, value: int) -> int:
        return max(1, min(value, 200))

    @field_validator("offset")
    @classmethod
    def clamp_offset(cls, value: int) -> int:
        return max(0, value)


class QueueRequest(BaseModel):
    """The body of a queue POST. Each entry is a song id."""

    songs: List[int]


class LyricsSchema(BaseModel):
    """
    Lyrics for one track, as returned by the lyrics endpoint.

    `plain_lyrics` is the text with no timing. `synced_lyrics` is LRC text,
    line-synced, in `[mm:ss.xx]` form. Either can be null. `instrumental` is
    true when the track has no lyrics. `source` names where the lyrics came
    from (currently "lrclib").
    """

    id: Optional[int] = None
    track_name: str = ""
    artist_name: str = ""
    album_name: str = ""
    duration: Optional[float] = None
    instrumental: bool = False
    plain_lyrics: Optional[str] = None
    synced_lyrics: Optional[str] = None
    source: str = "lrclib"


# --- Song sources -----------------------------------------------------------
# A karaoke song can come from different sources. Each source carries the data
# the player needs. The three concrete sources are implemented in follow-up
# PRs (YouTube, Spotify, media file + Aegis subtitles); this abstraction only
# defines the shapes and the discriminated union keyed on `kind`.


class YouTubeSource(BaseModel):
    """A YouTube video whose karaoke lyrics are baked into the video."""

    kind: Literal["youtube"] = "youtube"
    video_id: str
    title: str = ""


class SpotifySource(BaseModel):
    """A Spotify track played through the Spotify API, with Spotify lyrics."""

    kind: Literal["spotify"] = "spotify"
    track_id: str
    title: str = ""


class MediaSource(BaseModel):
    """A local media file (a SongEntry) rendered with Aegis-style subtitles."""

    kind: Literal["media"] = "media"
    song_id: int


# Discriminated union: validate/parse any source by its `kind` field.
SongSource = Annotated[
    Union[YouTubeSource, SpotifySource, MediaSource],
    Field(discriminator="kind"),
]

# Use SongSourceAdapter.validate_python(data) to parse a source dict.
SongSourceAdapter: TypeAdapter = TypeAdapter(SongSource)


class DepthResponse(BaseModel):
    """
    The envelope for every API response.

    `type` is SUCC or ERROR. `message` is a human-readable string. `data`
    holds the payload, which is often one of the schemas above.
    """

    SUCC: ClassVar[str] = "SUCCESS"
    ERROR: ClassVar[str] = "ERROR"

    type: str
    message: str = ""
    data: Any = ""

    def __init__(self, type: Optional[str] = None, **data: Any) -> None:
        # Keep the original positional-`type` call style used across api.py.
        if type is not None:
            data["type"] = type
        super().__init__(**data)

    @classmethod
    def ok(cls, message: str = "", data: Any = "") -> "DepthResponse":
        return cls(cls.SUCC, message=message, data=data)

    @classmethod
    def err(cls, message: str = "", data: Any = "") -> "DepthResponse":
        return cls(cls.ERROR, message=message, data=data)

    def to_json(self) -> str:
        return self.model_dump_json()

    def to_dict(self) -> dict:
        return self.model_dump()
