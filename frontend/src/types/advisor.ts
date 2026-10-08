import type { LucideIcon } from 'lucide-react';

export interface ScoreItem {
  label: string;
  value: number;
}

export interface RecommendationItem {
  id: string;
  brand: string;
  name: string;
  price: number;
  score: number;
  rank: number;
  isBestMatch?: boolean;
  icon: LucideIcon;
  tone: string;
  scores: ScoreItem[];
  why: string;
}

export type PreferenceValues = Record<string, number | string[] | string>;

export type PreferenceField =
  | { type: 'slider'; key: string; label: string; min: number; max: number; step: number; format?: (v: number) => string }
  | { type: 'checkbox'; key: string; label: string; options: string[] }
  | { type: 'select'; key: string; label: string; options: string[] };
