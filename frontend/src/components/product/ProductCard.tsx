import { useState } from 'react';
import { ArrowUpRight } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { ProgressBar } from '@/components/ui/ProgressBar';
import { ProductDetailModal } from '@/components/product/ProductDetailModal';
import { cn } from '@/utils/cn';
import type { LucideIcon } from 'lucide-react';

export interface ProductCardData {
  id: string;
  brand: string;
  name: string;
  price: number;
  score: number;
  tone: string;
  icon: LucideIcon;
  tag?: string;
  tagTone?: 'accent' | 'success' | 'warning';
}

interface ProductCardProps {
  product: ProductCardData;
  className?: string;
}

const formatINR = (n: number) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);

export function ProductCard({ product, className }: ProductCardProps) {
  const Icon = product.icon;
  const [open, setOpen] = useState(false);
  return (
    <article
      className={cn(
        'glass-card group relative flex flex-col overflow-hidden p-4 transition',
        'hover:border-accent-primary/30 hover:shadow-glow',
        className,
      )}
    >
      {product.tag && (
        <div className="absolute right-3 top-3 z-10">
          <Badge tone={product.tagTone ?? 'accent'}>{product.tag}</Badge>
        </div>
      )}
      <div className={cn('relative mb-4 flex h-32 items-center justify-center overflow-hidden rounded-xl border border-white/5 bg-gradient-to-br', product.tone)}>
        <Icon size={48} className="relative text-white/85 transition-transform duration-300 group-hover:scale-110" strokeWidth={1.25} />
      </div>
      <div className="flex flex-1 flex-col">
        <div className="text-[11px] font-medium uppercase tracking-wider text-fg-muted">{product.brand}</div>
        <h3 className="mt-0.5 line-clamp-2 font-display text-sm font-semibold leading-snug tracking-tight">{product.name}</h3>
        <div className="mt-2 flex items-baseline justify-between gap-2">
          <div className="font-display text-base font-semibold">{formatINR(product.price)}</div>
          <div className="text-xs font-semibold text-accent-secondary">{Math.round(product.score)}/100</div>
        </div>
        <div className="mt-2">
          <ProgressBar value={product.score} tone="cyan" />
        </div>
        <button
          type="button"
          onClick={() => setOpen(true)}
          className="mt-4 inline-flex items-center justify-between rounded-xl border border-white/5 bg-white/[0.03] px-3 py-2 text-xs font-semibold text-fg-muted transition group-hover:border-accent-primary/30 group-hover:bg-accent-primary/10 group-hover:text-fg-primary"
        >
          View Details
          <ArrowUpRight size={14} className="text-fg-muted transition group-hover:text-accent-secondary" />
        </button>
      </div>
      <ProductDetailModal productId={open ? Number(product.id) : null} onClose={() => setOpen(false)} />
    </article>
  );
}
