import { Cpu, Headphones, Keyboard, Laptop, Monitor, Mouse, Smartphone, Speaker, Tv } from 'lucide-react';
import type { LucideIcon } from 'lucide-react';
import type { RecommendationItem } from '@/types/advisor';

export interface RecommendationResultFromAPI {
  rank: number;
  id: number;
  brand: string;
  model: string;
  price_inr: number;
  score: number;
  score_breakdown: { key: string; label: string; weight: number; raw: number; weighted: number; reason: string }[];
  why: string;
}

export type Category = 'pc' | 'smartphone' | 'monitor' | 'headphone' | 'speaker' | 'tv' | 'laptop' | 'keyboard' | 'mouse';

const ICONS: Record<Category, LucideIcon> = {
  pc: Cpu, smartphone: Smartphone, monitor: Monitor,
  headphone: Headphones, speaker: Speaker, tv: Tv,
  laptop: Laptop, keyboard: Keyboard, mouse: Mouse,
};

const TONES: Record<Category, string> = {
  pc: 'from-violet-500/25 to-transparent',
  smartphone: 'from-fuchsia-500/25 to-transparent',
  monitor: 'from-cyan-500/25 to-transparent',
  headphone: 'from-blue-500/25 to-transparent',
  speaker: 'from-purple-500/25 to-transparent',
  tv: 'from-indigo-500/25 to-transparent',
  laptop: 'from-sky-500/25 to-transparent',
  keyboard: 'from-teal-500/25 to-transparent',
  mouse: 'from-rose-500/25 to-transparent',
};

export function adaptRecommendation(r: RecommendationResultFromAPI, category: Category): RecommendationItem {
  return {
    id: String(r.id),
    brand: r.brand,
    name: r.model,
    price: Number(r.price_inr),
    score: r.score,
    rank: r.rank,
    isBestMatch: r.rank === 1,
    icon: ICONS[category],
    tone: TONES[category],
    scores: r.score_breakdown.slice(0, 5).map((s) => ({ label: s.label, value: Math.round(s.raw) })),
    why: r.why,
  };
}
