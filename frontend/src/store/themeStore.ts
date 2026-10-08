import { create } from 'zustand';
import type { ThemeMode } from '@/types';

interface ThemeState {
  theme: ThemeMode;
  setTheme: (mode: ThemeMode) => void;
  toggleTheme: () => void;
}

function applyTheme(mode: ThemeMode): void {
  const root = document.documentElement;
  if (mode === 'light') root.classList.add('light');
  else root.classList.remove('light');
}

export const useThemeStore = create<ThemeState>((set, get) => ({
  theme: 'dark',
  setTheme: (theme) => {
    applyTheme(theme);
    set({ theme });
  },
  toggleTheme: () => {
    const next = get().theme === 'dark' ? 'light' : 'dark';
    applyTheme(next);
    set({ theme: next });
  },
}));
