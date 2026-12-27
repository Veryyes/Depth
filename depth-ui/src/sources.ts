// A karaoke song can come from different sources. Each carries the data the
// player needs. Concrete players are added in follow-up PRs:
//   #57 YouTube, #58 Spotify, #55 media file + Aegis subtitles.
// This mirrors the backend SongSource discriminated union (schemas.py).
export type SongSource =
  | { kind: 'youtube'; videoId: string; title?: string }
  | { kind: 'spotify'; trackId: string; title?: string }
  | { kind: 'media'; songId: number };

export type SourceKind = SongSource['kind'];
