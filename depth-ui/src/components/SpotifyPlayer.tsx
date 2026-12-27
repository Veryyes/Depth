// Spotify source (#58). Scaffold only. Full playback needs the Spotify Web
// Playback SDK and a connected Spotify Premium account, and the lyrics source
// is still to be confirmed. This surfaces the track and the connect step.
export default function SpotifyPlayer({ trackId }: { trackId: string }) {
  return (
    <div className="spotify-player">
      <p>
        Spotify track: <code>{trackId}</code>
      </p>
      <p>Spotify playback needs a connected Spotify Premium account. Playback and lyrics are not wired up yet (see issue #58).</p>
      <a className="big-button" href="/api/spotify/login">
        Connect Spotify
      </a>
    </div>
  );
}
