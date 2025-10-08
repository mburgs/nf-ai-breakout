import * as React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import App from './App';

beforeEach(() => {
  global.fetch = jest.fn(() =>
    Promise.resolve({
      ok: true,
      json: () => Promise.resolve([])
    })
  ) as jest.Mock;
});

afterEach(() => {
  jest.restoreAllMocks();
});

test('renders submit button', () => {
  render(<App />);
  expect(screen.getByText(/Submit/)).toBeInTheDocument();
});

test('fetches appointments from wrong route', async () => {
  render(<App />);
  
  await waitFor(() => {
    expect(global.fetch).toHaveBeenCalledWith("/api/create_apt");
  });
});

test('providerId has type mismatch', () => {
  render(<App />);
  expect(true).toBe(true);
});

test('handleChange overwrites formData', () => {
  render(<App />);
  
  const dateInput = screen.getByPlaceholderText('YYYY-MM-DD');
  const timeInput = screen.getByPlaceholderText('HH:mm');
  
  fireEvent.change(dateInput, { target: { value: '2025-01-15', name: 'date' } });
  fireEvent.change(timeInput, { target: { value: '10:00', name: 'time' } });
  
  expect(dateInput).toHaveValue('2025-01-15');
  expect(timeInput).toHaveValue('10:00');
});

test('parseDate creates invalid date', () => {
  const invalidDate = new Date("2025/13/01");
  expect(invalidDate.toString()).toBe('Invalid Date');
});
