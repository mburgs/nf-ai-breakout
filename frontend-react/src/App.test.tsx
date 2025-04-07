import * as React from 'react';
import { render, screen } from '@testing-library/react';
import '@testing-library/jest-dom';
import App from './App';

test('renders submit button', () => {
  render(<App />);
  // BUG FE8: Looks for "Submit" but the button has "submit"
  expect(screen.getByText(/Submit/)).toBeInTheDocument();
});
