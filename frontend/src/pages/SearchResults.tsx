import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { Search } from 'lucide-react';
import { apiGet } from '@/services/api';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';
import { Skeleton } from '@/components/ui/Skeleton';
import { QueryBoundary } from '@/components/ui/QueryBoundary';
import { ProductDetailModal } from '@/components/product/ProductDetailModal';

interface SearchProduct {
  id: number;
  brand: string;
  model: string;
  price_inr: number;
  category_slug: string;
}

export function SearchResults() {
  const [params, setParams] = useSearchParams();
  const q = params.get('q') ?? '';
  const [input, setInput] = useState(q);
  const [openId, setOpenId] = useState<number | null>(null);

  const results = useQuery({
    queryKey: ['catalog-search', q],
    queryFn: () => apiGet<SearchProduct[]>(`/products?search=${encodeURIComponent(q)}&limit=60`),
    enabled: q.trim().length > 0,
    staleTime: 120_000,
  });

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    setParams(input.trim() ? { q: input.trim() } : {});
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6 pb-12">
      <header>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-fg-muted">
          <Search size={14} className="text-accent-secondary" /> Search Catalog
        </div>
        <h1 className="mt-2 font-display text-2xl font-bold tracking-tight md:text-3xl">
          Find a product
        </h1>
        <p className="mt-1 text-sm text-fg-muted">
          Search every component and device in the catalog by brand or model.
        </p>
      </header>

      <form onSubmit={submit} className="flex items-center gap-2 rounded-xl border border-white/10 bg-white/[0.03] p-2">
        <Search size={16} className="ml-2 shrink-0 text-fg-muted" aria-hidden />
        <input
          type="search"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Try “RTX 4070”, “Keychron”, “Galaxy S24”…"
          aria-label="Search products"
          className="flex-1 bg-transparent py-1.5 text-sm outline-none placeholder:text-fg-muted/70"
        />
        <Button type="submit" size="sm">Search</Button>
      </form>

      {!q.trim() && (
        <EmptyState icon={Search} title="Search the catalog" hint="Results match brand or model names across all nine categories." />
      )}

      {q.trim() && (
        <QueryBoundary
          isLoading={results.isPending}
          isError={results.isError}
          error={results.error}
          onRetry={() => results.refetch()}
          empty={results.isSuccess && (results.data?.length ?? 0) === 0}
          emptyNode={<EmptyState icon={Search} title={`No matches for “${q}”`} hint="Check the spelling, or try a broader term like a brand name." />}
          loadingNode={<div className="space-y-2">{Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-14" />)}</div>}
        >
          <div className="overflow-hidden rounded-xl border border-white/[0.06]">
            {results.data?.map((p, i) => (
              <button
                key={p.id}
                type="button"
                onClick={() => setOpenId(p.id)}
                className={`flex w-full items-center gap-3 px-4 py-3 text-left text-sm transition hover:bg-white/[0.04] ${i > 0 ? 'border-t border-white/[0.04]' : ''}`}
              >
                <span className="min-w-0 flex-1">
                  <span className="block truncate font-medium">{p.brand} {p.model}</span>
                </span>
                <Badge tone="neutral">{p.category_slug}</Badge>
                <span className="w-28 shrink-0 text-right font-display font-semibold">
                  ₹{Number(p.price_inr).toLocaleString('en-IN')}
                </span>
              </button>
            ))}
          </div>
          {results.data && results.data.length > 0 && (
            <p className="text-xs text-fg-muted">{results.data.length} result{results.data.length === 1 ? '' : 's'} · click a row for full specifications.</p>
          )}
        </QueryBoundary>
      )}

      <ProductDetailModal productId={openId} onClose={() => setOpenId(null)} />
    </div>
  );
}
