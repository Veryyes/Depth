import { render, screen } from '@testing-library/react';
import App from './App';

test('shows the song prompt when no song is selected', () => {
  render(<App />);
  expect(screen.getByText(/please select a song/i)).toBeInTheDocument();
});
