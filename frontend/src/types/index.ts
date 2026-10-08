import type { LucideIcon } from 'lucide-react';

export type ThemeMode = 'dark' | 'light';

export interface NavItem {
  label: string;
  to: string;
  icon: LucideIcon;
  end?: boolean;
}

export interface NavSection {
  label?: string;
  items: NavItem[];
}
