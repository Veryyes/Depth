import { useNavigate } from 'react-router-dom';
import logo from '../karaoke_logo.jpg';

export default function Home() {
  const navigate = useNavigate();

  return (
    <div className="screen">
      <img src={logo} className="home-logo" alt="Depth karaoke logo" />
      <h1 className="title">Depth Karaoke</h1>
      <div className="button-column">
        <button className="big-button" onClick={() => navigate('/host')}>
          Host a lobby
        </button>
        <button className="big-button" onClick={() => navigate('/join')}>
          Join a lobby
        </button>
      </div>
    </div>
  );
}
