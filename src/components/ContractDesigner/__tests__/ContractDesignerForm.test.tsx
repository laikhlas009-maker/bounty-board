import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import { ContractDesignerForm } from '../ContractDesignerForm';

describe('ContractDesignerForm', () => {
  test('renders with initial default values correctly', () => {
    render(<ContractDesignerForm onSubmit={() => {}} />);
    
    const titleInput = screen.getByLabelText(/Contract Title/i) as HTMLInputElement;
    const amountInput = screen.getByLabelText(/Bounty Amount/i) as HTMLInputElement;
    const payButton = screen.getByRole('button', { name: /Pay \$110\.00 credits/i });

    expect(titleInput.value).toBe('Untitled bounty');
    expect(amountInput.value).toBe('110');
    expect(payButton).toBeInTheDocument();
  });

  test('updates pay button text dynamically when amount changes', async () => {
    render(<ContractDesignerForm onSubmit={() => {}} />);
    
    const amountInput = screen.getByLabelText(/Bounty Amount/i);
    fireEvent.change(amountInput, { target: { value: '250.50' } });

    const payButton = screen.getByRole('button', { name: /Pay \$250\.50 credits/i });
    expect(payButton).toBeInTheDocument();
  });

  test('submits valid form data successfully', async () => {
    const handleSubmit = jest.fn();
    render(<ContractDesignerForm onSubmit={handleSubmit} initialData={{ title: 'Custom Bounty', amount: 150 }} />);

    const payButton = screen.getByRole('button', { name: /Pay \$150\.00 credits/i });
    fireEvent.click(payButton);

    await waitFor(() => {
      expect(handleSubmit).toHaveBeenCalledWith(expect.objectContaining({
        title: 'Custom Bounty',
        amount: 150,
      }));
    });
  });
});
