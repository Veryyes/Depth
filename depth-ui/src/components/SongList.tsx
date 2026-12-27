import * as React from 'react';
import { fetchSongs, fetchSongMetadata, SongMetadata } from '../api';
import { Song } from '../types.d';
import './component.css';

export default function SongList({ loadSongData }: { loadSongData: (song: SongMetadata) => void }) {
  const [songList, setSongList] = React.useState<Song[]>([]);

  async function loadSong(e: React.MouseEvent, song: Song) {
    e.preventDefault();
    const metadata = await fetchSongMetadata(song.id);
    if (metadata) {
      loadSongData(metadata);
    }
  }

  React.useEffect(() => {
    const fetchData = async () => {
      const page = await fetchSongs();
      setSongList(page?.songs ?? []);
    };
    fetchData();
  }, []);

  return (
    <div className="song-list">
      {songList?.map((songInfo: Song, index: number) => (
        <React.Fragment key={songInfo.id ?? index}>
          <button className="song-button" onClick={(e) => loadSong(e, songInfo)}>
            "{songInfo.title}" - {songInfo.artist}
          </button>
          <br />
        </React.Fragment>
      ))}
    </div>
  );
}
