import * as React from 'react';
import { fetchSongs, SongPage } from '../api';

const PAGE_SIZE = 10;

// A non-modal song browser. It floats in the center and covers the visuals
// behind it, but it has no blocking backdrop and sits below the karaoke lyrics
// (see .karaoke-line z-index), so a playing song's lyrics stay visible.
export default function SongPicker({ onClose }: { onClose: () => void }) {
  const [page, setPage] = React.useState(0);
  const [data, setData] = React.useState<SongPage | undefined>(undefined);

  React.useEffect(() => {
    let active = true;
    fetchSongs(PAGE_SIZE, page * PAGE_SIZE).then((result) => {
      if (active) setData(result);
    });
    return () => {
      active = false;
    };
  }, [page]);

  const total = data?.total ?? 0;
  const pageCount = Math.max(1, Math.ceil(total / PAGE_SIZE));
  const songs = data?.songs ?? [];

  return (
    <section className="song-picker" role="region" aria-label="Browse songs">
      <div className="song-picker-head">
        <h3>Browse songs</h3>
        <button className="secondary" onClick={onClose}>
          Close
        </button>
      </div>

      <ul className="song-picker-list">
        {songs.map((song) => (
          <li key={song.id}>
            {song.title}
            {song.artist ? ` — ${song.artist}` : ''}
          </li>
        ))}
        {data && songs.length === 0 && <li className="muted">No songs available.</li>}
      </ul>

      <div className="song-picker-pager">
        <button className="secondary" onClick={() => setPage((p) => Math.max(0, p - 1))} disabled={page === 0}>
          Prev
        </button>
        <span>
          Page {page + 1} of {pageCount}
        </span>
        <button className="secondary" onClick={() => setPage((p) => Math.min(pageCount - 1, p + 1))} disabled={page + 1 >= pageCount}>
          Next
        </button>
      </div>
    </section>
  );
}
