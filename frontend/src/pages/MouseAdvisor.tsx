import { Mouse } from 'lucide-react';
import { AdvisorPage } from '@/components/advisor/AdvisorPage';
import type { PreferenceField, PreferenceValues } from '@/types/advisor';

const fields: PreferenceField[] = [
  { type: 'slider', key: 'budget', label: 'Budget', min: 1000, max: 20000, step: 500, format: (v) => `₹${v.toLocaleString('en-IN')}` },
  { type: 'checkbox', key: 'usage', label: 'Primary Usage', options: ['Gaming', 'Competitive FPS', 'Office & Productivity', 'General Use'] },
  { type: 'select', key: 'brand', label: 'Brand Preference', options: ['No Preference', 'Logitech', 'Razer', 'HyperX', 'SteelSeries', 'Zowie', 'ASUS', 'Corsair'] },
];

const initialValues: PreferenceValues = {
  budget: 8000,
  usage: ['Gaming'],
  brand: 'No Preference',
};

const usageKeyMap: Record<string, string> = {
  'Gaming': 'gaming',
  'Competitive FPS': 'fps',
  'Office & Productivity': 'office',
  'General Use': 'general',
};

export function MouseAdvisor() {
  return (
    <AdvisorPage
      category="mouse"
      title="Mouse Advisor"
      plural="Mice"
      icon={Mouse}
      fields={fields}
      initialValues={initialValues}
      usageKeyMap={usageKeyMap}
    />
  );
}
