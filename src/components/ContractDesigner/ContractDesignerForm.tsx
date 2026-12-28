import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { z } from 'zod';

export const ContractFormSchema = z.object({
  title: z.string().min(1, 'Contract title is required').default('Untitled bounty'),
  amount: z.number().positive('Amount must be greater than zero').default(110.00),
  currency: z.string().default('USD'),
  description: z.string().optional(),
});

export type ContractFormData = z.infer<typeof ContractFormSchema>;

interface ContractDesignerFormProps {
  initialData?: Partial<ContractFormData>;
  onSubmit: (data: ContractFormData) => Promise<void> | void;
  onDraftSave?: (data: ContractFormData) => void;
}

export const ContractDesignerForm: React.FC<ContractDesignerFormProps> = ({
  initialData,
  onSubmit,
  onDraftSave,
}) => {
  const [formData, setFormData] = useState<ContractFormData>(() => {
    const parsed = ContractFormSchema.safeParse(initialData);
    return parsed.success ? parsed.data : {
      title: initialData?.title || 'Untitled bounty',
      amount: initialData?.amount ?? 110.00,
      currency: initialData?.currency || 'USD',
      description: initialData?.description || '',
    };
  });

  const [errors, setErrors] = useState<Record<string, string>>({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (onDraftSave) {
      onDraftSave(formData);
    }
  }, [formData, onDraftSave]);

  const handleChange = useCallback((field: keyof ContractFormData, value: any) => {
    setFormData(prev => {
      const updated = { ...prev, [field]: value };
      const result = ContractFormSchema.safeParse(updated);
      if (!result.success) {
        const formatted = result.error.format();
        setErrors(prevErr => ({
          ...prevErr,
          [field]: formatted[field]?._errors[0] || '',
        }));
      } else {
        setErrors(prevErr => {
          const nextErr = { ...prevErr };
          delete nextErr[field];
          return nextErr;
        });
      }
      return updated;
    });
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const validation = ContractFormSchema.safeParse(formData);
    if (!validation.success) {
      const formatted = validation.error.format();
      setErrors({
        title: formatted.title?._errors[0] || '',
        amount: formatted.amount?._errors[0] || '',
      });
      return;
    }

    setIsSubmitting(true);
    try {
      await onSubmit(validation.data);
    } finally {
      setIsSubmitting(false);
    }
  };

  const formattedPayButtonText = useMemo(() => {
    const amt = isNaN(formData.amount) ? 0 : formData.amount;
    return `Pay $${amt.toFixed(2)} credits`;
  }, [formData.amount]);

  return (
    <form onSubmit={handleSubmit} className="space-y-6 max-w-xl mx-auto p-6 bg-white shadow-md rounded-lg">
      <div>
        <label htmlFor="title" className="block text-sm font-medium text-gray-700">
          Contract Title
        </label>
        <input
          id="title"
          type="text"
          value={formData.title}
          onChange={(e) => handleChange('title', e.target.value)}
          className={`mt-1 block w-full rounded-md border ${errors.title ? 'border-red-500' : 'border-gray-300'} px-3 py-2 shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-indigo-500 sm:text-sm`}
          placeholder="Enter contract title..."
        />
        {errors.title && <p className="mt-2 text-sm text-red-600">{errors.title}</p>}
      </div>

      <div>
        <label htmlFor="amount" className="block text-sm font-medium text-gray-700">
          Bounty Amount ($)
        </label>
        <input
          id="amount"
          type="number"
          step="0.01"
          value={formData.amount}
          onChange={(e) => handleChange('amount', parseFloat(e.target.value))}
          className={`mt-1 block w-full rounded-md border ${errors.amount ? 'border-red-500' : 'border-gray-300'} px-3 py-2 shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-indigo-500 sm:text-sm`}
        />
        {errors.amount && <p className="mt-2 text-sm text-red-600">{errors.amount}</p>}
      </div>

      <div>
        <label htmlFor="description" className="block text-sm font-medium text-gray-700">
          Description
        </label>
        <textarea
          id="description"
          rows={4}
          value={formData.description}
          onChange={(e) => handleChange('description', e.target.value)}
          className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-indigo-500 sm:text-sm"
        />
      </div>

      <div>
        <button
          type="submit"
          disabled={isSubmitting}
          className="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50"
        >
          {isSubmitting ? 'Processing...' : formattedPayButtonText}
        </button>
      </div>
    </form>
  );
};
