import { useMutation, useQuery } from '@tanstack/react-query';
import { apiDelete, apiGet, apiPost } from '@/services/api';
import { useAuth } from '@/hooks/useAuth';
import type { RecommendationResultFromAPI, Category } from '@/lib/adapters';

export interface RecommendationPreferences {
  budget_max?: number;
  budget_min?: number;
  primary_usage?: string[];
  brand_preference?: string;
  min_specs?: Record<string, unknown>;
  weight_overrides?: Record<string, number>;
  limit?: number;
}

export interface RecommendationResponse {
  category: string;
  results: RecommendationResultFromAPI[];
  meta: Record<string, unknown>;
}

export function useRecommend() {
  return useMutation({
    mutationFn: ({ category, prefs }: { category: Category; prefs: RecommendationPreferences }) =>
      apiPost<RecommendationResponse>(`/recommendation/${category}`, prefs),
  });
}

export function useProducts(category?: string) {
  return useQuery({
    queryKey: ['products', { category }],
    queryFn: () => apiGet<{ id: number; brand: string; model: string; price_inr: number; category_slug: string }[]>(
      `/products${category ? `?category=${category}&limit=200` : '?limit=200'}`
    ),
  });
}

export interface BuildComponentOut {
  component_type: string;
  pc_component_id: number;
  product_id: number;
  brand: string;
  model: string;
  price_inr: number;
}

export interface BuildOut {
  mode: string;
  name: string;
  total_price_inr: number;
  performance_score: number;
  value_score: number;
  compatibility_status: string;
  compatibility_summary: { pass: number; warning: number; error: number };
  compatibility_messages: string[];
  component_ids: number[];
  components: BuildComponentOut[];
  rationale: string;
}

export interface OptimizationResponse {
  budget: number;
  requirements: Record<string, unknown>;
  builds: BuildOut[];
  meta: Record<string, unknown>;
}

export function useOptimize() {
  return useMutation({
    mutationFn: (req: {
      budget: number; primary_usage: string[]; resolution: string;
      ram_gb: number; storage_gb: number; upgrade_priority?: string; modes?: string[];
    }) => apiPost<OptimizationResponse>('/optimization/optimize', req),
  });
}

export interface PerformanceEstimate {
  performance_score: number;
  tier: string;
  method: string;
  resolution: string;
  contributions: { key: string; label: string; weight: number; raw: number; weighted: number; reason: string }[];
  ml_available: boolean;
  ml_prediction_fps: number | null;
}

export function usePerformanceEstimate() {
  return useMutation({
    mutationFn: (req: { component_ids: number[]; resolution: string; primary_usage: string[] }) =>
      apiPost<PerformanceEstimate>('/performance/estimate', req),
  });
}

export interface BottleneckResponse {
  verdict: string;
  severity: string;
  summary: string;
  resolution: string;
  workload: string;
  gpu_score: number | null;
  cpu_score: number | null;
  gpu_cpu_ratio: number | null;
  expected_ratio: number;
  deviation_pct: number | null;
  factors: { key: string; label: string; score: number; reason: string }[];
  notes: string[];
}

export function useBottleneck() {
  return useMutation({
    mutationFn: (req: { component_ids: number[]; resolution: string; primary_usage: string[] }) =>
      apiPost<BottleneckResponse>('/bottleneck/analyze', req),
  });
}

export interface AssistantAnswer {
  answer: string;
  intent: string;
  llm_used: boolean;
  llm_provider: string;
  llm_model: string | null;
  llm_error: string | null;
  citations: { type: string; id: string; label: string }[];
  facts: { key: string; value: string; citation: { type: string; id: string; label: string } | null }[];
  knowledge: { doc_id: string; doc_title: string; source_path: string; heading: string | null; text: string; score: number; citation: { type: string; id: string; label: string } }[];
  meta: Record<string, unknown>;
}

export function useAssistant() {
  return useMutation({
    mutationFn: ({ query, context, include_knowledge = true }: {
      query: string;
      context?: Record<string, unknown>;
      include_knowledge?: boolean;
    }) => apiPost<AssistantAnswer>('/assistant/ask', { query, context, include_knowledge }),
  });
}

export interface SetupResponse {
  mode: string;
  total_budget: number;
  total_spent: number;
  remaining_budget: number;
  included_categories: string[];
  allocation: { category: string; allocated_inr: number; spent_inr: number; pct_of_total: number; note: string }[];
  pc: BuildOut | null;
  products: { category: string; product_id: number; brand: string; model: string; price_inr: number; score: number; why: string }[];
  cross_checks: { rule: string; status: string; message: string }[];
  optimization_suggestions: { category: string; action: string; suggested_extra_budget: number; reason: string }[];
  rationale: string;
  meta: Record<string, unknown>;
}

export function useSetup() {
  return useMutation({
    mutationFn: (req: {
      budget: number; primary_usage: string[]; resolution: string;
      ram_gb: number; storage_gb: number; mode: string; optimize_with_remaining?: boolean;
      exclude?: string[];
    }) => apiPost<SetupResponse>('/setup/build', req),
  });
}

export interface CompareResponse {
  category_slug: string;
  category_name: string;
  products: { product_id: number; category_slug: string; brand: string; model: string; price_inr: number }[];
  rows: {
    key: string; label: string; unit: string | null; higher_is_better: boolean;
    values: { product_id: number; raw: number | string | boolean | null; normalized: number | null; is_best: boolean; is_worst: boolean; delta_from_best: number | null; note: string | null }[];
    bounds: { min: number; max: number } | null;
    comparable: boolean;
  }[];
  overall: { product_id: number; normalized_score: number; is_best: boolean }[];
  meta: Record<string, unknown>;
}

export function useCompare() {
  return useMutation({
    mutationFn: (product_ids: number[]) => apiPost<CompareResponse>('/compare/products', { product_ids }),
  });
}

export interface SavedProduct {
  id: number;
  product_id: number;
  brand: string;
  model: string;
  category_slug: string;
  price_inr: number;
  saved_at: string;
}

interface SavedList { items: SavedProduct[]; total: number }

export function useSavedProducts() {
  const { isAuthenticated } = useAuth();
  return useQuery({
    queryKey: ['saved'],
    queryFn: () => apiGet<SavedList>('/saved'),
    enabled: isAuthenticated,
  });
}

export function useAddSaved() {
  return useMutation({
    mutationFn: (product_id: number) => apiPost<SavedProduct>('/saved', { product_id }),
  });
}

export function useRemoveSaved() {
  return useMutation({
    mutationFn: (product_id: number) => apiDelete(`/saved/${product_id}`),
  });
}

export interface BuildSummary {
  id: number;
  name: string;
  category: string;
  total_price_inr: number | null;
  component_count: number;
  created_at: string;
}

export interface BuildDetail extends BuildSummary {
  notes: string | null;
  components: BuildComponentOut[];
  compatibility_snapshot: Record<string, unknown> | null;
}

export function useBuilds() {
  const { isAuthenticated } = useAuth();
  return useQuery({
    queryKey: ['builds'],
    queryFn: () => apiGet<BuildSummary[]>('/builds'),
    enabled: isAuthenticated,
  });
}

export function useCreateBuild() {
  return useMutation({
    mutationFn: (req: { name: string; category: string; component_ids: number[]; notes?: string }) =>
      apiPost<BuildDetail>('/builds', req),
  });
}

export function useDeleteBuild() {
  return useMutation({ mutationFn: (id: number) => apiDelete(`/builds/${id}`) });
}

export interface UpgradeOption {
  slot: string;
  current_component_id: number;
  current_product_id: number;
  current_brand: string;
  current_model: string;
  current_price_inr: number;
  candidate_component_id: number;
  candidate_product_id: number;
  candidate_brand: string;
  candidate_model: string;
  candidate_price_inr: number;
  extra_cost_inr: number;
  performance_gain: number;
  bottleneck_before: string;
  bottleneck_after: string;
  bottleneck_severity_delta: string;
  impact_per_rupee: number;
  compatibility_status: string;
  rationale: string;
}

export interface UpgradeResponse {
  current_build: { component_count: number; total_price_inr: number; verdict: string; severity: string; summary: string };
  upgrade_budget: number | null;
  options: UpgradeOption[];
  meta: Record<string, unknown>;
}

export function useUpgrade() {
  return useMutation({
    mutationFn: (req: { component_ids?: number[]; build_id?: number; resolution?: string; primary_usage?: string[]; upgrade_budget?: number }) =>
      apiPost<UpgradeResponse>('/upgrade/analyze', req),
  });
}
