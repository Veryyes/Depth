import { render, screen } from '@testing-library/react';
import App from './App';

test('home screen shows host and join options', () => {
  render(<App />);
  expect(screen.getByText(/host a lobby/i)).toBeInTheDocument();
  expect(screen.getByText(/join a lobby/i)).toBeInTheDocument();
});
