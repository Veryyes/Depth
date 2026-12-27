import { SongSource } from '../sources';
import YouTubePlayer from './YouTubePlayer';
import SpotifyPlayer from './SpotifyPlayer';
import MediaSubsPlayer from './MediaSubsPlayer';

// Dispatches to the player for a source's kind.
export default function SourcePlayer({ source }: { source: SongSource }) {
  switch (source.kind) {
    case 'youtube':
      return <YouTubePlayer videoId={source.videoId} />;
    case 'spotify':
      return <SpotifyPlayer trackId={source.trackId} />;
    case 'media':
      return <MediaSubsPlayer songId={source.songId} />;
    default:
      return <p className="source-placeholder">This song source is not supported yet.</p>;
  }
}
