import { parseAssKaraoke, parseAssTime } from './ass';

test('parseAssTime reads H:MM:SS.cs into ms', () => {
  expect(parseAssTime('0:00:05.00')).toBe(5000);
  expect(parseAssTime('0:00:05.50')).toBe(5500);
  expect(parseAssTime('1:02:03.00')).toBe((1 * 3600 + 2 * 60 + 3) * 1000);
});

test('parseAssKaraoke splits \\k tags into timed syllables', () => {
  const ass = [
    '[Events]',
    'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text',
    'Dialogue: 0,0:00:05.00,0:00:08.00,Default,,0,0,0,,{\\k50}Hel{\\k30}lo {\\k100}world'
  ].join('\n');

  const lines = parseAssKaraoke(ass);
  expect(lines).toHaveLength(1);

  const line = lines[0];
  expect(line.startMs).toBe(5000);
  expect(line.endMs).toBe(8000);
  expect(line.syllables.map((s) => s.text)).toEqual(['Hel', 'lo ', 'world']);

  // 50cs = 500ms, 30cs = 300ms starting after the first.
  expect(line.syllables[0]).toMatchObject({ startMs: 5000, durationMs: 500 });
  expect(line.syllables[1]).toMatchObject({ startMs: 5500, durationMs: 300 });
  expect(line.syllables[2]).toMatchObject({ startMs: 5800, durationMs: 1000 });
});
