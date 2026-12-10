import { useState } from 'react';
import { Wand2 } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Chip } from '@/components/ui/Chip';
import { Slider } from '@/components/ui/Slider';
import { QueryBoundary } from '@/components/ui/QueryBoundary';
import { useSetup } from '@/hooks/api';
import type { SetupResponse } from '@/hooks/api';

const USAGE = ['Gaming', 'Streaming', 'AI/ML', 'Video Editing', 'Programming', 'Office'];
const MODES = ['balanced', 'value', 'performance', 'minimum'] as const;
const fmt = (n: number) => `Rs ${Number(n).toLocaleString('en-IN')}`;

export function AISetupBuilder() {
  const [budget, setBudget] = useState(200_000);
  const [usage, setUsage] = useState<string[]>(['Gaming', 'Streaming']);
  const [mode, setMode] = useState<typeof MODES[number]>('balanced');
  const [optimize, setOptimize] = useState(true);
  const setup = useSetup();

  const submit = () => {
    void setup.mutateAsync({
      budget, primary_usage: usage, resolution: '1440p',
      ram_gb: 32, storage_gb: 1000, mode,
      optimize_with_remaining: optimize,
    });
  };

  return (
    <div className="mx-auto max-w-7xl space-y-8 pb-12">
      <header>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-fg-muted">
          <Wand2 size={14} className="text-accent-secondary" /> AI Setup Builder
        </div>
        <h1 className="mt-2 font-display text-2xl font-bold tracking-tight md:text-3xl">Build a complete setup</h1>
        <p className="mt-1 max-w-2xl text-sm text-fg-muted">
          The engine allocates your budget across PC, monitor, keyboard, mouse, headphones, speakers, and TV, then verifies cross-product compatibility.
        </p>
      </header>

      <section className="glass-card space-y-6 p-6">
        <div>
          <label className="text-xs font-semibold uppercase tracking-wider text-fg-muted">Total Budget</label>
          <div className="mt-2 flex items-baseline justify-between">
            <span className="font-display text-2xl font-semibold text-accent-secondary">{fmt(budget)}</span>
            <span className="text-xs text-fg-muted">₹50,000 – ₹5,00,000</span>
          </div>
          <Slider min={50000} max={500000} step={10000} value={budget} onChange={setBudget} className="mt-3" />
        </div>

        <div>
          <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-fg-muted">Primary Usage</div>
          <div className="flex flex-wrap gap-2">
            {USAGE.map((u) => (
              <Chip key={u} label={u} selected={usage.includes(u)} onClick={() => setUsage((prev) => prev.includes(u) ? prev.filter((x) => x !== u) : [...prev, u])} />
            ))}
          </div>
        </div>

        <div>
          <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-fg-muted">Mode</div>
          <div className="flex flex-wrap gap-2">
            {MODES.map((m) => <Chip key={m} label={m} selected={mode === m} onClick={() => setMode(m)} tone="cyan" />)}
          </div>
        </div>

        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={optimize} onChange={(e) => setOptimize(e.target.checked)} className="h-4 w-4 rounded" />
          Reallocate leftover budget into the highest-impact category
        </label>

        <Button onClick={submit} disabled={setup.isPending || usage.length === 0} size="lg" icon={<Wand2 size={14} />}>
          {setup.isPending ? 'Building...' : 'Generate Setup'}
        </Button>
      </section>

      <QueryBoundary
        isLoading={setup.isPending}
        isError={setup.isError}
        error={setup.error}
        onRetry={submit}
        empty={!setup.data}
        emptyNode={null}
      >
        {setup.data && <SetupResult data={setup.data} />}
      </QueryBoundary>
    </div>
  );
}

function SetupResult({ data }: { data: SetupResponse }) {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <Stat label="Budget" value={fmt(Number(data.total_budget))} />
        <Stat label="Spent" value={fmt(Number(data.total_spent))} />
        <Stat label="Remaining" value={fmt(Number(data.remaining_budget))} tone={Number(data.remaining_budget) > 0 ? 'warning' : 'success'} />
        <Stat label="Mode" value={data.mode} />
      </div>

      <div className="glass-card p-5">
        <div className="mb-3 font-display text-sm font-semibold">Budget Allocation</div>
        <table className="w-full text-sm">
          <thead className="text-left text-[11px] uppercase tracking-wider text-fg-muted">
            <tr><th className="py-2">Category</th><th className="py-2 text-right">Allocated</th><th className="py-2 text-right">Spent</th><th className="py-2">Note</th></tr>
          </thead>
          <tbody>
            {data.allocation.map((a) => (
              <tr key={a.category} className="border-t border-white/[0.03]">
                <td className="py-2 uppercase text-xs tracking-wider text-fg-muted">{a.category}</td>
                <td className="py-2 text-right">{fmt(Number(a.allocated_inr))}</td>
                <td className="py-2 text-right">{fmt(Number(a.spent_inr))}</td>
                <td className="py-2 text-xs text-fg-muted">{a.note}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {data.products.length > 0 && (
        <div className="glass-card p-5">
          <div className="mb-3 font-display text-sm font-semibold">Products</div>
          <ul className="space-y-2 text-sm">
            {data.products.map((p) => (
              <li key={`${p.category}-${p.product_id}`} className="flex items-center justify-between gap-3">
                <span><span className="text-xs uppercase tracking-wider text-fg-muted mr-2">{p.category}</span>{p.brand} {p.model}</span>
                <span className="font-display">{fmt(Number(p.price_inr))}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {data.cross_checks.length > 0 && (
        <div className="glass-card p-5">
          <div className="mb-3 font-display text-sm font-semibold">Cross-checks</div>
          <ul className="space-y-1.5 text-sm">
            {data.cross_checks.map((c) => (
              <li key={c.rule} className="flex items-start gap-2">
                <Badge tone={c.status === 'PASS' ? 'success' : c.status === 'WARNING' ? 'warning' : 'danger'}>{c.status}</Badge>
                <span className="text-fg-muted">{c.message}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {data.optimization_suggestions.length > 0 && (
        <div className="glass-card p-5">
          <div className="mb-3 font-display text-sm font-semibold">Optimization Suggestions</div>
          <ul className="space-y-2 text-sm">
            {data.optimization_suggestions.map((s, i) => (
              <li key={i} className="text-fg-muted">
                <span className="text-fg-primary uppercase text-xs mr-2">{s.category}</span>
                {s.reason}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

function Stat({ label, value, tone }: { label: string; value: string; tone?: 'success' | 'warning' }) {
  const c = tone === 'success' ? 'text-emerald-300' : tone === 'warning' ? 'text-amber-300' : 'text-fg-primary';
  return (
    <div className="glass-card p-4">
      <div className="text-[11px] font-medium uppercase tracking-wider text-fg-muted">{label}</div>
      <div className={`mt-1 font-display text-lg font-semibold ${c}`}>{value}</div>
    </div>
  );
}
