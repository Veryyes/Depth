import * as React from 'react';
import { useNavigate } from 'react-router-dom';
import { joinLobbyByCode } from '../api';

export default function JoinLobby() {
  const navigate = useNavigate();
  const [code, setCode] = React.useState('');
  const [username, setUsername] = React.useState('');
  const [error, setError] = React.useState('');
  const [busy, setBusy] = React.useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!code.trim() || !username.trim()) {
      setError('Enter a lobby code and a username.');
      return;
    }
    setBusy(true);
    const result = await joinLobbyByCode(code.trim(), username.trim());
    setBusy(false);
    if (result.ok) {
      navigate('/lobby');
    } else {
      setError(result.message);
    }
  }

  return (
    <div className="screen">
      <h2 className="title">Join a lobby</h2>
      <form className="form" onSubmit={onSubmit}>
        <label className="field">
          Lobby code
          <input
            className="code-input"
            value={code}
            onChange={(e) => setCode(e.target.value.toUpperCase())}
            placeholder="ABCD"
            maxLength={4}
            autoCapitalize="characters"
            required
          />
        </label>
        <label className="field">
          Your username
          <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="bob" required />
        </label>
        {error && <p className="error">{error}</p>}
        <div className="button-row">
          <button type="button" className="secondary" onClick={() => navigate('/')}>
            Back
          </button>
          <button type="submit" className="big-button" disabled={busy}>
            {busy ? 'Joining…' : 'Join'}
          </button>
        </div>
      </form>
    </div>
  );
}
