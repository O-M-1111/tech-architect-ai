import { useState } from 'react';
import { MonitorUp, RefreshCw } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Chip } from '@/components/ui/Chip';
import { EmptyState } from '@/components/ui/EmptyState';
import { QueryBoundary } from '@/components/ui/QueryBoundary';
import { useAuth } from '@/hooks/useAuth';
import { useBuilds, useUpgrade } from '@/hooks/api';

const RESOLUTIONS = ['1080p', '1440p', '4K'];
const USAGES = ['Gaming', 'Streaming', 'AI/ML', 'Video Editing', 'Programming'];
const fmt = (n: number) => `Rs ${Number(n).toLocaleString('en-IN')}`;

export function UpgradeAdvisor() {
  const { isAuthenticated } = useAuth();
  const builds = useBuilds();
  const upgrade = useUpgrade();
  const [buildId, setBuildId] = useState<number | null>(null);
  const [resolution, setResolution] = useState('1440p');
  const [usage, setUsage] = useState<string[]>(['Gaming']);

  const run = () => {
    if (!buildId) return;
    void upgrade.mutateAsync({ build_id: buildId, resolution, primary_usage: usage });
  };

  return (
    <div className="mx-auto max-w-6xl space-y-6 pb-12">
      <header>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-fg-muted">
          <MonitorUp size={14} className="text-accent-secondary" /> Upgrade Advisor
        </div>
        <h1 className="mt-2 font-display text-2xl font-bold tracking-tight md:text-3xl">What should I upgrade next?</h1>
        <p className="mt-1 text-sm text-fg-muted">Deterministic suggestions verified against the compatibility engine.</p>
      </header>

      {!isAuthenticated ? (
        <EmptyState icon={MonitorUp} title="Sign in to analyze a saved build" hint="Save a build from PC Architect first." />
      ) : (
        <>
          <section className="glass-card space-y-5 p-6">
            <div>
              <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-fg-muted">Saved Build</div>
              {builds.isPending && <p className="text-xs text-fg-muted">Loading builds...</p>}
              {builds.data?.length === 0 && <p className="text-xs text-fg-muted">No saved builds yet.</p>}
              <div className="flex flex-wrap gap-2">
                {builds.data?.map((b) => <Chip key={b.id} label={b.name} selected={buildId === b.id} onClick={() => setBuildId(b.id)} />)}
              </div>
            </div>

            <div>
              <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-fg-muted">Resolution</div>
              <div className="flex flex-wrap gap-2">
                {RESOLUTIONS.map((r) => <Chip key={r} label={r} selected={resolution === r} onClick={() => setResolution(r)} tone="cyan" />)}
              </div>
            </div>

            <div>
              <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-fg-muted">Primary Usage</div>
              <div className="flex flex-wrap gap-2">
                {USAGES.map((u) => (
                  <Chip key={u} label={u} selected={usage.includes(u)} onClick={() => setUsage((prev) => prev.includes(u) ? prev.filter((x) => x !== u) : [...prev, u])} />
                ))}
              </div>
            </div>

            <Button onClick={run} disabled={!buildId || upgrade.isPending} icon={<RefreshCw size={14} />}>
              {upgrade.isPending ? 'Analyzing...' : 'Analyze Upgrades'}
            </Button>
          </section>

          <QueryBoundary
            isLoading={upgrade.isPending}
            isError={upgrade.isError}
            error={upgrade.error}
            onRetry={run}
            empty={!upgrade.data}
            emptyNode={<EmptyState icon={MonitorUp} title="Select a build and run the analysis" />}
          >
            {upgrade.data && (
              <section className="space-y-4">
                <div className="glass-card p-5">
                  <div className="mb-2 flex items-center gap-2">
                    <Badge tone={upgrade.data.current_build.severity === 'none' ? 'success' : upgrade.data.current_build.severity === 'major' ? 'danger' : 'warning'}>
                      {upgrade.data.current_build.verdict}
                    </Badge>
                    <span className="text-xs text-fg-muted">
                      {fmt(Number(upgrade.data.current_build.total_price_inr))} ? {upgrade.data.current_build.component_count} components
                    </span>
                  </div>
                  <p className="text-sm text-fg-muted">{upgrade.data.current_build.summary}</p>
                </div>

                <h2 className="font-display text-sm font-semibold">Options ({upgrade.data.options.length})</h2>
                <ul className="space-y-3">
                  {upgrade.data.options.map((o) => (
                    <li key={`${o.slot}-${o.candidate_component_id}`} className="glass-card p-4">
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <div className="flex items-center gap-2">
                            <Badge tone="accent">{o.slot.toUpperCase()}</Badge>
                            <span className="text-sm font-semibold">{o.candidate_brand} {o.candidate_model}</span>
                          </div>
                          <div className="mt-1 text-xs text-fg-muted">
                            From {o.current_brand} {o.current_model} ? {fmt(Number(o.current_price_inr))} ? {fmt(Number(o.candidate_price_inr))}
                          </div>
                          <p className="mt-2 text-xs text-fg-muted">{o.rationale}</p>
                        </div>
                        <div className="text-right text-xs">
                          <div className="font-display text-sm font-semibold text-emerald-300">+{o.performance_gain} pts</div>
                          <div className="text-fg-muted">{Number(o.extra_cost_inr) >= 0 ? '+' : ''}{fmt(Number(o.extra_cost_inr))}</div>
                          <div className="text-fg-muted">impact {o.impact_per_rupee.toFixed(2)}</div>
                        </div>
                      </div>
                    </li>
                  ))}
                </ul>
              </section>
            )}
          </QueryBoundary>
        </>
      )}
    </div>
  );
}
