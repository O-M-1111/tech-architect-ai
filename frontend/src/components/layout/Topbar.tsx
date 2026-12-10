import { useState } from 'react';
import { LogOut, Moon, Search, Sparkles, Sun, User } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import { useTheme } from '@/hooks/useTheme';
import { useAuth } from '@/hooks/useAuth';
import { cn } from '@/utils/cn';

export function Topbar() {
  const { theme, toggleTheme } = useTheme();
  const { user, isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();
  const [q, setQ] = useState('');

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const term = q.trim();
    if (term) navigate(`/search?q=${encodeURIComponent(term)}`);
  };

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center gap-3 border-b border-white/5 bg-bg-base/70 px-4 backdrop-blur-xl md:px-6">
      <form onSubmit={submit} className="relative flex-1 max-w-xl">
        <Search size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-fg-muted" />
        <input
          type="search"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search products, brands… (Enter)"
          aria-label="Search products"
          className="w-full rounded-xl border border-white/5 bg-white/[0.03] py-2 pl-9 pr-4 text-sm text-fg-primary placeholder:text-fg-muted/70 outline-none transition focus-visible:border-accent-primary/60 focus-visible:bg-white/[0.05] focus-visible:ring-2 focus-visible:ring-accent-primary/40"
        />
      </form>

      <div className="ml-auto flex items-center gap-1.5">
        <IconButton label="Toggle theme" onClick={toggleTheme}>
          {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
        </IconButton>

        {isAuthenticated ? (
          <div className="flex items-center gap-1.5">
            <span className="hidden max-w-[120px] truncate text-xs text-fg-muted sm:inline">
              {user?.name ?? user?.email}
            </span>
            <IconButton label="Log out" onClick={() => { logout(); navigate('/'); }}>
              <LogOut size={16} />
            </IconButton>
          </div>
        ) : (
          <Link
            to="/settings"
            aria-label="Sign in"
            className="flex h-9 w-9 items-center justify-center rounded-xl border border-white/5 bg-white/[0.03] text-fg-muted transition hover:border-accent-primary/30 hover:bg-white/[0.06] hover:text-fg-primary"
          >
            <User size={16} />
          </Link>
        )}

        <Link
          to="/assistant"
          className="ml-1 hidden items-center gap-2 rounded-xl bg-accent-primary px-3 py-2 text-xs font-semibold text-white transition hover:brightness-110 sm:flex"
        >
          <Sparkles size={14} />
          AI Assistant
        </Link>
      </div>
    </header>
  );
}

function IconButton({ label, onClick, children }: { label: string; onClick?: () => void; children: React.ReactNode }) {
  return (
    <button
      type="button"
      aria-label={label}
      onClick={onClick}
      className={cn(
        'relative flex h-9 w-9 items-center justify-center rounded-xl border border-white/5 bg-white/[0.03] text-fg-muted transition',
        'hover:border-accent-primary/30 hover:bg-white/[0.06] hover:text-fg-primary',
        'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent-primary/60',
      )}
    >
      {children}
    </button>
  );
}
