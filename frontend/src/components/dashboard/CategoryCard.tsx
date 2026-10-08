import { ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';
import { cn } from '@/utils/cn';
import type { LucideIcon } from 'lucide-react';

interface CategoryCardProps {
  title: string;
  subtitle: string;
  icon: LucideIcon;
  to: string;
  tone: string;
}

export function CategoryCard({ title, subtitle, icon: Icon, to, tone }: CategoryCardProps) {
  return (
    <Link to={to} className="group block">
      <div className={cn('glass-card relative flex h-full flex-col overflow-hidden bg-gradient-to-br p-5 transition-all', tone, 'group-hover:border-accent-primary/30 group-hover:shadow-glow')}>
        <div className="relative flex items-start justify-between">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-white/5 bg-white/[0.05] backdrop-blur">
            <Icon size={22} className="text-accent-secondary" strokeWidth={1.75} />
          </div>
          <ArrowRight size={18} className="mt-1 text-fg-muted transition-all group-hover:translate-x-1 group-hover:text-accent-secondary" />
        </div>
        <div className="relative mt-5">
          <h3 className="font-display text-base font-semibold tracking-tight">{title}</h3>
          <p className="mt-0.5 text-sm text-fg-muted">{subtitle}</p>
        </div>
      </div>
    </Link>
  );
}
