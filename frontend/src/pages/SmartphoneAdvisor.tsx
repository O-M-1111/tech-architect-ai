import { Smartphone } from 'lucide-react';
import { AdvisorPage } from '@/components/advisor/AdvisorPage';
import type { PreferenceField, PreferenceValues } from '@/types/advisor';

const fields: PreferenceField[] = [
  { type: 'slider', key: 'budget', label: 'Budget', min: 10000, max: 100000, step: 1000, format: (v) => `Rs ${v.toLocaleString('en-IN')}` },
  { type: 'checkbox', key: 'usage', label: 'Primary Usage', options: ['Gaming', 'Camera', 'Battery Life', 'Display Quality', 'General Use'] },
  { type: 'select', key: 'brand', label: 'Brand Preference', options: ['No Preference', 'Nothing', 'OnePlus', 'iQOO', 'Samsung', 'Google'] },
];

const initialValues: PreferenceValues = {
  budget: 30000,
  usage: ['Gaming', 'Camera'],
  brand: 'No Preference',
};

const usageKeyMap: Record<string, string> = {
  'Gaming': 'gaming',
  'Camera': 'camera',
  'Battery Life': 'battery',
  'Display Quality': 'display',
  'General Use': 'general',
};

export function SmartphoneAdvisor() {
  return (
    <AdvisorPage
      category="smartphone"
      title="Smartphone Advisor"
      icon={Smartphone}
      fields={fields}
      initialValues={initialValues}
      usageKeyMap={usageKeyMap}
    />
  );
}
