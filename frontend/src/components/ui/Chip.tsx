import { cn } from '@/utils/cn';

interface ChipProps {
  label: string;
  selected: boolean;
  onClick: () => void;
  tone?: 'accent' | 'cyan';
}

export function Chip({ label, selected, onClick, tone = 'accent' }: ChipProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={selected}
      className={cn(
        'rounded-full border px-3.5 py-1.5 text-xs font-medium transition',
        selected
          ? tone === 'accent'
            ? 'border-accent-primary/50 bg-accent-primary/15 text-accent-secondary shadow-glow'
            : 'border-accent-secondary/50 bg-accent-secondary/15 text-accent-secondary shadow-glow-cyan'
          : 'border-white/10 bg-white/[0.03] text-fg-muted hover:border-white/20 hover:bg-white/[0.06] hover:text-fg-primary',
      )}
    >
      {label}
    </button>
  );
}
