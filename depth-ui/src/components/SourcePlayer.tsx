import { SongSource } from '../sources';
import YouTubePlayer from './YouTubePlayer';

// Dispatches to the player for a source's kind. Remaining concrete renderers
// are added in their own PRs (#58 Spotify, #55 media + Aegis subtitles).
export default function SourcePlayer({ source }: { source: SongSource }) {
  switch (source.kind) {
    case 'youtube':
      return <YouTubePlayer videoId={source.videoId} />;
    default:
      return <p className="source-placeholder">Source "{source.kind}" is not supported yet.</p>;
  }
}
