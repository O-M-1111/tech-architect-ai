import type { LucideIcon } from 'lucide-react';

export function EmptyState({ icon: Icon, title, hint, action }: {
  icon: LucideIcon;
  title: string;
  hint?: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="glass-card flex flex-col items-center gap-3 p-8 text-center">
      <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-white/5 bg-white/[0.03]">
        <Icon size={20} className="text-accent-secondary" />
      </div>
      <div>
        <div className="font-display text-sm font-semibold">{title}</div>
        {hint && <p className="mt-1 text-xs text-fg-muted">{hint}</p>}
      </div>
      {action}
    </div>
  );
}
