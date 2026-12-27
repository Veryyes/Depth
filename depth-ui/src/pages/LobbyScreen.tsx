import * as React from 'react';
import { useNavigate } from 'react-router-dom';
import { getCurrentLobby, leaveLobby, sendHeartbeat, Lobby, SongMetadata } from '../api';
import SongList from '../components/SongList';
import SongPlayer from '../components/SongPlayer';

const REFRESH_MS = 4000;
const HEARTBEAT_MS = 30000;

export default function LobbyScreen() {
  const navigate = useNavigate();
  const [lobby, setLobby] = React.useState<Lobby | null>(null);
  const [loaded, setLoaded] = React.useState(false);
  const [currSong, setCurrSong] = React.useState<SongMetadata | null>(null);

  React.useEffect(() => {
    let active = true;

    async function refresh() {
      const data = await getCurrentLobby();
      if (!active) return;
      if (data) {
        setLobby(data);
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
        <div>
          <h2 className="title">{lobby.name || 'Lobby'}</h2>
          <p className="join-code">
            Join code: <strong>{lobby.code}</strong>
          </p>
        </div>
        <button className="secondary" onClick={onLeave}>
          Leave
        </button>
      </header>

      <div className="lobby-body">
        <section className="participants">
          <h3>Participants ({lobby.participants.length})</h3>
          <ul>
            {lobby.participants.map((p) => (
              <li key={p}>{p}</li>
            ))}
          </ul>
        </section>

        <section className="karaoke">
          <SongList loadSongData={setCurrSong} />
          {currSong ? <SongPlayer songJson={currSong} /> : <h3>Please select a song to sing &lt;3</h3>}
        </section>
      </div>
    </div>
  );
}
