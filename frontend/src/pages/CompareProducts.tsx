import { useState } from 'react';
import { GitCompare } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { QueryBoundary } from '@/components/ui/QueryBoundary';
import { EmptyState } from '@/components/ui/EmptyState';
import { useCompare, useProducts } from '@/hooks/api';
import type { CompareResponse } from '@/hooks/api';
import { cn } from '@/utils/cn';

const CATEGORIES = ['smartphone', 'laptop', 'monitor', 'keyboard', 'mouse', 'headphone', 'speaker', 'tv'] as const;

const fmt = (n: number | string | boolean | null) => {
  if (n === null) return '—';
  if (typeof n === 'boolean') return n ? 'Yes' : 'No';
  if (typeof n === 'number') return n.toLocaleString('en-IN');
  return String(n);
};

export function CompareProducts() {
  const [category, setCategory] = useState<typeof CATEGORIES[number]>('smartphone');
  const [selected, setSelected] = useState<number[]>([]);
  const products = useProducts(category);
  const compare = useCompare();

  const toggle = (id: number) => {
    setSelected((prev) => prev.includes(id) ? prev.filter((x) => x !== id) : prev.length >= 4 ? prev : [...prev, id]);
  };

  const run = () => {
    if (selected.length < 2) return;
    void compare.mutateAsync(selected);
  };

  return (
    <div className="mx-auto max-w-7xl space-y-6 pb-12">
      <header>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-fg-muted">
          <GitCompare size={14} className="text-accent-secondary" /> Compare Products
        </div>
        <h1 className="mt-2 font-display text-2xl font-bold tracking-tight md:text-3xl">Side-by-side comparison</h1>
        <p className="mt-1 text-sm text-fg-muted">Pick 2–4 products from the same category. Normalization is scoped to your selected set.</p>
      </header>

      <div className="flex flex-wrap items-center gap-2">
        {CATEGORIES.map((c) => (
          <button
            key={c}
            type="button"
            onClick={() => { setCategory(c); setSelected([]); compare.reset(); }}
            className={cn(
              'rounded-full border px-3.5 py-1.5 text-xs font-medium transition',
              category === c ? 'border-accent-primary/50 bg-accent-primary/15 text-accent-secondary' : 'border-white/10 bg-white/[0.03] text-fg-muted hover:text-fg-primary',
            )}
          >
            {c}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-[320px_1fr]">
        <aside className="glass-card max-h-[500px] overflow-y-auto p-4">
          <div className="mb-3 flex items-center justify-between">
            <div className="text-xs font-semibold uppercase tracking-wider text-fg-muted">Products</div>
            <Badge tone="neutral">{selected.length}/4</Badge>
          </div>
          {products.isPending && <p className="text-xs text-fg-muted">Loading...</p>}
          {products.data?.map((p) => {
            const checked = selected.includes(p.id);
            return (
              <button
                key={p.id}
                type="button"
                onClick={() => toggle(p.id)}
                aria-pressed={checked}
                className={cn(
                  'mb-1.5 flex w-full items-center justify-between gap-2 rounded-lg border px-3 py-2 text-left text-xs transition',
                  checked ? 'border-accent-primary/40 bg-accent-primary/10' : 'border-white/5 bg-white/[0.02] hover:bg-white/[0.05]',
                )}
              >
                <span className="truncate">{p.brand} {p.model}</span>
                <span className="shrink-0 text-fg-muted">Rs {Number(p.price_inr).toLocaleString('en-IN')}</span>
              </button>
            );
          })}
          <Button className="mt-3 w-full" onClick={run} disabled={selected.length < 2 || compare.isPending} icon={<GitCompare size={14} />}>
            {compare.isPending ? 'Comparing...' : 'Compare'}
          </Button>
        </aside>

        <div>
          <QueryBoundary
            isLoading={compare.isPending}
            isError={compare.isError}
            error={compare.error}
            empty={!compare.data}
            emptyNode={<EmptyState icon={GitCompare} title="Select 2–4 products" hint="The comparison table will appear here." />}
          >
            {compare.data && <CompareTable data={compare.data} />}
          </QueryBoundary>
        </div>
      </div>
    </div>
  );
}

function CompareTable({ data }: { data: CompareResponse }) {
  const prods = data.products;
  return (
    <div className="glass-card overflow-x-auto">
      <table className="w-full text-sm">
        <thead className="border-b border-white/5 bg-white/[0.02]">
          <tr>
            <th className="px-4 py-3 text-left text-[11px] uppercase tracking-wider text-fg-muted">Metric</th>
            {prods.map((p) => (
              <th key={p.product_id} className="px-4 py-3 text-left text-xs">
                <div className="font-display font-semibold">{p.brand} {p.model}</div>
                <div className="text-fg-muted">Rs {Number(p.price_inr).toLocaleString('en-IN')}</div>
                <div className="mt-1">Overall: {Math.round(data.overall.find((o) => o.product_id === p.product_id)?.normalized_score ?? 0)}</div>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.rows.map((row) => (
            <tr key={row.key} className="border-t border-white/[0.03]">
              <td className="px-4 py-2 text-xs text-fg-muted">{row.label}{row.unit ? ` (${row.unit})` : ''}</td>
              {prods.map((p) => {
                const v = row.values.find((x) => x.product_id === p.product_id);
                const cls = v?.is_best ? 'text-emerald-300 font-semibold' : v?.is_worst ? 'text-rose-300' : '';
                return (
                  <td key={p.product_id} className={cn('px-4 py-2', cls)}>
                    {fmt(v?.raw ?? null)}
                    {v?.normalized !== null && v?.normalized !== undefined && <span className="ml-1 text-[10px] text-fg-muted">({Math.round(v.normalized)})</span>}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="p-3 text-[10px] text-fg-muted">{String(data.meta.note ?? '')}</p>
    </div>
  );
}
