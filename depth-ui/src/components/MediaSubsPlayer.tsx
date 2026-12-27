import * as React from 'react';
import './component.css';
import { fetchSongMetadata, songAudioUrl } from '../api';
import { KaraokeLine, parseAssKaraoke } from '../ass';

// Plays a media file (a SongEntry) and renders its Aegis/ASS karaoke
// subtitles, highlighting each syllable in time. The song's lyrics_data is
// the ASS content. Implements the timed-lyrics behavior from #41.
export default function MediaSubsPlayer({ songId }: { songId: number }) {
  const audioRef = React.useRef<HTMLAudioElement>(null);
  const [lines, setLines] = React.useState<KaraokeLine[]>([]);
  const [elapsedMs, setElapsedMs] = React.useState(0);

  React.useEffect(() => {
    let active = true;
    fetchSongMetadata(songId).then((meta) => {
      if (active && meta) {
        setLines(parseAssKaraoke(meta.lyrics_data || ''));
      }
    });
    return () => {
      active = false;
    };
  }, [songId]);

  function onTimeUpdate() {
    if (audioRef.current) {
      setElapsedMs(audioRef.current.currentTime * 1000);
    }
  }

  const current = lines.find((l) => elapsedMs >= l.startMs && elapsedMs < l.endMs);

  return (
    <div className="media-subs">
      <audio ref={audioRef} src={songAudioUrl(songId)} controls onTimeUpdate={onTimeUpdate} />
      <div className="karaoke-line">
        {current ? (
          current.syllables.map((syl, i) => {
            const done = elapsedMs >= syl.startMs + syl.durationMs;
            const singing = elapsedMs >= syl.startMs && !done;
            return (
              <span key={i} className={done ? 'syl done' : singing ? 'syl singing' : 'syl'}>
                {syl.text}
              </span>
            );
          })
        ) : (
          <span>&nbsp;</span>
        )}
      </div>
    </div>
  );
}
