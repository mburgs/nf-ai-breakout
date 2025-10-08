import * as React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import App from './App';

test('renders submit button', () => {
  render(<App />);
  // BUG FE8: Looks for "Submit" but the button has "submit"
  expect(screen.getByText(/Submit/)).toBeInTheDocument();
});

test('double clicking submit button causes race condition (FE5)', async () => {
  const mockFetch = jest.fn((url, options) => {
    if (url === '/api/create_apt' || !options?.method) {
      return Promise.resolve({
        json: () => Promise.resolve([]),
      });
    }
    return Promise.resolve({
      json: () => Promise.resolve({ id: 1, status: 'created' }),
    });
  });
  global.fetch = mockFetch as any;

  render(<App />);
  
  await waitFor(() => {
    expect(mockFetch).toHaveBeenCalledTimes(1);
  });
  
  mockFetch.mockClear();
  
  const submitButton = screen.getByText(/submit/i);
  
  fireEvent.click(submitButton);
  fireEvent.click(submitButton);
  
  await waitFor(() => {
    expect(mockFetch).toHaveBeenCalledTimes(2);
  });
  
  const calls = mockFetch.mock.calls;
  expect(calls[0][0]).toBe('http://localhost:5001/appointments');
  expect(calls[1][0]).toBe('http://localhost:5001/appointments');
  expect(calls[0][1].method).toBe('POST');
  expect(calls[1][1].method).toBe('POST');
});
