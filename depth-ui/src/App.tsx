import * as React from 'react';
import logo from './karaoke_logo.jpg';
import './App.css';
import SongPlayer from './components/SongPlayer';
import SongList from './components/SongList';
import { SongMetadata } from './api';

export default function App() {
  const [currSong, setCurrSong] = React.useState<SongMetadata | null>(null);

  function renderPlayer() {
    if (currSong) {
      return <SongPlayer songJson={currSong} />;
    }
    return <h3>Please select a song to sing &lt;3</h3>;
  }

  return (
    <div className="App">
      <header className="App-header">
        <div style={{ display: 'flex', justifyContent: 'space-between', padding: '15px', margin: '15px' }}>
          <img src={logo} className="App-logo" alt="logo" />
          <SongList loadSongData={setCurrSong} />
        </div>

        {renderPlayer()}
      </header>
    </div>
  );
}
