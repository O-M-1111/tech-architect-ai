import {
  Bookmark, Cpu, GitCompare, Headphones, Keyboard, Laptop, LayoutDashboard,
  Monitor, MonitorUp, Mouse, Settings, Search, Smartphone, Sparkles, Speaker,
  Tv, Wand2,
} from 'lucide-react';
import type { NavSection } from '@/types';

export const navigation: NavSection[] = [
  {
    items: [{ label: 'Dashboard', to: '/', icon: LayoutDashboard, end: true }],
  },
  {
    label: 'Advisors',
    items: [
      { label: 'PC Architect', to: '/pc-architect', icon: Cpu },
      { label: 'Laptop Advisor', to: '/laptop', icon: Laptop },
      { label: 'Smartphone Advisor', to: '/smartphone', icon: Smartphone },
      { label: 'Monitor Advisor', to: '/monitor', icon: Monitor },
      { label: 'Keyboard Advisor', to: '/keyboard', icon: Keyboard },
      { label: 'Mouse Advisor', to: '/mouse', icon: Mouse },
      { label: 'Headphone Advisor', to: '/headphone', icon: Headphones },
      { label: 'Speaker Advisor', to: '/speaker', icon: Speaker },
      { label: 'TV Advisor', to: '/tv', icon: Tv },
    ],
  },
  {
    label: 'Tools',
    items: [
      { label: 'Setup Builder', to: '/setup-builder', icon: Wand2 },
      { label: 'Upgrade Advisor', to: '/upgrade', icon: MonitorUp },
      { label: 'Compare Products', to: '/compare', icon: GitCompare },
      { label: 'Search Catalog', to: '/search', icon: Search },
      { label: 'Saved Products', to: '/saved', icon: Bookmark },
      { label: 'AI Assistant', to: '/assistant', icon: Sparkles },
    ],
  },
  {
    items: [{ label: 'Settings', to: '/settings', icon: Settings }],
  },
];
