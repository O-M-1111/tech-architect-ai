import { Monitor } from 'lucide-react';
import { AdvisorPage } from '@/components/advisor/AdvisorPage';
import type { PreferenceField, PreferenceValues } from '@/types/advisor';

const fields: PreferenceField[] = [
  { type: 'slider', key: 'budget', label: 'Budget', min: 8000, max: 100000, step: 1000, format: (v) => `Rs ${v.toLocaleString('en-IN')}` },
  { type: 'checkbox', key: 'usage', label: 'Primary Usage', options: ['Gaming', 'Editing', 'Programming', 'Content Creation'] },
  { type: 'select', key: 'brand', label: 'Brand Preference', options: ['No Preference', 'LG', 'Acer', 'Gigabyte', 'MSI'] },
];

const initialValues: PreferenceValues = {
  budget: 30000,
  usage: ['Gaming'],
  brand: 'No Preference',
};

const usageKeyMap: Record<string, string> = {
  'Gaming': 'gaming',
  'Editing': 'editing',
  'Programming': 'programming',
  'Content Creation': 'content creation',
};

export function MonitorAdvisor() {
  return (
    <AdvisorPage
      category="monitor"
      title="Monitor Advisor"
      icon={Monitor}
      fields={fields}
      initialValues={initialValues}
      usageKeyMap={usageKeyMap}
    />
  );
}
