import { useState } from 'react';
import {
  AlertTriangle, Check, CheckCircle2, Cpu, Monitor, RefreshCw, Save, Settings2, Share2, Sparkles, Wallet,
} from 'lucide-react';
import { PolarAngleAxis, PolarGrid, PolarRadiusAxis, Radar, RadarChart, ResponsiveContainer } from 'recharts';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Chip } from '@/components/ui/Chip';
import { Slider } from '@/components/ui/Slider';
import { WizardSection } from '@/components/pc-wizard/WizardSection';
import { SummaryPanel } from '@/components/pc-wizard/SummaryPanel';
import { QueryBoundary } from '@/components/ui/QueryBoundary';
import { EmptyState } from '@/components/ui/EmptyState';
import { useAuth } from '@/hooks/useAuth';
import { useOptimize, usePerformanceEstimate, useBottleneck, useAssistant, useCreateBuild } from '@/hooks/api';
import type { BuildOut } from '@/hooks/api';
import {
  BUDGET_MAX, BUDGET_MIN, BUDGET_STEP, BRAND_OPTIONS, RAM_OPTIONS,
  RESOLUTION_OPTIONS, STORAGE_OPTIONS, UPGRADE_OPTIONS, USAGE_OPTIONS, formatINR,
} from '@/data/pcWizardOptions';
import {
  defaultPCRRequirements, type Brand, type PCRequirements, type PrimaryUsage,
  type RamOption, type Resolution, type StorageOption, type UpgradePriority,
} from '@/types/pcWizard';

type Phase = 'wizard' | 'result';

export function PCArchitect() {
  const [phase, setPhase] = useState<Phase>('wizard');
  const [req, setReq] = useState<PCRequirements>(defaultPCRRequirements);
  const [lastSubmit, setLastSubmit] = useState<PCRequirements | null>(null);
  const optimize = useOptimize();

  const handleGenerate = async (requirements: PCRequirements) => {
    setLastSubmit(requirements);
    const storageGb = requirements.storage.includes('TB')
      ? parseInt(requirements.storage.replace('TB', ''), 10) * 1000
      : parseInt(requirements.storage.replace('GB', ''), 10) || 1000;
    await optimize.mutateAsync({
      budget: requirements.budget,
      primary_usage: requirements.primaryUsage,
      resolution: requirements.resolution,
      ram_gb: parseInt(requirements.ram.replace('GB', ''), 10),
      storage_gb: storageGb,
      upgrade_priority: requirements.upgradePriority,
      modes: ['balanced', 'value', 'performance', 'min_cost'],
    });
    setPhase('result');
  };

  const handleReset = () => { setPhase('wizard'); optimize.reset(); };

  if (phase === 'wizard') {
    return <WizardView req={req} setReq={setReq} onGenerate={handleGenerate} isGenerating={optimize.isPending} generateError={optimize.error} />;
  }
  if (!lastSubmit) return null;
  return <ResultView requirements={lastSubmit} optimize={optimize} onBack={handleReset} />;
}

function WizardView({ req, setReq, onGenerate, isGenerating, generateError }: {
  req: PCRequirements;
  setReq: React.Dispatch<React.SetStateAction<PCRequirements>>;
  onGenerate: (r: PCRequirements) => Promise<void>;
  isGenerating: boolean;
  generateError: unknown;
}) {
  const update = <K extends keyof PCRequirements>(key: K, value: PCRequirements[K]) =>
    setReq((prev) => ({ ...prev, [key]: value }));

  const toggleUsage = (usage: PrimaryUsage) => {
    setReq((prev) => {
      const has = prev.primaryUsage.includes(usage);
      return { ...prev, primaryUsage: has ? prev.primaryUsage.filter((u) => u !== usage) : [...prev.primaryUsage, usage] };
    });
  };

  const toggleBrand = (brand: Brand) => {
    setReq((prev) => {
      if (brand === 'No preference') return { ...prev, brands: ['No preference'] };
      const without = prev.brands.filter((b) => b !== 'No preference');
      const has = without.includes(brand);
      const next = has ? without.filter((b) => b !== brand) : [...without, brand];
      return { ...prev, brands: next.length ? next : ['No preference'] };
    });
  };

  const submit = async () => {
    if (req.primaryUsage.length === 0) return;
    await onGenerate(req);
  };

  return (
    <div className="mx-auto max-w-7xl pb-12">
      <header className="mb-8">
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-fg-muted">
          <Cpu size={14} className="text-accent-secondary" /> PC Architect
        </div>
        <h1 className="mt-2 font-display text-2xl font-bold tracking-tight md:text-3xl">Let&apos;s design your ideal PC</h1>
        <p className="mt-1 max-w-2xl text-sm text-fg-muted">
          Answer a few questions and the engine will assemble a fully compatible build within your budget.
        </p>
      </header>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="space-y-5 lg:col-span-2">
          <WizardSection step={1} title="Set your budget" description="The engine fits the full build within this amount." icon={Wallet}>
            <div className="space-y-4">
              <div className="flex items-baseline justify-between">
                <span className="font-display text-2xl font-semibold tracking-tight text-accent-secondary">{formatINR(req.budget)}</span>
                <span className="text-xs text-fg-muted">{formatINR(BUDGET_MIN)} – {formatINR(BUDGET_MAX)}</span>
              </div>
              <Slider min={BUDGET_MIN} max={BUDGET_MAX} step={BUDGET_STEP} value={req.budget} onChange={(v) => update('budget', v)} />
            </div>
          </WizardSection>

          <WizardSection step={2} title="What will you use it for?" description="Select one or more primary workloads." icon={Sparkles}>
            <div className="flex flex-wrap gap-2">
              {USAGE_OPTIONS.map((u) => <Chip key={u} label={u} selected={req.primaryUsage.includes(u)} onClick={() => toggleUsage(u)} />)}
            </div>
            {req.primaryUsage.length === 0 && <p className="mt-3 text-xs text-amber-300">Select at least one workload to continue.</p>}
          </WizardSection>

          <WizardSection step={3} title="Technical requirements" description="These shape the GPU, RAM, and storage picks." icon={Monitor}>
            <div className="space-y-6">
              <FieldGroup label="Target Resolution">
                {RESOLUTION_OPTIONS.map((r) => <Chip key={r} label={r} selected={req.resolution === r} onClick={() => update('resolution', r as Resolution)} tone="cyan" />)}
              </FieldGroup>
              <FieldGroup label="Memory (RAM)">
                {RAM_OPTIONS.map((m) => <Chip key={m} label={m} selected={req.ram === m} onClick={() => update('ram', m as RamOption)} tone="cyan" />)}
              </FieldGroup>
              <FieldGroup label="Storage">
                {STORAGE_OPTIONS.map((s) => <Chip key={s} label={s} selected={req.storage === s} onClick={() => update('storage', s as StorageOption)} tone="cyan" />)}
              </FieldGroup>
            </div>
          </WizardSection>

          <WizardSection step={4} title="Preferences" description="Optional. Fine-tune brand and future-proofing." icon={Settings2}>
            <div className="space-y-6">
              <FieldGroup label="Upgrade Priority">
                {UPGRADE_OPTIONS.map((u) => <Chip key={u} label={u} selected={req.upgradePriority === u} onClick={() => update('upgradePriority', u as UpgradePriority)} />)}
              </FieldGroup>
              <FieldGroup label="Preferred Brands">
                {BRAND_OPTIONS.map((b) => <Chip key={b} label={b} selected={req.brands.includes(b)} onClick={() => toggleBrand(b)} />)}
              </FieldGroup>
            </div>
          </WizardSection>

          {generateError instanceof Error && (
            <div role="alert" className="glass-panel flex items-start gap-2 border-rose-500/30 p-3 text-xs text-rose-200">
              <AlertTriangle size={14} className="mt-0.5 shrink-0" />
              <span>{generateError.message}</span>
            </div>
          )}

          <div className="glass-panel flex items-start gap-3 p-4 text-xs text-fg-muted">
            <Check size={14} className="mt-0.5 shrink-0 text-emerald-400" />
            <span>Nothing is submitted until you click <strong className="text-fg-primary">Generate My PC</strong>.</span>
          </div>
        </div>

        <div className="lg:col-span-1">
          <SummaryPanel requirements={req} onSubmit={submit} submitted={false} onReset={() => setReq(defaultPCRRequirements)} submitting={isGenerating} />
        </div>
      </div>
    </div>
  );
}

function FieldGroup({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-fg-muted">{label}</div>
      <div className="flex flex-wrap gap-2">{children}</div>
    </div>
  );
}

function ResultView({ requirements, optimize, onBack }: {
  requirements: PCRequirements;
  optimize: ReturnType<typeof useOptimize>;
  onBack: () => void;
}) {
  const { isAuthenticated } = useAuth();
  const createBuild = useCreateBuild();
  const [savedId, setSavedId] = useState<number | null>(null);

  const builds = optimize.data?.builds ?? [];
  const balanced = builds.find((b) => b.mode === 'balanced') ?? builds[0];
  const alternatives = builds.filter((b) => b.mode !== balanced?.mode);

  const perf = usePerformanceEstimate();
  const bt = useBottleneck();
  const assistant = useAssistant();
  const [analyzed, setAnalyzed] = useState(false);

  if (balanced && !analyzed) {
    setAnalyzed(true);
    void perf.mutateAsync({ component_ids: balanced.component_ids, resolution: requirements.resolution, primary_usage: requirements.primaryUsage });
    void bt.mutateAsync({ component_ids: balanced.component_ids, resolution: requirements.resolution, primary_usage: requirements.primaryUsage });
    void assistant.mutateAsync({
      query: 'Why is this build a good fit for my requirements?',
      context: { component_ids: balanced.component_ids, resolution: requirements.resolution, primary_usage: requirements.primaryUsage, budget: requirements.budget },
      include_knowledge: true,
    });
  }

  if (!balanced) {
    return (
      <div className="mx-auto max-w-3xl py-10">
        <EmptyState
          icon={AlertTriangle}
          title="No build fit the budget"
          hint="Try widening the budget or lowering RAM/storage requirements."
          action={<Button variant="secondary" onClick={onBack}>Adjust requirements</Button>}
        />
      </div>
    );
  }

  const total = Number(balanced.total_price_inr);
  const budget = Number(requirements.budget);
  const withinBudget = total <= budget;

  const handleSave = async () => {
    const name = window.prompt('Name this build:', 'My PC Build');
    if (!name) return;
    const res = await createBuild.mutateAsync({ name, category: 'pc', component_ids: balanced.component_ids });
    setSavedId(res.id);
  };

  const radarData: { metric: string; value: number }[] = [];
  if (perf.data?.contributions) {
    for (const c of perf.data.contributions) radarData.push({ metric: c.label.replace('Match', '').trim(), value: Math.min(100, c.raw) });
  }
  if (bt.data?.factors) {
    for (const f of bt.data.factors) radarData.push({ metric: f.key.toUpperCase(), value: Math.min(100, f.score) });
  }

  return (
    <div className="mx-auto max-w-7xl space-y-8 pb-12">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <Badge tone="accent">{balanced.name}</Badge>
          <h1 className="mt-2 font-display text-2xl font-bold tracking-tight md:text-3xl">Recommended PC Build</h1>
          <p className="mt-1 text-sm text-fg-muted">{requirements.primaryUsage.join(' + ')} within {formatINR(budget)}</p>
        </div>
        <div className="flex items-center gap-2">
          {isAuthenticated ? (
            <Button variant="secondary" size="sm" icon={<Save size={14} />} onClick={handleSave} disabled={createBuild.isPending}>
              {savedId ? 'Saved' : createBuild.isPending ? 'Saving...' : 'Save Build'}
            </Button>
          ) : (
            <Button variant="ghost" size="sm" onClick={() => window.location.assign('/settings')}>Sign in to save</Button>
          )}
          <Button variant="secondary" size="sm" icon={<Share2 size={14} />} onClick={() => navigator.clipboard?.writeText(window.location.href)}>Share</Button>
          <Button size="sm" icon={<RefreshCw size={14} />} onClick={onBack}>Generate New</Button>
        </div>
      </header>

      <section className="grid grid-cols-2 gap-3 md:grid-cols-5">
        <Stat label="Total Price" value={formatINR(total)} hint={withinBudget ? 'Within Budget' : 'Over Budget'} tone={withinBudget ? 'success' : 'warning'} />
        <Stat label="Performance Score" value={perf.data ? `${Math.round(perf.data.performance_score)}/100` : '—'} hint={perf.data?.tier ?? (perf.isPending ? 'Analyzing...' : 'Unavailable')} tone="default" />
        <Stat label="Compatibility" value={balanced.compatibility_status} hint={`${balanced.compatibility_summary.pass} pass · ${balanced.compatibility_summary.error} error`} tone={balanced.compatibility_status === 'PASS' ? 'success' : 'warning'} />
        <Stat label="Power (est.)" value={`${estimatePower(balanced)}W`} hint="Sum of component TDP" tone="default" />
        <Stat label="Bottleneck" value={bt.data?.verdict ?? '—'} hint={bt.data?.severity ?? 'Analyzing...'} tone={bt.data?.severity === 'none' ? 'success' : bt.data?.severity === 'major' ? 'danger' : 'warning'} />
      </section>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <section className="lg:col-span-2">
          <div className="glass-card overflow-hidden">
            <table className="w-full text-sm">
              <thead className="border-b border-white/5 bg-white/[0.02] text-left text-[11px] uppercase tracking-wider text-fg-muted">
                <tr><th className="px-4 py-3">Component</th><th className="px-4 py-3">Product</th><th className="px-4 py-3 text-right">Price</th></tr>
              </thead>
              <tbody>
                {balanced.components.map((c) => (
                  <tr key={c.pc_component_id} className="border-b border-white/[0.03] last:border-0">
                    <td className="px-4 py-3 text-xs uppercase tracking-wider text-fg-muted">{c.component_type}</td>
                    <td className="px-4 py-3">{c.brand} {c.model}</td>
                    <td className="px-4 py-3 text-right font-display">{formatINR(Number(c.price_inr))}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="space-y-4">
          <div className="glass-card p-5">
            <div className="mb-3 font-display text-sm font-semibold">Performance Analysis</div>
            {radarData.length > 0 ? (
              <div style={{ width: '100%', height: 240 }}>
                <ResponsiveContainer>
                  <RadarChart data={radarData} outerRadius="75%">
                    <PolarGrid stroke="rgba(255,255,255,0.1)" />
                    <PolarAngleAxis dataKey="metric" tick={{ fill: 'rgb(148,163,184)', fontSize: 10 }} />
                    <PolarRadiusAxis angle={90} domain={[0, 100]} tick={false} stroke="rgba(255,255,255,0.1)" />
                    <Radar dataKey="value" stroke="#8B5CF6" fill="#8B5CF6" fillOpacity={0.35} />
                  </RadarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <p className="text-xs text-fg-muted">Analysis pending...</p>
            )}
          </div>

          <div className="glass-card p-5">
            <div className="mb-2 flex items-center gap-2">
              <Sparkles size={14} className="text-accent-secondary" />
              <div className="font-display text-sm font-semibold">AI Explanation</div>
              <Badge tone={assistant.data?.llm_used ? 'accent' : 'neutral'}>
                {assistant.data?.llm_used ? 'LLM' : 'Factual'}
              </Badge>
            </div>
            <QueryBoundary
              isLoading={assistant.isPending}
              isError={assistant.isError}
              error={assistant.error}
              empty={!assistant.data}
              emptyNode={<p className="text-xs text-fg-muted">No explanation available.</p>}
            >
              <p className="whitespace-pre-line text-xs leading-relaxed text-fg-muted">{assistant.data?.answer}</p>
              {assistant.data?.citations && assistant.data.citations.length > 0 && (
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {assistant.data.citations.slice(0, 6).map((c) => (
                    <span key={`${c.type}:${c.id}`} className="rounded-full border border-white/5 bg-white/[0.03] px-2 py-0.5 text-[10px] text-fg-muted">{c.type}:{c.id}</span>
                  ))}
                </div>
              )}
            </QueryBoundary>
          </div>
        </section>
      </div>

      {alternatives.length > 0 && (
        <section>
          <h2 className="mb-3 font-display text-sm font-semibold">Alternative Builds</h2>
          <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
            {alternatives.map((b) => (
              <div key={b.mode} className="glass-card p-4">
                <div className="flex items-center justify-between">
                  <Badge tone={b.mode === 'performance' ? 'accent' : b.mode === 'value' ? 'success' : 'neutral'}>{b.name}</Badge>
                  <span className="font-display text-sm">{formatINR(Number(b.total_price_inr))}</span>
                </div>
                <p className="mt-2 text-xs text-fg-muted">{b.rationale}</p>
                <div className="mt-3 flex items-center gap-2 text-[11px] text-fg-muted">
                  <CheckCircle2 size={12} className="text-emerald-300" />
                  {b.compatibility_status} · perf {Math.round(b.performance_score)}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

function Stat({ label, value, hint, tone }: { label: string; value: string; hint?: string; tone: 'default' | 'success' | 'warning' | 'danger' }) {
  const t = tone === 'success' ? 'text-emerald-300' : tone === 'warning' ? 'text-amber-300' : tone === 'danger' ? 'text-rose-300' : 'text-fg-muted';
  return (
    <div className="glass-card p-4">
      <div className="text-[11px] font-medium uppercase tracking-wider text-fg-muted">{label}</div>
      <div className="mt-1 font-display text-lg font-semibold tracking-tight">{value}</div>
      {hint && <div className={`mt-1 text-[11px] ${t}`}>{hint}</div>}
    </div>
  );
}

function estimatePower(build: BuildOut): number {
  let watts = 80;
  for (const c of build.components) {
    if (c.component_type === 'cpu') watts += 105;
    if (c.component_type === 'gpu') watts += c.model.includes('Ti') || c.model.includes('080') || c.model.includes('090') ? 250 : 160;
  }
  return watts;
}
