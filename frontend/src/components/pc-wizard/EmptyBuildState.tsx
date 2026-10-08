import { Cpu, RefreshCw } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';

export function EmptyBuildState({ onBack }: { onBack: () => void }) {
  return (
    <div className="mx-auto max-w-3xl py-10">
      <div className="glass-card flex flex-col items-center gap-5 p-10 text-center">
        <div className="relative">
          <div className="absolute inset-0 rounded-2xl bg-accent-primary/30 blur-xl" />
          <div className="relative flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-accent-primary to-accent-secondary">
            <Cpu size={24} className="text-white" />
          </div>
        </div>
        <div>
          <Badge tone="accent">Build engine</Badge>
          <h1 className="mt-3 font-display text-2xl font-semibold tracking-tight">Requirements captured</h1>
          <p className="mx-auto mt-2 max-w-md text-sm text-fg-muted">
            The optimizer, compatibility, and performance engines run against the live database.
          </p>
        </div>
        <Button variant="secondary" icon={<RefreshCw size={14} />} onClick={onBack}>Adjust requirements</Button>
      </div>
    </div>
  );
}
