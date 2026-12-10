import { useEffect, useMemo, useState } from 'react';
import type { LucideIcon } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { PreferenceSidebar } from '@/components/advisor/PreferenceSidebar';
import { RecommendationCard } from '@/components/advisor/RecommendationCard';
import { QueryBoundary } from '@/components/ui/QueryBoundary';
import { EmptyState } from '@/components/ui/EmptyState';
import { Skeleton } from '@/components/ui/Skeleton';
import { useRecommend } from '@/hooks/api';
import { adaptRecommendation, type Category } from '@/lib/adapters';
import type { PreferenceField, PreferenceValues } from '@/types/advisor';

interface AdvisorPageProps {
  category: Category;
  title: string;
  plural?: string;
  icon: LucideIcon;
  fields: PreferenceField[];
  initialValues: PreferenceValues;
  usageKeyMap: Record<string, string>;
}

function toPrefs(values: PreferenceValues, usageKeyMap: Record<string, string>) {
  const rawUsage = (values.usage as string[]) ?? [];
  const usages = rawUsage.map((u) => usageKeyMap[u] ?? u.toLowerCase());
  return {
    budget_max: values.budget as number,
    primary_usage: usages.length ? usages : ['general'],
    brand_preference: values.brand === 'No Preference' ? undefined : (values.brand as string),
    limit: 4,
  };
}

export function AdvisorPage({ category, title, plural, icon: Icon, fields, initialValues, usageKeyMap }: AdvisorPageProps) {
  const [values, setValues] = useState<PreferenceValues>(initialValues);
  const [applied, setApplied] = useState<PreferenceValues>(initialValues);
  const [updated, setUpdated] = useState(false);
  const recommend = useRecommend();

  const handleUpdate = async () => {
    setApplied(values);
    await recommend.mutateAsync({ category, prefs: toPrefs(values, usageKeyMap) });
    setUpdated(true);
    window.setTimeout(() => setUpdated(false), 2000);
  };

  useEffect(() => {
    void recommend.mutateAsync({ category, prefs: toPrefs(initialValues, usageKeyMap) });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const subtitle = useMemo(() => {
    const budget = `₹${Number(applied.budget).toLocaleString('en-IN')}`;
    const usage = ((applied.usage as string[]) ?? []).join(' · ') || 'General use';
    return `${budget} budget · ${usage}`;
  }, [applied]);

  const adapted = (recommend.data?.results ?? []).map((r) => adaptRecommendation(r, category));
  const noun = plural ?? `${title.replace(' Advisor', '')}s`;

  return (
    <div className="mx-auto max-w-7xl pb-12">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-[300px_1fr]">
        <div>
          <PreferenceSidebar
            fields={fields}
            values={values}
            onChange={(k, v) => setValues((p) => ({ ...p, [k]: v }))}
            onUpdate={handleUpdate}
            updated={updated}
          />
        </div>

        <div>
          <header className="mb-6 flex items-start justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-fg-muted">
                <Icon size={14} className="text-accent-secondary" />
                {title}
              </div>
              <h1 className="mt-2 font-display text-2xl font-bold tracking-tight md:text-3xl">
                Best {noun} for You
              </h1>
              <p className="mt-1 text-sm text-fg-muted">{subtitle}</p>
            </div>
            <Badge tone="neutral" className="mt-1 hidden sm:inline-flex opacity-70">
              Live · Weighted scoring
            </Badge>
          </header>

          <QueryBoundary
            isLoading={recommend.isPending}
            isError={recommend.isError}
            error={recommend.error}
            onRetry={handleUpdate}
            empty={adapted.length === 0 && recommend.isSuccess}
            emptyNode={
              <EmptyState
                icon={Icon}
                title="No matching products"
                hint={(recommend.data?.meta?.note as string) ?? 'Try widening the budget or clearing filters.'}
              />
            }
            loadingNode={
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {Array.from({ length: 4 }).map((_, i) => <Skeleton key={i} className="h-96" />)}
              </div>
            }
          >
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
              {adapted.map((item) => <RecommendationCard key={item.id} item={item} />)}
            </div>
          </QueryBoundary>
        </div>
      </div>
    </div>
  );
}
