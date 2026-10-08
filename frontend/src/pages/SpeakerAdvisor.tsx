import { Speaker } from 'lucide-react';
import { AdvisorPage } from '@/components/advisor/AdvisorPage';
import type { PreferenceField, PreferenceValues } from '@/types/advisor';

const fields: PreferenceField[] = [
  { type: 'slider', key: 'budget', label: 'Budget', min: 2000, max: 80000, step: 500, format: (v) => `Rs ${v.toLocaleString('en-IN')}` },
  { type: 'checkbox', key: 'usage', label: 'Primary Usage', options: ['Music', 'Movies', 'Gaming', 'TV Use'] },
  { type: 'select', key: 'brand', label: 'Brand Preference', options: ['No Preference', 'Marshall', 'JBL', 'Sony', 'Bose'] },
];

const initialValues: PreferenceValues = {
  budget: 20000,
  usage: ['Music'],
  brand: 'No Preference',
};

const usageKeyMap: Record<string, string> = {
  'Music': 'music',
  'Movies': 'movies',
  'Gaming': 'gaming',
  'TV Use': 'tv use',
};

export function SpeakerAdvisor() {
  return (
    <AdvisorPage
      category="speaker"
      title="Speaker Advisor"
      icon={Speaker}
      fields={fields}
      initialValues={initialValues}
      usageKeyMap={usageKeyMap}
    />
  );
}
