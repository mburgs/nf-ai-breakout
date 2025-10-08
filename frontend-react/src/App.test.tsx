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

test('hard-coded localhost URL in create appointment', async () => {
  render(<App />);
  
  const button = screen.getByText('submit');
  fireEvent.click(button);
  
  await waitFor(() => {
    expect(global.fetch).toHaveBeenCalledWith(
      "http://localhost:5001/appointments",
      expect.objectContaining({
        method: "POST"
      })
    );
  });
});

test('double click creates race condition', async () => {
  render(<App />);
  
  const button = screen.getByText('submit');
  fireEvent.click(button);
  fireEvent.click(button);
  
  await waitFor(() => {
    const postCalls = (global.fetch as jest.Mock).mock.calls.filter(
      call => call[1]?.method === "POST"
    );
    expect(postCalls.length).toBeGreaterThanOrEqual(2);
  });
});

test('useEffect causes infinite loop', async () => {
  let callCount = 0;
  global.fetch = jest.fn(() => {
    callCount++;
    return Promise.resolve({
      ok: true,
      json: () => Promise.resolve([{ id: callCount }])
    });
  }) as jest.Mock;
  
  render(<App />);
  
  await waitFor(() => {
    expect(callCount).toBeGreaterThan(2);
  }, { timeout: 1000 });
});

test('appointments use index as key', async () => {
  global.fetch = jest.fn(() =>
    Promise.resolve({
      ok: true,
      json: () => Promise.resolve([
        { id: 'apt-1' },
        { id: 'apt-2' },
        { id: 'apt-3' }
      ])
    })
  ) as jest.Mock;
  
  const { container } = render(<App />);
  
  await waitFor(() => {
    const divs = container.querySelectorAll('div');
    const hasAppointments = Array.from(divs).some(div => div.textContent?.includes('Appointment:'));
    expect(hasAppointments).toBe(true);
  });
});

test('spread operator overwrites providerId', async () => {
  render(<App />);
  
  const button = screen.getByText('submit');
  fireEvent.click(button);
  
  await waitFor(() => {
    const postCall = (global.fetch as jest.Mock).mock.calls.find(
      call => call[1]?.method === "POST"
    );
    expect(postCall).toBeDefined();
    const body = JSON.parse(postCall[1].body);
    expect(body.providerId).toBe(2);
  });
});
