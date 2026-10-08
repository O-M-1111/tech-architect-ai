import { NavLink } from 'react-router-dom';
import { navigation } from '@/data/navigation';
import { cn } from '@/utils/cn';
import { BrandLogo } from './BrandLogo';

export function Sidebar() {
  return (
    <aside className="hidden md:flex h-full w-64 shrink-0 flex-col border-r border-white/5 bg-bg-surface/40 backdrop-blur-xl">
      <BrandLogo />
      <nav className="scrollbar-thin flex-1 overflow-y-auto px-3 pb-6">
        {navigation.map((section, idx) => (
          <div key={idx} className="mb-4">
            {section.label && (
              <div className="px-3 pb-2 pt-3 text-[10px] font-semibold uppercase tracking-[0.18em] text-fg-muted/70">
                {section.label}
              </div>
            )}
            <ul className="space-y-1">
              {section.items.map((item) => {
                const Icon = item.icon;
                return (
                  <li key={item.to}>
                    <NavLink
                      to={item.to}
                      end={item.end}
                      className={({ isActive }) =>
                        cn(
                          'group relative flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium transition-all',
                          isActive
                            ? 'bg-gradient-to-r from-accent-primary/20 to-transparent text-fg-primary'
                            : 'text-fg-muted hover:bg-white/5 hover:text-fg-primary',
                        )
                      }
                    >
                      {({ isActive }) => (
                        <>
                          {isActive && (
                            <span className="absolute left-0 top-1/2 h-5 w-0.5 -translate-y-1/2 rounded-full bg-accent-secondary shadow-glow-cyan" />
                          )}
                          <Icon
                            size={16}
                            className={cn(
                              'shrink-0 transition-colors',
                              isActive
                                ? 'text-accent-secondary'
                                : 'text-fg-muted group-hover:text-accent-primary',
                            )}
                          />
                          <span className="truncate">{item.label}</span>
                        </>
                      )}
                    </NavLink>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </nav>
      <div className="border-t border-white/5 p-4">
        <div className="rounded-xl border border-accent-primary/20 bg-accent-primary/5 p-3 text-xs text-fg-muted">
          <div className="mb-1 font-semibold text-fg-primary">Tech Architect AI</div>
          Deterministic engines + grounded AI assistant.
        </div>
      </div>
    </aside>
  );
}
