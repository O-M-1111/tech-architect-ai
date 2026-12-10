import { useState } from 'react';
import { ArrowUpRight, CheckCircle2 } from 'lucide-react';
import { ProgressBar } from '@/components/ui/ProgressBar';
import { ProductDetailModal } from '@/components/product/ProductDetailModal';
import { cn } from '@/utils/cn';
import type { RecommendationItem } from '@/types/advisor';

const formatINR = (n: number) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);

export function RecommendationCard({ item, className }: { item: RecommendationItem; className?: string }) {
  const Icon = item.icon;
  const [open, setOpen] = useState(false);
  return (
    <article
      className={cn(
        'glass-card group relative flex flex-col overflow-hidden p-4 transition',
        'hover:border-accent-primary/30 hover:shadow-glow',
        item.isBestMatch && 'border-accent-primary/40',
        className,
      )}
    >
      <div
        className={cn(
          'absolute left-3 top-3 z-10 flex h-6 min-w-6 items-center justify-center rounded-full px-1.5 text-[11px] font-bold',
          item.isBestMatch ? 'bg-accent-primary text-white shadow-glow' : 'bg-white/[0.06] text-fg-muted ring-1 ring-white/10',
        )}
      >
        #{item.rank}
      </div>
      {item.isBestMatch && (
        <div className="absolute right-3 top-3 z-10 flex items-center gap-1 rounded-full border border-accent-primary/40 bg-accent-primary/15 px-2.5 py-0.5 text-[10px] font-semibold text-accent-secondary">
          <CheckCircle2 size={10} />
          Best Match
        </div>
      )}
      <div className={cn('relative mb-4 flex h-36 items-center justify-center overflow-hidden rounded-xl border border-white/5 bg-gradient-to-br', item.tone)}>
        <Icon size={56} strokeWidth={1.1} className="relative text-white/90 transition-transform duration-300 group-hover:scale-105" aria-hidden />
      </div>
      <div className="flex flex-1 flex-col">
        <div className="text-[11px] font-medium uppercase tracking-wider text-fg-muted">{item.brand}</div>
        <h3 className="mt-0.5 line-clamp-2 font-display text-sm font-semibold leading-snug tracking-tight">{item.name}</h3>
        <div className="mt-2 flex items-baseline justify-between gap-2">
          <div className="font-display text-base font-semibold">{formatINR(item.price)}</div>
          <div className="rounded-full border border-accent-secondary/30 bg-accent-secondary/10 px-2 py-0.5 text-[11px] font-bold text-accent-secondary">
            {Math.round(item.score)}/100
          </div>
        </div>
        <div className="mt-4 space-y-2">
          {item.scores.map((s) => (
            <div key={s.label}>
              <div className="mb-1 flex items-center justify-between text-[11px]">
                <span className="text-fg-muted">{s.label}</span>
                <span className="font-semibold text-fg-primary">{s.value}</span>
              </div>
              <ProgressBar value={s.value} tone="cyan" />
            </div>
          ))}
        </div>
        <div className="mt-4 rounded-lg border border-white/5 bg-white/[0.02] p-2.5 text-[11px] leading-relaxed text-fg-muted">
          <span className="font-semibold text-fg-primary">Why: </span>
          {item.why}
        </div>
        <button
          type="button"
          onClick={() => setOpen(true)}
          className="mt-4 inline-flex items-center justify-between rounded-xl bg-accent-primary px-3 py-2 text-xs font-semibold text-white transition hover:brightness-110"
        >
          View Details
          <ArrowUpRight size={14} />
        </button>
      </div>
      <ProductDetailModal productId={open ? Number(item.id) : null} onClose={() => setOpen(false)} />
    </article>
  );
}
