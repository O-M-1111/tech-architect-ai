import { useMemo } from 'react';
import { Cpu, Headphones, Monitor, Search, Smartphone, Speaker, Tv, TrendingUp, Wallet, Star } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useQueries } from '@tanstack/react-query';
import { apiPost } from '@/services/api';
import { CategoryCard } from '@/components/dashboard/CategoryCard';
import { ProductCard, type ProductCardData } from '@/components/product/ProductCard';
import { SectionHeader } from '@/components/ui/SectionHeader';
import { Skeleton } from '@/components/ui/Skeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import type { RecommendationResultFromAPI, Category } from '@/lib/adapters';
import type { LucideIcon } from 'lucide-react';

const categories = [
  { title: 'Build a PC', subtitle: 'Custom PC configuration', icon: Cpu, to: '/pc-architect', tone: 'from-violet-500/15 to-transparent' },
  { title: 'Find a Smartphone', subtitle: 'Latest smartphones', icon: Smartphone, to: '/smartphone', tone: 'from-fuchsia-500/15 to-transparent' },
  { title: 'Find a Monitor', subtitle: 'Gaming & professional', icon: Monitor, to: '/monitor', tone: 'from-cyan-500/15 to-transparent' },
  { title: 'Find Headphones', subtitle: 'Gaming, music, work', icon: Headphones, to: '/headphone', tone: 'from-blue-500/15 to-transparent' },
  { title: 'Find Speakers', subtitle: 'Home & portable', icon: Speaker, to: '/speaker', tone: 'from-purple-500/15 to-transparent' },
  { title: 'Find a TV', subtitle: 'Smart TVs & entertainment', icon: Tv, to: '/tv', tone: 'from-indigo-500/15 to-transparent' },
];

const ICONS: Record<Category, LucideIcon> = {
  pc: Cpu, smartphone: Smartphone, monitor: Monitor,
  headphone: Headphones, speaker: Speaker, tv: Tv,
};

const TONES: Record<Category, string> = {
  pc: 'from-violet-500/25 to-transparent',
  smartphone: 'from-fuchsia-500/25 to-transparent',
  monitor: 'from-cyan-500/25 to-transparent',
  headphone: 'from-blue-500/25 to-transparent',
  speaker: 'from-purple-500/25 to-transparent',
  tv: 'from-indigo-500/25 to-transparent',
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
  { key: 'rec-monitor', title: 'Top Rated Monitors', icon: Star, category: 'monitor', prefs: { primary_usage: ['Gaming'], limit: 4 } },
  { key: 'rec-headphone', title: 'Best Value Headphones', icon: Wallet, category: 'headphone', prefs: { primary_usage: ['Music'], limit: 4 } },
  { key: 'rec-tv', title: 'Popular TVs', icon: TrendingUp, category: 'tv', prefs: { primary_usage: ['Movies'], limit: 4 } },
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

  const totalPending = useMemo(() => results.filter((q) => q.isPending).length, [results]);

  return (
    <div className="mx-auto max-w-7xl space-y-10 pb-12">
      <section className="relative overflow-hidden rounded-3xl border border-white/5 bg-gradient-to-br from-accent-primary/10 via-transparent to-accent-secondary/5 p-6 md:p-10">
        <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-accent-primary/20 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-32 -left-16 h-72 w-72 rounded-full bg-accent-secondary/10 blur-3xl" />
        <div className="relative">
          <p className="text-sm text-fg-muted">Welcome to</p>
          <h1 className="mt-1 font-display text-3xl font-bold tracking-tight md:text-4xl">
            Tech Architect <span className="text-gradient">AI</span>
          </h1>
          <p className="mt-2 max-w-2xl text-sm text-fg-muted md:text-base">
            AI-Powered Intelligent Consumer Electronics Recommendation Platform
          </p>

          <div className="mt-6 flex items-center gap-2 rounded-2xl border border-white/5 bg-white/[0.03] p-2 backdrop-blur-xl">
            <div className="flex flex-1 items-center gap-2 px-3">
              <Search size={16} className="text-fg-muted" aria-hidden />
              <input
                type="search"
                placeholder="What are you looking for today?"
                aria-label="Search"
                className="flex-1 bg-transparent py-2 text-sm text-fg-primary placeholder:text-fg-muted/70 outline-none"
              />
            </div>
            <button
              type="button"
              aria-label="Search"
              className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-accent-primary to-accent-primary/80 text-white shadow-glow transition hover:brightness-110"
            >
              <Search size={16} />
            </button>
          </div>
        </div>
      </section>

      <section>
        <SectionHeader title="Browse Categories" subtitle="Pick a category to get intelligent recommendations" />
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
              subtitle={`Live ${q.category} picks from the database`}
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
    </div>
  );
}
