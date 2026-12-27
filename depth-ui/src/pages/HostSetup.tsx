import * as React from 'react';
import { useNavigate } from 'react-router-dom';
import { hostLobby } from '../api';

export default function HostSetup() {
  const navigate = useNavigate();
  const [name, setName] = React.useState('');
  const [username, setUsername] = React.useState('');
  const [error, setError] = React.useState('');
  const [busy, setBusy] = React.useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!username.trim()) {
      setError('Enter a username.');
      return;
    }
    setBusy(true);
    const result = await hostLobby(name.trim(), username.trim());
    setBusy(false);
    if (result.ok) {
      navigate('/lobby');
    } else {
      setError(result.message);
    }
  }

  return (
    <div className="screen">
      <h2 className="title">Host a lobby</h2>
      <form className="form" onSubmit={onSubmit}>
        <label className="field">
          Lobby name
          <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Friday Karaoke" />
        </label>
        <label className="field">
          Your username
          <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="alice" required />
        </label>
        {error && <p className="error">{error}</p>}
        <div className="button-row">
          <button type="button" className="secondary" onClick={() => navigate('/')}>
            Back
          </button>
          <button type="submit" className="big-button" disabled={busy}>
            {busy ? 'Creating…' : 'Done'}
          </button>
        </div>
      </form>
    </div>
  );
}
