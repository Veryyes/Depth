import { render, screen } from '@testing-library/react';
import { EvaShell } from './shell';

test('EvaShell renders its children', () => {
  render(
    <EvaShell theme="original">
      <span>panel</span>
    </EvaShell>
  );
  expect(screen.getByText('panel')).toBeInTheDocument();
});
