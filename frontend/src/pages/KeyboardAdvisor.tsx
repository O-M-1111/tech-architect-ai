import { Keyboard } from 'lucide-react';
import { AdvisorPage } from '@/components/advisor/AdvisorPage';
import type { PreferenceField, PreferenceValues } from '@/types/advisor';

const fields: PreferenceField[] = [
  { type: 'slider', key: 'budget', label: 'Budget', min: 2000, max: 25000, step: 500, format: (v) => `₹${v.toLocaleString('en-IN')}` },
  { type: 'checkbox', key: 'usage', label: 'Primary Usage', options: ['Gaming', 'Typing', 'Programming', 'Office', 'General Use'] },
  { type: 'select', key: 'brand', label: 'Brand Preference', options: ['No Preference', 'Keychron', 'Logitech', 'Razer', 'Corsair', 'SteelSeries', 'HyperX', 'Wooting', 'Royal Kludge', 'Aula'] },
];

const initialValues: PreferenceValues = {
  budget: 10000,
  usage: ['Typing', 'Programming'],
  brand: 'No Preference',
};

const usageKeyMap: Record<string, string> = {
  'Gaming': 'gaming',
  'Typing': 'typing',
  'Programming': 'programming',
  'Office': 'office',
  'General Use': 'general',
};

export function KeyboardAdvisor() {
  return (
    <AdvisorPage
      category="keyboard"
      title="Keyboard Advisor"
      plural="Keyboards"
      icon={Keyboard}
      fields={fields}
      initialValues={initialValues}
      usageKeyMap={usageKeyMap}
    />
  );
}
