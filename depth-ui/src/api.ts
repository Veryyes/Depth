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
      params: { limit, offset },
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
