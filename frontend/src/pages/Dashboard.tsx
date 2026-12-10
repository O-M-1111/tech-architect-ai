import { useMemo } from 'react';
import { Cpu, Headphones, Keyboard, Laptop, Monitor, Mouse, Smartphone, Speaker, Tv, TrendingUp, Wallet, Star, ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useQueries, useQuery } from '@tanstack/react-query';
import client, { apiPost } from '@/services/api';
import { CategoryCard } from '@/components/dashboard/CategoryCard';
import { ProductCard, type ProductCardData } from '@/components/product/ProductCard';
import { SectionHeader } from '@/components/ui/SectionHeader';
import { Skeleton } from '@/components/ui/Skeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import type { RecommendationResultFromAPI, Category } from '@/lib/adapters';
import type { LucideIcon } from 'lucide-react';

const categories = [
  { title: 'Build a PC', subtitle: 'Parts, compatibility & budgets', icon: Cpu, to: '/pc-architect', tone: 'from-violet-500/15 to-transparent' },
  { title: 'Find a Laptop', subtitle: 'Work, gaming & ultrabooks', icon: Laptop, to: '/laptop', tone: 'from-sky-500/15 to-transparent' },
  { title: 'Find a Smartphone', subtitle: 'Budget to flagship', icon: Smartphone, to: '/smartphone', tone: 'from-fuchsia-500/15 to-transparent' },
  { title: 'Find a Monitor', subtitle: 'Gaming & professional', icon: Monitor, to: '/monitor', tone: 'from-cyan-500/15 to-transparent' },
  { title: 'Find a Keyboard', subtitle: 'Mechanical, Hall effect & office', icon: Keyboard, to: '/keyboard', tone: 'from-teal-500/15 to-transparent' },
  { title: 'Find a Mouse', subtitle: 'Esports to productivity', icon: Mouse, to: '/mouse', tone: 'from-rose-500/15 to-transparent' },
  { title: 'Find Headphones', subtitle: 'Gaming, music, work', icon: Headphones, to: '/headphone', tone: 'from-blue-500/15 to-transparent' },
  { title: 'Find Speakers', subtitle: 'Home & portable', icon: Speaker, to: '/speaker', tone: 'from-purple-500/15 to-transparent' },
  { title: 'Find a TV', subtitle: 'OLED, Mini-LED & budget', icon: Tv, to: '/tv', tone: 'from-indigo-500/15 to-transparent' },
];

const ICONS: Record<Category, LucideIcon> = {
  pc: Cpu, smartphone: Smartphone, monitor: Monitor,
  headphone: Headphones, speaker: Speaker, tv: Tv,
  laptop: Laptop, keyboard: Keyboard, mouse: Mouse,
};

const TONES: Record<Category, string> = {
  pc: 'from-violet-500/25 to-transparent',
  smartphone: 'from-fuchsia-500/25 to-transparent',
  monitor: 'from-cyan-500/25 to-transparent',
  headphone: 'from-blue-500/25 to-transparent',
  speaker: 'from-purple-500/25 to-transparent',
  tv: 'from-indigo-500/25 to-transparent',
  laptop: 'from-sky-500/25 to-transparent',
  keyboard: 'from-teal-500/25 to-transparent',
  mouse: 'from-rose-500/25 to-transparent',
};

interface DashboardQuery {
  key: string;
  title: string;
  icon: LucideIcon;
  category: Category;
  prefs: Record<string, unknown>;
}

const queries: DashboardQuery[] = [
  { key: 'rec-smartphone', title: 'Top Smartphones', icon: TrendingUp, category: 'smartphone', prefs: { primary_usage: ['Gaming'], limit: 4 } },
  { key: 'rec-laptop', title: 'Top Laptops', icon: Laptop, category: 'laptop', prefs: { primary_usage: ['Programming'], limit: 4 } },
  { key: 'rec-headphone', title: 'Best Value Headphones', icon: Wallet, category: 'headphone', prefs: { primary_usage: ['Music'], limit: 4 } },
  { key: 'rec-tv', title: 'Popular TVs', icon: Star, category: 'tv', prefs: { primary_usage: ['Movies'], limit: 4 } },
];

export function Dashboard() {
  const results = useQueries({
    queries: queries.map((q) => ({
      queryKey: [q.key, q.prefs],
      queryFn: () => apiPost<{ category: string; results: RecommendationResultFromAPI[]; meta: Record<string, unknown> }>(
        `/recommendation/${q.category}`, q.prefs
      ),
      staleTime: 120_000,
    })),
  });

  const catalogStats = useQuery({
    queryKey: ['catalog-stats'],
    queryFn: async () => {
      const [cats, prods] = await Promise.all([
        client.get<{ data: unknown[] }>('/categories'),
        client.get<{ meta: { total: number } }>('/products?limit=1'),
      ]);
      return { categories: cats.data.data.length, products: prods.data.meta.total };
    },
    staleTime: 300_000,
  });

  const totalPending = useMemo(() => results.filter((q) => q.isPending).length, [results]);

  return (
    <div className="mx-auto max-w-7xl space-y-10 pb-12">
      <section className="rounded-2xl border border-white/[0.06] bg-bg-surface/60 p-6 md:p-8">
        <div className="flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
          <div className="max-w-2xl">
            <h1 className="font-display text-2xl font-bold tracking-tight md:text-3xl">
              Plan your next build.
            </h1>
            <p className="mt-2 text-sm leading-relaxed text-fg-muted md:text-base">
              Pick parts against a real catalog, check compatibility before you buy, and get
              recommendations scored against your budget and workload — not marketing copy.
            </p>
            <div className="mt-5 flex flex-wrap gap-2">
              <Link
                to="/pc-architect"
                className="inline-flex items-center gap-2 rounded-lg bg-accent-primary px-4 py-2 text-sm font-semibold text-white transition hover:brightness-110"
              >
                Start a PC build <ArrowRight size={14} />
              </Link>
              <Link
                to="/setup-builder"
                className="inline-flex items-center gap-2 rounded-lg border border-white/10 bg-white/[0.03] px-4 py-2 text-sm font-medium text-fg-primary transition hover:bg-white/[0.06]"
              >
                Build a full desk setup
              </Link>
            </div>
          </div>
          <dl className="flex shrink-0 gap-6 md:gap-8">
            <div>
              <dt className="text-[11px] font-medium uppercase tracking-wider text-fg-muted">Products</dt>
              <dd className="mt-1 font-display text-2xl font-semibold">
                {catalogStats.data ? catalogStats.data.products : '—'}
              </dd>
            </div>
            <div>
              <dt className="text-[11px] font-medium uppercase tracking-wider text-fg-muted">Categories</dt>
              <dd className="mt-1 font-display text-2xl font-semibold">
                {catalogStats.data ? catalogStats.data.categories : '—'}
              </dd>
            </div>
            <div>
              <dt className="text-[11px] font-medium uppercase tracking-wider text-fg-muted">Scoring</dt>
              <dd className="mt-1 font-display text-2xl font-semibold">Rule-based</dd>
            </div>
          </dl>
        </div>
      </section>

      <section>
        <SectionHeader title="Browse Categories" subtitle="Every category runs the same weighted-scoring engine against the live catalog" />
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {categories.map((c) => <CategoryCard key={c.to} {...c} />)}
        </div>
      </section>

      {queries.map((q, i) => {
        const res = results[i];
        const items = res.data?.results ?? [];
        return (
          <section key={q.key}>
            <SectionHeader
              title={q.title}
              subtitle={`Highest-weighted ${q.category} picks for a typical ${((q.prefs.primary_usage as string[] | undefined)?.[0] ?? '').toLowerCase()} workload`}
              action={
                <Link to={`/${q.category}`} className="hidden items-center gap-1 rounded-xl border border-white/5 bg-white/[0.03] px-3 py-1.5 text-xs font-medium text-fg-muted transition hover:border-accent-primary/30 hover:text-fg-primary sm:inline-flex">
                  View all
                </Link>
              }
            />
            {res.isPending && (
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {Array.from({ length: 4 }).map((_, j) => <Skeleton key={j} className="h-72" />)}
              </div>
            )}
            {res.isError && (
              <EmptyState icon={q.icon} title="Could not load recommendations" hint="Check that the backend is running." />
            )}
            {res.isSuccess && items.length === 0 && (
              <EmptyState icon={q.icon} title="No results" hint="The recommendation engine returned nothing for this category." />
            )}
            {res.isSuccess && items.length > 0 && (
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {items.slice(0, 4).map((r) => {
                  const card: ProductCardData = {
                    id: String(r.id),
                    brand: r.brand,
                    name: r.model,
                    price: Number(r.price_inr),
                    score: r.score,
                    tone: TONES[q.category],
                    icon: ICONS[q.category],
                  };
                  return <ProductCard key={r.id} product={card} />;
                })}
              </div>
            )}
          </section>
        );
      })}
      {totalPending > 0 && <span className="sr-only">Loading recommendations</span>}
    </div>
  );
}
