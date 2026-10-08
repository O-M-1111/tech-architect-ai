import { cn } from '@/utils/cn';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  glass?: boolean;
  hover?: boolean;
}

export function Card({ glass = true, hover = false, className, ...rest }: CardProps) {
  return (
    <div
      className={cn(
        glass ? 'glass-card' : 'rounded-2xl border border-white/5 bg-bg-surface',
        hover && 'transition hover:border-accent-primary/30 hover:shadow-glow',
        'p-5',
        className,
      )}
      {...rest}
    />
  );
}
