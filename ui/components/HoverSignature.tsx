import React, { useEffect, useState } from 'react';

interface HoverSignatureProps {
  symbol: string;
  position: { x: number; y: number };
  fetchSignature: (symbol: string) => Promise<string>;
  onClose?: () => void;
}

export const HoverSignature: React.FC<HoverSignatureProps> = ({
  symbol,
  position,
  fetchSignature,
  onClose,
}) => {
  const [signature, setSignature] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let isMounted = true;
    setLoading(true);
    setError(null);

    fetchSignature(symbol)
      .then((sig) => {
        if (isMounted) {
          setSignature(sig);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (isMounted) {
          setError(err.message || 'Failed to fetch signature');
          setLoading(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, [symbol, fetchSignature]);

  return (
    <div
      role="tooltip"
      aria-label="LSP Hover Signature"
      className="absolute z-50 max-w-md p-3 text-sm bg-slate-900 text-slate-100 rounded-lg shadow-xl border border-slate-700 font-mono transition-opacity duration-150"
      style={{ top: position.y + 8, left: position.x + 8 }}
    >
      <div className="flex items-center justify-between pb-1 mb-2 border-b border-slate-700">
        <span className="font-bold text-indigo-400">{symbol}</span>
        {onClose && (
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-200 text-xs px-1 rounded"
            aria-label="Close hover"
          >
            ✕
          </button>
        )}
      </div>
      {loading && (
        <div className="flex items-center space-x-2 text-slate-400">
          <div className="w-3 h-3 border-2 border-indigo-400 border-t-transparent rounded-full animate-spin" />
          <span>Loading signature...</span>
        </div>
      )}
      {error && <div className="text-rose-400">Error: {error}</div>}
      {!loading && !error && (
        <pre className="whitespace-pre-wrap overflow-x-auto text-xs text-slate-200">
          {signature}
        </pre>
      )}
    </div>
  );
};
