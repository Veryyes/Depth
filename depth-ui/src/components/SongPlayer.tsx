import * as React from 'react';
import { songAudioUrl, SongMetadata } from '../api';

export default function SongPlayer({ songJson }: { songJson: SongMetadata }) {
  const audioRef = React.useRef<HTMLAudioElement>(null);
  const songURI = songJson.id != null ? songAudioUrl(songJson.id) : '';

  React.useEffect(() => {
    if (audioRef.current) {
      audioRef.current.load();
    }
  }, [songJson]);

  return (
    <div>
      <audio ref={audioRef} controls>
        <source src={songURI} type="audio/mpeg" />
        Your browser does not support the audio element.
      </audio>
      {/*
        Timed lyrics (the mapping of {start, end, lyrics}) are deferred.
        The backend returns lyrics_data as raw file text of an undefined
        format. See the follow-up issue for the lyrics format and the
        synced-lyrics display.
      */}
      <h4>Timed lyrics are not available yet.</h4>
    </div>
  );
}
