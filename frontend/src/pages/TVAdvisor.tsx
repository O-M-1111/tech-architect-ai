import { Tv } from 'lucide-react';
import { AdvisorPage } from '@/components/advisor/AdvisorPage';
import type { PreferenceField, PreferenceValues } from '@/types/advisor';

const fields: PreferenceField[] = [
  { type: 'slider', key: 'budget', label: 'Budget', min: 15000, max: 300000, step: 5000, format: (v) => `Rs ${v.toLocaleString('en-IN')}` },
  { type: 'checkbox', key: 'usage', label: 'Primary Usage', options: ['Movies', 'Gaming', 'Sports', 'Mixed Use'] },
  { type: 'select', key: 'brand', label: 'Brand Preference', options: ['No Preference', 'LG', 'Samsung', 'Sony', 'TCL'] },
];

const initialValues: PreferenceValues = {
  budget: 100000,
  usage: ['Movies'],
  brand: 'No Preference',
};

const usageKeyMap: Record<string, string> = {
  'Movies': 'movies',
  'Gaming': 'gaming',
  'Sports': 'sports',
  'Mixed Use': 'mixed use',
};

export function TVAdvisor() {
  return (
    <AdvisorPage
      category="tv"
      title="TV Advisor"
      icon={Tv}
      fields={fields}
      initialValues={initialValues}
      usageKeyMap={usageKeyMap}
    />
  );
}
