// A karaoke song can come from different sources. Each carries the data the
// player needs. Concrete players are added in follow-up PRs:
//   #57 YouTube, #58 Spotify, #55 media file + Aegis subtitles.
// This mirrors the backend SongSource discriminated union (schemas.py).
export type SongSource =
  | { kind: 'youtube'; videoId: string; title?: string }
  | { kind: 'spotify'; trackId: string; title?: string }
  | { kind: 'media'; songId: number };

export type SourceKind = SongSource['kind'];

// Extract a YouTube video id from a full URL or a bare id. Returns null if
// nothing looks like a video id.
export function parseYouTubeId(input: string): string | null {
  const text = input.trim();
  if (/^[\w-]{11}$/.test(text)) {
    return text; // already a bare video id
  }
  try {
    const url = new URL(text);
    if (url.hostname.includes('youtu.be')) {
      return url.pathname.slice(1) || null;
    }
    const v = url.searchParams.get('v');
    if (v) {
      return v;
    }
    const parts = url.pathname.split('/').filter(Boolean);
    const marker = parts.findIndex((p) => p === 'embed' || p === 'shorts' || p === 'v');
    if (marker >= 0 && parts[marker + 1]) {
      return parts[marker + 1];
    }
  } catch {
    /* not a URL */
  }
  return null;
}
