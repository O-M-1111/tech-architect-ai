import { Bookmark, LogIn, Trash2 } from 'lucide-react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';
import { QueryBoundary } from '@/components/ui/QueryBoundary';
import { useAuth } from '@/hooks/useAuth';
import { useSavedProducts, useRemoveSaved, useBuilds, useDeleteBuild } from '@/hooks/api';

export function SavedProducts() {
  const { isAuthenticated } = useAuth();
  const saved = useSavedProducts();
  const builds = useBuilds();
  const removeSaved = useRemoveSaved();
  const removeBuild = useDeleteBuild();

  if (!isAuthenticated) {
    return (
      <div className="mx-auto max-w-md py-12">
        <EmptyState
          icon={LogIn}
          title="Sign in to see your saved products"
          hint="Saved items and builds are stored per account."
          action={<Link to="/settings"><Button>Go to Settings</Button></Link>}
        />
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-5xl space-y-8 pb-12">
      <header>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-fg-muted">
          <Bookmark size={14} className="text-accent-secondary" /> Saved
        </div>
        <h1 className="mt-2 font-display text-2xl font-bold tracking-tight md:text-3xl">Saved Products & Builds</h1>
      </header>

      <section>
        <h2 className="mb-3 font-display text-sm font-semibold">Saved Products</h2>
        <QueryBoundary
          isLoading={saved.isPending}
          isError={saved.isError}
          error={saved.error}
          onRetry={() => saved.refetch()}
          empty={(saved.data?.items?.length ?? 0) === 0}
          emptyNode={<EmptyState icon={Bookmark} title="Nothing saved yet" hint="Add products from any advisor or compare page." />}
        >
          <ul className="space-y-2">
            {saved.data?.items.map((s) => (
              <li key={s.id} className="glass-card flex items-center justify-between gap-3 p-4">
                <div>
                  <div className="font-display text-sm font-semibold">{s.brand} {s.model}</div>
                  <div className="text-xs text-fg-muted">{s.category_slug} ? Rs {Number(s.price_inr).toLocaleString('en-IN')}</div>
                </div>
                <Button variant="ghost" size="sm" icon={<Trash2 size={14} />} onClick={() => removeSaved.mutate(s.product_id, { onSuccess: () => saved.refetch() })}>Remove</Button>
              </li>
            ))}
          </ul>
        </QueryBoundary>
      </section>

      <section>
        <h2 className="mb-3 font-display text-sm font-semibold">Saved Builds</h2>
        <QueryBoundary
          isLoading={builds.isPending}
          isError={builds.isError}
          error={builds.error}
          onRetry={() => builds.refetch()}
          empty={(builds.data?.length ?? 0) === 0}
          emptyNode={<EmptyState icon={Bookmark} title="No saved builds" hint="Save a build from the PC Architect page." />}
        >
          <ul className="space-y-2">
            {builds.data?.map((b) => (
              <li key={b.id} className="glass-card flex items-center justify-between gap-3 p-4">
                <div>
                  <div className="font-display text-sm font-semibold">{b.name}</div>
                  <div className="text-xs text-fg-muted">{b.component_count} components ? Rs {Number(b.total_price_inr ?? 0).toLocaleString('en-IN')}</div>
                </div>
                <Button variant="ghost" size="sm" icon={<Trash2 size={14} />} onClick={() => removeBuild.mutate(b.id, { onSuccess: () => builds.refetch() })}>Delete</Button>
              </li>
            ))}
          </ul>
        </QueryBoundary>
      </section>
    </div>
  );
}
