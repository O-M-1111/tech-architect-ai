import { cn } from '@/utils/cn';
import type { LucideIcon } from 'lucide-react';

interface WizardSectionProps {
  step: number;
  title: string;
  description?: string;
  icon: LucideIcon;
  children: React.ReactNode;
  className?: string;
}

export function WizardSection({ step, title, description, icon: Icon, children, className }: WizardSectionProps) {
  return (
    <section className={cn('glass-card p-6', className)}>
      <header className="mb-5 flex items-start gap-4">
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-white/5 bg-gradient-to-br from-accent-primary/20 to-transparent">
          <Icon size={18} className="text-accent-secondary" />
        </div>
        <div className="min-w-0 flex-1">
          <span className="text-[10px] font-semibold uppercase tracking-[0.2em] text-fg-muted">Step {step}</span>
          <h2 className="mt-0.5 font-display text-base font-semibold tracking-tight">{title}</h2>
          {description && <p className="mt-1 text-sm text-fg-muted">{description}</p>}
        </div>
      </header>
      {children}
    </section>
  );
}
