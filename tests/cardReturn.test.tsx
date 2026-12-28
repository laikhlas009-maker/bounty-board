// tests/cardReturn.test.tsx
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { Provider } from 'react-redux';
import { store } from '../src/store';
import CardReturn from '../src/components/CardReturn';
import * as api from '../src/api/bountyApi';

describe('CardReturn component', () => {
  beforeEach(() => {
    jest.spyOn(api, 'returnCard').mockResolvedValue({ success: true });
  });

  it('renders and submits', async () => {
    render(
      <Provider store={store}>
        <CardReturn bountyId={1} userId="alice" />
      </Provider>
    );
    fireEvent.change(screen.getByPlaceholderText(/Enter card ID/i), { target: { value: 'card-123' } });
    fireEvent.click(screen.getByText(/Return Card/i));
    expect(await screen.findByText(/Returning.../i)).toBeInTheDocument();
  });
});
