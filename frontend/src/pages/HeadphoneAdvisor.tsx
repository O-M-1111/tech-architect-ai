import { Headphones } from 'lucide-react';
import { AdvisorPage } from '@/components/advisor/AdvisorPage';
import type { PreferenceField, PreferenceValues } from '@/types/advisor';

const fields: PreferenceField[] = [
  { type: 'slider', key: 'budget', label: 'Budget', min: 2000, max: 50000, step: 500, format: (v) => `Rs ${v.toLocaleString('en-IN')}` },
  { type: 'checkbox', key: 'usage', label: 'Primary Usage', options: ['Gaming', 'Music', 'Movies', 'Calls'] },
  { type: 'select', key: 'brand', label: 'Brand Preference', options: ['No Preference', 'Sony', 'Razer', 'JBL', 'HyperX'] },
];

const initialValues: PreferenceValues = {
  budget: 10000,
  usage: ['Gaming', 'Music'],
  brand: 'No Preference',
};

const usageKeyMap: Record<string, string> = {
  'Gaming': 'gaming',
  'Music': 'music',
  'Movies': 'movies',
  'Calls': 'calls',
};

export function HeadphoneAdvisor() {
  return (
    <AdvisorPage
      category="headphone"
      title="Headphone Advisor"
      icon={Headphones}
      fields={fields}
      initialValues={initialValues}
      usageKeyMap={usageKeyMap}
    />
  );
}
