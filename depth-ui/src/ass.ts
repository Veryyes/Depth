// Minimal parser for Aegis / ASS (Advanced SubStation Alpha) karaoke.
// It reads Dialogue lines and their \k karaoke timing tags into timed
// syllables, so the player can highlight each syllable in time.

export interface Syllable {
  text: string;
  startMs: number;
  durationMs: number;
}

export interface KaraokeLine {
  startMs: number;
  endMs: number;
  syllables: Syllable[];
}

// Parse an ASS timestamp "H:MM:SS.cs" (centiseconds) into milliseconds.
export function parseAssTime(value: string): number {
  const m = /^(\d+):(\d{1,2}):(\d{1,2})(?:\.(\d{1,2}))?$/.exec(value.trim());
  if (!m) {
    return 0;
  }
  const hours = Number(m[1]);
  const minutes = Number(m[2]);
  const seconds = Number(m[3]);
  const centis = m[4] ? Number(m[4].padEnd(2, '0')) : 0;
  return ((hours * 60 + minutes) * 60 + seconds) * 1000 + centis * 10;
}

// Split the dialogue text's \k tags into timed syllables. A \k / \kf / \ko
// tag gives the duration (centiseconds) of the syllable text that follows it.
function parseKaraokeText(text: string, lineStartMs: number): Syllable[] {
  const syllables: Syllable[] = [];
  let cursor = lineStartMs;

  // Any text before the first override block has no karaoke timing.
  const lead = /^([^{]*)/.exec(text);
  if (lead && lead[1]) {
    syllables.push({ text: lead[1], startMs: cursor, durationMs: 0 });
  }

  const block = /\{([^}]*)\}([^{]*)/g;
  let match: RegExpExecArray | null;
  while ((match = block.exec(text)) !== null) {
    const tag = match[1];
    const syllableText = match[2];
    const k = /\\k[fo]?(\d+)/.exec(tag);
    const durationMs = k ? Number(k[1]) * 10 : 0;
    if (syllableText) {
      syllables.push({ text: syllableText, startMs: cursor, durationMs });
    }
    cursor += durationMs;
  }

  return syllables;
}

// Parse an ASS file's Dialogue lines into karaoke lines.
export function parseAssKaraoke(ass: string): KaraokeLine[] {
  const lines: KaraokeLine[] = [];
  for (const raw of ass.split(/\r?\n/)) {
    if (!raw.startsWith('Dialogue:')) {
      continue;
    }
    // Fields: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text.
    // Only the first 9 commas are field separators; Text may contain commas.
    const body = raw.slice('Dialogue:'.length);
    const fields = splitFirst(body, ',', 9);
    if (fields.length < 10) {
      continue;
    }
    const startMs = parseAssTime(fields[1]);
    const endMs = parseAssTime(fields[2]);
    lines.push({ startMs, endMs, syllables: parseKaraokeText(fields[9], startMs) });
  }
  return lines;
}

// Split on `sep`, but only the first `limit` times; the remainder is one field.
function splitFirst(text: string, sep: string, limit: number): string[] {
  const parts: string[] = [];
  let rest = text;
  for (let i = 0; i < limit; i++) {
    const idx = rest.indexOf(sep);
    if (idx === -1) {
      break;
    }
    parts.push(rest.slice(0, idx));
    rest = rest.slice(idx + 1);
  }
  parts.push(rest);
  return parts;
}
