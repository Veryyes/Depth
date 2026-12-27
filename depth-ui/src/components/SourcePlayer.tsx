import { SongSource } from '../sources';
import YouTubePlayer from './YouTubePlayer';
import SpotifyPlayer from './SpotifyPlayer';

// Dispatches to the player for a source's kind. The media + Aegis subtitles
// renderer is added in its own PR (#55).
export default function SourcePlayer({ source }: { source: SongSource }) {
  switch (source.kind) {
    case 'youtube':
      return <YouTubePlayer videoId={source.videoId} />;
    case 'spotify':
      return <SpotifyPlayer trackId={source.trackId} />;
    default:
      return <p className="source-placeholder">Source "{source.kind}" is not supported yet.</p>;
  }
}
