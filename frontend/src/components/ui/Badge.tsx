import { cn } from '@/utils/cn';

type Tone = 'neutral' | 'success' | 'warning' | 'danger' | 'accent';

interface BadgeProps {
  tone?: Tone;
  className?: string;
  children: React.ReactNode;
}

const toneMap: Record<Tone, string> = {
  neutral: 'bg-white/5 text-fg-muted border-white/10',
  success: 'bg-emerald-500/10 text-emerald-300 border-emerald-500/20',
  warning: 'bg-amber-500/10 text-amber-300 border-amber-500/20',
  danger: 'bg-rose-500/10 text-rose-300 border-rose-500/20',
  accent: 'bg-accent-primary/15 text-accent-secondary border-accent-primary/30',
};

export function Badge({ tone = 'neutral', className, children }: BadgeProps) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-medium',
        toneMap[tone],
        className,
      )}
    >
      {children}
    </span>
  );
}
