import { Cpu } from 'lucide-react';

export function BrandLogo() {
  return (
    <div className="flex items-center gap-3 px-4 py-5">
      <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-accent-primary">
        <Cpu size={18} className="text-white" />
      </div>
      <div className="leading-tight">
        <div className="font-display text-base font-semibold tracking-tight">
          Tech Architect <span className="text-accent-primary">AI</span>
        </div>
        <div className="text-[10px] uppercase tracking-[0.18em] text-fg-muted">
          PC builds & tech buying advice
        </div>
      </div>
    </div>
  );
}
