import { SongSource } from '../sources';

// Dispatches to the player for a source's kind. Each concrete renderer is
// added in its own PR (#57 YouTube, #58 Spotify, #55 media + Aegis subtitles).
// Until then, every kind renders a placeholder.
export default function SourcePlayer({ source }: { source: SongSource }) {
  switch (source.kind) {
    default:
      return <p className="source-placeholder">Source "{source.kind}" is not supported yet.</p>;
  }
}
