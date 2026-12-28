import axios from 'axios';
import { Song } from './types.d';

// The backend wraps every response in a DepthResponse envelope:
//   { type: "SUCCESS" | "ERROR", message: string, data: any }
interface DepthResponse<T> {
  type: string;
  message: string;
  data: T;
}

export interface SongPage {
  songs: Song[];
  total: number;
  limit: number;
  offset: number;
}

export interface SongMetadata extends Song {
  lyrics_data: string;
}

// Fetch one page of songs. See GET /api/songs (limit + offset).
export async function fetchSongs(limit = 50, offset = 0): Promise<SongPage | undefined> {
  try {
    const response = await axios.get<DepthResponse<SongPage>>('/api/songs', {
      params: { limit, offset }
    });
    return response.data.data;
  } catch (error) {
    console.log(error);
  }
}

// Fetch one song's metadata by id. See GET /api/song/<id>/metadata.
export async function fetchSongMetadata(id: number): Promise<SongMetadata | undefined> {
  try {
    const response = await axios.get<DepthResponse<SongMetadata>>(`/api/song/${id}/metadata`);
    return response.data.data;
  } catch (error) {
    console.log(error);
  }
}

// Build the audio stream URL for a song id. See GET /api/song/<id>/data.
export function songAudioUrl(id: number): string {
  return `/api/song/${id}/data`;
}

// Lyrics for one track, as returned by GET /api/lyrics (from LRCLIB).
export interface Lyrics {
  id: number | null;
  track_name: string;
  artist_name: string;
  album_name: string;
  duration: number | null;
  instrumental: boolean;
  plain_lyrics: string | null;
  synced_lyrics: string | null;
  source: string;
}

export interface LyricsQuery {
  track: string;
  artist: string;
  album?: string;
  duration?: number;
}

// Look up lyrics for a track. Returns undefined when none are found (404) or
// the service fails. See GET /api/lyrics. The backend caches results on disk.
export async function fetchLyrics(query: LyricsQuery): Promise<Lyrics | undefined> {
  try {
    const response = await axios.get<DepthResponse<Lyrics>>('/api/lyrics', { params: query });
    return response.data.data;
  } catch {
    return undefined;
  }
}

// Fetch the current lobby's queued songs, resolved to song objects (with
// titles). Uses the lobby_token cookie. See GET /api/queue.
export async function fetchQueue(): Promise<Song[]> {
  try {
    const response = await axios.get<DepthResponse<Song[]>>('/api/queue');
    return response.data.data;
  } catch {
    return [];
  }
}

export interface Lobby {
  code: string;
  name: string;
  host: string;
  creation_date: string;
  participants: string[];
  song_queue: number[];
}

export interface LobbyResult {
  ok: boolean;
  lobby?: Lobby;
  message: string;
}

async function postLobby(url: string, data: object): Promise<LobbyResult> {
  try {
    const response = await axios.post<DepthResponse<Lobby>>(url, data);
    return { ok: true, lobby: response.data.data, message: response.data.message };
  } catch (error) {
    let message = 'Request failed';
    if (axios.isAxiosError(error)) {
      message = (error.response?.data as DepthResponse<unknown> | undefined)?.message ?? message;
    }
    return { ok: false, message };
  }
}

// Host a new lobby. See POST /api/lobby/.
export function hostLobby(name: string, username: string): Promise<LobbyResult> {
  return postLobby('/api/lobby/', { name, username });
}

// Join a lobby by its join code. See POST /api/lobby/join.
export function joinLobbyByCode(code: string, username: string): Promise<LobbyResult> {
  return postLobby('/api/lobby/join', { code, username });
}

// Fetch the current lobby from the session cookie. See GET /api/lobby.
export async function getCurrentLobby(): Promise<Lobby | undefined> {
  try {
    const response = await axios.get<DepthResponse<Lobby>>('/api/lobby');
    return response.data.data;
  } catch {
    return undefined;
  }
}

// Leave the current lobby. See POST /api/lobby/leave.
export async function leaveLobby(): Promise<void> {
  try {
    await axios.post('/api/lobby/leave');
  } catch {
    /* ignore: leaving is best-effort */
  }
}

// Keep the lobby alive while it is open. See POST /api/lobby/heartbeat.
export async function sendHeartbeat(): Promise<void> {
  try {
    await axios.post('/api/lobby/heartbeat');
  } catch {
    /* ignore: heartbeat is best-effort */
  }
}
