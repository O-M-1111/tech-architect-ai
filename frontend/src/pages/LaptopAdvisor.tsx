import { Laptop } from 'lucide-react';
import { AdvisorPage } from '@/components/advisor/AdvisorPage';
import type { PreferenceField, PreferenceValues } from '@/types/advisor';

const fields: PreferenceField[] = [
  { type: 'slider', key: 'budget', label: 'Budget', min: 40000, max: 250000, step: 5000, format: (v) => `₹${v.toLocaleString('en-IN')}` },
  { type: 'checkbox', key: 'usage', label: 'Primary Usage', options: ['Gaming', 'Creative Work', 'Programming', 'Battery Life', 'General Use'] },
  { type: 'select', key: 'brand', label: 'Brand Preference', options: ['No Preference', 'Apple', 'ASUS', 'Lenovo', 'Dell', 'Acer', 'HP', 'MSI'] },
];

const initialValues: PreferenceValues = {
  budget: 100000,
  usage: ['Programming', 'General Use'],
  brand: 'No Preference',
};

const usageKeyMap: Record<string, string> = {
  'Gaming': 'gaming',
  'Creative Work': 'creative',
  'Programming': 'programming',
  'Battery Life': 'battery',
  'General Use': 'general',
};

export function LaptopAdvisor() {
  return (
    <AdvisorPage
      category="laptop"
      title="Laptop Advisor"
      plural="Laptops"
      icon={Laptop}
      fields={fields}
      initialValues={initialValues}
      usageKeyMap={usageKeyMap}
    />
  );
}
