import { parseLrc, parseLrcTime } from './lrc';

test('parseLrcTime reads mm:ss.xx into ms', () => {
  expect(parseLrcTime('00', '05', '00')).toBe(5000);
  expect(parseLrcTime('00', '05', '50')).toBe(5500);
  expect(parseLrcTime('01', '02', '')).toBe((60 + 2) * 1000);
  expect(parseLrcTime('00', '01', '234')).toBe(1234);
});

test('parseLrc turns LRC lines into timed karaoke lines', () => {
  const lrc = ['[00:05.00]Hello world', '[00:08.50]Second line'].join('\n');
  const lines = parseLrc(lrc);

  expect(lines).toHaveLength(2);
  expect(lines[0].startMs).toBe(5000);
  expect(lines[0].endMs).toBe(8500); // ends where the next line starts
  expect(lines[0].syllables).toHaveLength(1);
  expect(lines[0].syllables[0].text).toBe('Hello world');
  expect(lines[0].syllables[0].durationMs).toBe(3500);
  expect(lines[1].startMs).toBe(8500);
});

test('parseLrc skips metadata tags and sorts by time', () => {
  const lrc = ['[ar:Some Artist]', '[00:08.00]B', '[00:04.00]A'].join('\n');
  const lines = parseLrc(lrc);

  expect(lines).toHaveLength(2);
  expect(lines[0].syllables[0].text).toBe('A');
  expect(lines[1].syllables[0].text).toBe('B');
});

test('parseLrc repeats a line that carries several timestamps', () => {
  const lines = parseLrc('[00:04.00][00:20.00]Chorus');
  expect(lines).toHaveLength(2);
  expect(lines[0].startMs).toBe(4000);
  expect(lines[1].startMs).toBe(20000);
  expect(lines[1].syllables[0].text).toBe('Chorus');
});
