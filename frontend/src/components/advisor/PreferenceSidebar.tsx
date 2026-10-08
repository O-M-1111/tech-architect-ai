import { RefreshCw } from 'lucide-react';
import { Chip } from '@/components/ui/Chip';
import { Slider } from '@/components/ui/Slider';
import { Button } from '@/components/ui/Button';
import type { PreferenceField, PreferenceValues } from '@/types/advisor';

interface PreferenceSidebarProps {
  title?: string;
  fields: PreferenceField[];
  values: PreferenceValues;
  onChange: (key: string, value: number | string[] | string) => void;
  onUpdate: () => void;
  updated?: boolean;
}

export function PreferenceSidebar({ title = 'Your Preferences', fields, values, onChange, onUpdate, updated = false }: PreferenceSidebarProps) {
  return (
    <aside className="glass-card sticky top-24 space-y-6 p-5">
      <header>
        <h2 className="font-display text-sm font-semibold tracking-tight">{title}</h2>
      </header>

      {fields.map((field) => (
        <div key={field.key}>
          {field.type === 'slider' && (
            <SliderField field={field} value={values[field.key] as number} onChange={(v) => onChange(field.key, v)} />
          )}
          {field.type === 'checkbox' && (
            <CheckboxField field={field} value={values[field.key] as string[]} onChange={(v) => onChange(field.key, v)} />
          )}
          {field.type === 'select' && (
            <SelectField field={field} value={values[field.key] as string} onChange={(v) => onChange(field.key, v)} />
          )}
        </div>
      ))}

      <Button variant="primary" size="md" icon={<RefreshCw size={14} />} onClick={onUpdate} className="w-full">
        Update Preferences
      </Button>

      {updated && <p className="text-center text-[11px] text-emerald-300">Preferences applied</p>}
    </aside>
  );
}

function SliderField({ field, value, onChange }: { field: Extract<PreferenceField, { type: 'slider' }>; value: number; onChange: (v: number) => void }) {
  const formatted = field.format ? field.format(value) : String(value);
  return (
    <div>
      <div className="mb-2 flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-fg-muted">{field.label}</span>
        <span className="text-xs font-semibold text-accent-secondary">{formatted}</span>
      </div>
      <Slider min={field.min} max={field.max} step={field.step} value={value} onChange={onChange} />
    </div>
  );
}

function CheckboxField({ field, value, onChange }: { field: Extract<PreferenceField, { type: 'checkbox' }>; value: string[]; onChange: (v: string[]) => void }) {
  const toggle = (opt: string) => {
    const has = value.includes(opt);
    onChange(has ? value.filter((v) => v !== opt) : [...value, opt]);
  };
  return (
    <div>
      <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-fg-muted">{field.label}</div>
      <div className="space-y-2">
        {field.options.map((opt) => {
          const checked = value.includes(opt);
          return (
            <label key={opt} className="flex cursor-pointer items-center gap-2.5 text-sm text-fg-muted transition hover:text-fg-primary">
              <span className={'flex h-4 w-4 items-center justify-center rounded border transition ' + (checked ? 'border-accent-primary bg-accent-primary/80' : 'border-white/15 bg-white/[0.03]')}>
                {checked && (
                  <svg viewBox="0 0 12 12" width="10" height="10" fill="none">
                    <path d="M2.5 6.5L5 9L9.5 3.5" stroke="white" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                )}
              </span>
              <input type="checkbox" className="sr-only" checked={checked} onChange={() => toggle(opt)} />
              <span>{opt}</span>
            </label>
          );
        })}
      </div>
    </div>
  );
}

function SelectField({ field, value, onChange }: { field: Extract<PreferenceField, { type: 'select' }>; value: string; onChange: (v: string) => void }) {
  return (
    <div>
      <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-fg-muted">{field.label}</div>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-xl border border-white/5 bg-white/[0.03] px-3 py-2 text-sm text-fg-primary outline-none transition focus:border-accent-primary/40"
      >
        {field.options.map((opt) => (
          <option key={opt} value={opt} className="bg-bg-surface text-fg-primary">{opt}</option>
        ))}
      </select>
    </div>
  );
}
