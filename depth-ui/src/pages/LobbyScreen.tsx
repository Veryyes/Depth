import * as React from 'react';
import { useNavigate } from 'react-router-dom';
import { fetchQueue, getCurrentLobby, leaveLobby, sendHeartbeat, Lobby, SongMetadata } from '../api';
import { Song } from '../types.d';
import SongList from '../components/SongList';
import SongPlayer from '../components/SongPlayer';
import SongPicker from '../components/SongPicker';

const REFRESH_MS = 4000;
const HEARTBEAT_MS = 30000;

export default function LobbyScreen() {
  const navigate = useNavigate();
  const [lobby, setLobby] = React.useState<Lobby | null>(null);
  const [queue, setQueue] = React.useState<Song[]>([]);
  const [loaded, setLoaded] = React.useState(false);
  const [currSong, setCurrSong] = React.useState<SongMetadata | null>(null);
  const [pickerOpen, setPickerOpen] = React.useState(false);

  React.useEffect(() => {
    let active = true;

    async function refresh() {
      const data = await getCurrentLobby();
      if (!active) return;
      if (data) {
        setLobby(data);
        const songs = await fetchQueue();
        if (active) setQueue(songs);
      } else {
        navigate('/'); // no active lobby cookie -> back to the front page
      }
      setLoaded(true);
    }

    refresh();
    const poll = setInterval(refresh, REFRESH_MS);
    const beat = setInterval(sendHeartbeat, HEARTBEAT_MS);
    return () => {
      active = false;
      clearInterval(poll);
      clearInterval(beat);
    };
  }, [navigate]);

  async function onLeave() {
    await leaveLobby();
    navigate('/');
  }

  if (!loaded) {
    return (
      <div className="screen">
        <p>Loading…</p>
      </div>
    );
  }
  if (!lobby) {
    return null;
  }

  return (
    <div className="lobby">
      <header className="lobby-header">
        <h2 className="title">{lobby.name || 'Lobby'}</h2>
        <button className="secondary" onClick={onLeave}>
          Leave
        </button>
      </header>

      <aside className="queue corner corner-tl">
        <h3>Queue ({queue.length})</h3>
        <ul>
          {queue.map((song, i) => (
            <li key={`${song.id}-${i}`}>{song.title}</li>
          ))}
        </ul>
      </aside>

      <section className="karaoke-center">
        <SongList loadSongData={setCurrSong} />
        {currSong ? <SongPlayer songJson={currSong} /> : <h3 className="prompt">Please select a song to sing &lt;3</h3>}
        <button className="secondary" onClick={() => setPickerOpen(true)}>
          Browse songs
        </button>
      </section>

      {pickerOpen && <SongPicker onClose={() => setPickerOpen(false)} />}

      <aside className="participants corner corner-bl">
        <h3>Participants ({lobby.participants.length})</h3>
        <ul>
          {lobby.participants.map((p) => (
            <li key={p}>{p}</li>
          ))}
        </ul>
      </aside>

      <div className="join-code corner corner-br">
        <span className="join-code-label">Join code</span>
        <strong>{lobby.code}</strong>
      </div>
    </div>
  );
}
