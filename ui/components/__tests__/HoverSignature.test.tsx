import React from 'react';
import { render, screen } from '@testing-library/react';
import '@testing-library/jest-dom';
import { HoverSignature } from '../HoverSignature';

describe('HoverSignature UI Component', () => {
  const mockData = {
    label: 'compute(x: Int, y: String) -> Bool',
    documentation: 'Computes something important with inputs.',
    parameters: [
      { label: 'x', documentation: 'The integer factor' },
      { label: 'y', documentation: 'The string tag' }
    ]
  };

  it('renders signature and documentation correctly', () => {
    render(<HoverSignature data={mockData} activeParam={0} />);
    expect(screen.getByText(/compute/i)).toBeInTheDocument();
    expect(screen.getByText(/Computes something important/i)).toBeInTheDocument();
  });

  it('highlights the active parameter correctly', () => {
    render(<HoverSignature data={mockData} activeParam={1} />);
    const paramY = screen.getByText('y');
    expect(paramY).toHaveClass('active-parameter');
  });

  it('handles empty or missing parameters gracefully', () => {
    const emptyData = { label: 'foo() -> void', documentation: '', parameters: [] };
    render(<HoverSignature data={emptyData} activeParam={0} />);
    expect(screen.getByText('foo() -> void')).toBeInTheDocument();
  });
});
