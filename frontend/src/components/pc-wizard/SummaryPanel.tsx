import { Sparkles } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { formatINR } from '@/data/pcWizardOptions';
import type { PCRequirements } from '@/types/pcWizard';

interface SummaryPanelProps {
  requirements: PCRequirements;
  onSubmit: () => void;
  submitted: boolean;
  onReset: () => void;
  submitting?: boolean;
}

export function SummaryPanel({ requirements, onSubmit, submitted, onReset, submitting }: SummaryPanelProps) {
  return (
    <aside className="glass-card sticky top-24 space-y-5 p-6">
      <header className="flex items-center justify-between">
        <h3 className="font-display text-sm font-semibold tracking-tight">Your Requirements</h3>
        <Badge tone="accent">Live</Badge>
      </header>

      <dl className="space-y-3 text-sm">
        <Row label="Budget" value={formatINR(requirements.budget)} highlight />
        <Row label="Primary Usage" value={requirements.primaryUsage.join(', ') || '-'} />
        <Row label="Target Resolution" value={requirements.resolution} />
        <Row label="Memory" value={requirements.ram} />
        <Row label="Storage" value={requirements.storage} />
        <Row label="Upgrade Priority" value={requirements.upgradePriority} />
        <Row label="Preferred Brands" value={requirements.brands.join(', ') || 'No preference'} />
      </dl>

      <div className="flex flex-col gap-2">
        <Button
          variant="primary"
          size="lg"
          icon={<Sparkles size={16} />}
          onClick={onSubmit}
          disabled={requirements.primaryUsage.length === 0 || submitting}
          className="w-full"
        >
          {submitting ? 'Generating...' : 'Generate My PC'}
        </Button>
        {submitted && (
          <Button variant="ghost" size="sm" onClick={onReset} className="w-full">
            Reset
          </Button>
        )}
      </div>
    </aside>
  );
}

function Row({ label, value, highlight = false }: { label: string; value: string; highlight?: boolean }) {
  return (
    <div className="flex items-start justify-between gap-3">
      <dt className="text-xs text-fg-muted">{label}</dt>
      <dd className={highlight ? 'text-right font-display text-sm font-semibold text-accent-secondary' : 'text-right text-sm font-medium'}>
        {value}
      </dd>
    </div>
  );
}
