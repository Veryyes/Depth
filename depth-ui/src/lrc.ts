// Parser for LRC lyrics, the line-synced format LRCLIB returns in
// `syncedLyrics`. Each line starts with one or more `[mm:ss.xx]` time tags,
// then the lyric text. This converts LRC into the same KaraokeLine[] shape the
// Aegis renderer uses, so one component can show both sources.
//
// LRC is line-synced, not syllable-synced, so each line becomes a single
// syllable that spans the whole line. A line's end time is the start of the
// next line.

import { KaraokeLine, Syllable } from './ass';

interface RawLine {
  startMs: number;
  text: string;
}

// Parse one `[mm:ss.xx]` (or `[mm:ss.xxx]`) tag into milliseconds.
export function parseLrcTime(minutes: string, seconds: string, fraction: string): number {
  const frac = fraction ? Number((fraction + '000').slice(0, 3)) : 0;
  return (Number(minutes) * 60 + Number(seconds)) * 1000 + frac;
}

// Parse an LRC string into timed karaoke lines, sorted by start time.
export function parseLrc(lrc: string): KaraokeLine[] {
  const tag = /\[(\d{1,3}):(\d{1,2})(?:\.(\d{1,3}))?\]/g;
  const raw: RawLine[] = [];

  for (const line of lrc.split(/\r?\n/)) {
    tag.lastIndex = 0;
    const times: number[] = [];
    let match: RegExpExecArray | null;
    let lastEnd = 0;
    while ((match = tag.exec(line)) !== null) {
      times.push(parseLrcTime(match[1], match[2], match[3] ?? ''));
      lastEnd = tag.lastIndex;
    }
    if (times.length === 0) {
      continue; // No timestamp (e.g. a metadata tag like [ar:...]). Skip it.
    }
    const text = line.slice(lastEnd).trim();
    // A line can carry several timestamps; it then repeats at each one.
    for (const startMs of times) {
      raw.push({ startMs, text });
    }
  }

  raw.sort((a, b) => a.startMs - b.startMs);

  return raw.map((line, i) => {
    const endMs = i + 1 < raw.length ? raw[i + 1].startMs : line.startMs + 5000;
    const syllable: Syllable = {
      text: line.text,
      startMs: line.startMs,
      durationMs: endMs - line.startMs
    };
    return { startMs: line.startMs, endMs, syllables: [syllable] };
  });
}
