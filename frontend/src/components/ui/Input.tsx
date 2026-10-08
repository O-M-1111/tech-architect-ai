import { cn } from '@/utils/cn';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  leadingIcon?: React.ReactNode;
}

export function Input({ leadingIcon, className, ...rest }: InputProps) {
  return (
    <div className="relative w-full">
      {leadingIcon && (
        <div className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-fg-muted">
          {leadingIcon}
        </div>
      )}
      <input
        className={cn(
          'w-full rounded-xl border border-white/5 bg-white/[0.03] py-2.5 text-sm text-fg-primary placeholder:text-fg-muted/70 outline-none transition',
          'focus:border-accent-primary/40 focus:bg-white/[0.05]',
          leadingIcon ? 'pl-9' : 'pl-4',
          'pr-4',
          className,
        )}
        {...rest}
      />
    </div>
  );
}
