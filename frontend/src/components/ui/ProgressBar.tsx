import { cn } from '@/utils/cn';

interface ProgressBarProps {
  value: number;
  max?: number;
  tone?: 'accent' | 'cyan' | 'success' | 'warning';
  className?: string;
}

const toneMap = {
  accent: 'from-accent-primary to-accent-primary/60',
  cyan: 'from-accent-secondary to-accent-secondary/60',
  success: 'from-emerald-400 to-emerald-400/60',
  warning: 'from-amber-400 to-amber-400/60',
};

export function ProgressBar({ value, max = 100, tone = 'accent', className }: ProgressBarProps) {
  const pct = Math.max(0, Math.min(100, (value / max) * 100));
  return (
    <div className={cn('h-1.5 w-full overflow-hidden rounded-full bg-white/5', className)}>
      <div
        className={cn('h-full rounded-full bg-gradient-to-r', toneMap[tone])}
        style={{ width: `${pct}%` }}
      />
    </div>
  );
}
