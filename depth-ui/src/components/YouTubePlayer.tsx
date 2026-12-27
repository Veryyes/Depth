import './component.css';

// Embeds a YouTube video. The karaoke lyrics are baked into the video, so
// this is just a player; native YouTube controls handle play and pause.
export default function YouTubePlayer({ videoId }: { videoId: string }) {
  const src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(videoId)}`;
  return (
    <div className="video-embed">
      <iframe
        src={src}
        title="YouTube karaoke video"
        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
        allowFullScreen
      />
    </div>
  );
}
