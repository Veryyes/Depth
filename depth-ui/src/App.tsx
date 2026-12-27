import { BrowserRouter, Routes, Route } from 'react-router-dom';
import './App.css';
import { EvaShell } from './components/evangelion/shell';
import Home from './pages/Home';
import HostSetup from './pages/HostSetup';
import JoinLobby from './pages/JoinLobby';
import LobbyScreen from './pages/LobbyScreen';

export default function App() {
  // EvaShell provides the Evangelion UI theme: the console backdrop, the
  // --eu-* tokens, and the EVA fonts. The screens' CSS reads those tokens.
  // postProcessing is off: the WebGPU bloom/grain is Next-only and not wired
  // up on Vite.
  return (
    <EvaShell theme="original" postProcessing={false}>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/host" element={<HostSetup />} />
          <Route path="/join" element={<JoinLobby />} />
          <Route path="/lobby" element={<LobbyScreen />} />
        </Routes>
      </BrowserRouter>
    </EvaShell>
  );
}
