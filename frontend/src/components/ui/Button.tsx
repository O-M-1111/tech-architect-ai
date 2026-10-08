import { cn } from '@/utils/cn';

type Variant = 'primary' | 'secondary' | 'ghost' | 'outline';
type Size = 'sm' | 'md' | 'lg';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
  icon?: React.ReactNode;
}

const variantMap: Record<Variant, string> = {
  primary: 'bg-gradient-to-r from-accent-primary to-accent-primary/80 text-white shadow-glow hover:brightness-110',
  secondary: 'bg-white/[0.06] text-fg-primary border border-white/10 hover:bg-white/[0.1]',
  ghost: 'text-fg-muted hover:bg-white/5 hover:text-fg-primary',
  outline: 'border border-accent-primary/40 text-accent-primary hover:bg-accent-primary/10',
};

const sizeMap: Record<Size, string> = {
  sm: 'h-8 px-3 text-xs',
  md: 'h-10 px-4 text-sm',
  lg: 'h-11 px-5 text-sm',
};

export function Button({ variant = 'primary', size = 'md', icon, className, children, ...rest }: ButtonProps) {
  return (
    <button
      className={cn(
        'inline-flex items-center justify-center gap-2 rounded-xl font-semibold transition disabled:cursor-not-allowed disabled:opacity-50',
        variantMap[variant],
        sizeMap[size],
        className,
      )}
      {...rest}
    >
      {icon}
      {children}
    </button>
  );
}
