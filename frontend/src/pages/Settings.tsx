import { useState } from 'react';
import { LogIn, LogOut, Moon, Settings as Cog, Sun, UserPlus } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { useAuth } from '@/hooks/useAuth';
import { useTheme } from '@/hooks/useTheme';

export function Settings() {
  const { user, isAuthenticated, login, register, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      if (mode === 'login') await login(email, password);
      else await register(email, password, name || undefined);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6 pb-12">
      <header>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.2em] text-fg-muted">
          <Cog size={14} className="text-accent-secondary" /> Settings
        </div>
        <h1 className="mt-2 font-display text-2xl font-bold tracking-tight">Account & Preferences</h1>
      </header>

      <section className="glass-card p-6">
        <div className="mb-4 flex items-center justify-between">
          <div className="font-display text-sm font-semibold">Theme</div>
          <Button variant="secondary" size="sm" icon={theme === 'dark' ? <Sun size={14} /> : <Moon size={14} />} onClick={toggleTheme}>
            {theme === 'dark' ? 'Switch to light' : 'Switch to dark'}
          </Button>
        </div>
      </section>

      <section className="glass-card p-6">
        <div className="mb-4 flex items-center justify-between">
          <div className="font-display text-sm font-semibold">Account</div>
          {isAuthenticated && <Badge tone="success">Signed in</Badge>}
        </div>

        {isAuthenticated ? (
          <div className="space-y-3">
            <div className="text-sm">
              <div className="text-fg-muted">Email</div>
              <div className="font-display">{user?.email}</div>
            </div>
            {user?.name && (
              <div className="text-sm">
                <div className="text-fg-muted">Name</div>
                <div className="font-display">{user.name}</div>
              </div>
            )}
            <Button variant="secondary" icon={<LogOut size={14} />} onClick={logout}>Sign out</Button>
          </div>
        ) : (
          <form onSubmit={submit} className="space-y-3">
            <div className="flex gap-2">
              <Button type="button" variant={mode === 'login' ? 'primary' : 'ghost'} size="sm" onClick={() => setMode('login')}><LogIn size={12} /> Sign in</Button>
              <Button type="button" variant={mode === 'register' ? 'primary' : 'ghost'} size="sm" onClick={() => setMode('register')}><UserPlus size={12} /> Register</Button>
            </div>

            <div>
              <label htmlFor="email" className="mb-1 block text-xs font-semibold uppercase tracking-wider text-fg-muted">Email</label>
              <Input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required autoComplete="email" />
            </div>

            {mode === 'register' && (
              <div>
                <label htmlFor="name" className="mb-1 block text-xs font-semibold uppercase tracking-wider text-fg-muted">Name (optional)</label>
                <Input id="name" value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" />
              </div>
            )}

            <div>
              <label htmlFor="password" className="mb-1 block text-xs font-semibold uppercase tracking-wider text-fg-muted">Password</label>
              <Input id="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required minLength={mode === 'register' ? 8 : 1} autoComplete={mode === 'login' ? 'current-password' : 'new-password'} />
            </div>

            {error && <p className="text-xs text-rose-300">{error}</p>}

            <Button type="submit" disabled={busy}>{busy ? 'Working...' : mode === 'login' ? 'Sign in' : 'Create account'}</Button>
          </form>
        )}
      </section>
    </div>
  );
}
