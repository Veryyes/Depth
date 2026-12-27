import { BrowserRouter, Routes, Route } from 'react-router-dom';
import './App.css';
import Home from './pages/Home';
import HostSetup from './pages/HostSetup';
import JoinLobby from './pages/JoinLobby';
import LobbyScreen from './pages/LobbyScreen';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/host" element={<HostSetup />} />
        <Route path="/join" element={<JoinLobby />} />
        <Route path="/lobby" element={<LobbyScreen />} />
      </Routes>
    </BrowserRouter>
  );
}
