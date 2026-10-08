import { Cpu } from 'lucide-react';

export function BrandLogo() {
  return (
    <div className="flex items-center gap-3 px-4 py-5">
      <div className="relative">
        <div className="absolute inset-0 rounded-xl bg-accent-primary/40 blur-md" />
        <div className="relative flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-accent-primary to-accent-secondary">
          <Cpu size={18} className="text-white" />
        </div>
      </div>
      <div className="leading-tight">
        <div className="font-display text-base font-semibold tracking-tight">
          Tech Architect <span className="text-accent-primary">AI</span>
        </div>
        <div className="text-[10px] uppercase tracking-[0.18em] text-fg-muted">
          Intelligent Tech Advisor
        </div>
      </div>
    </div>
  );
}
