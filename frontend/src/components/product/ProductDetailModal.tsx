import { useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { X } from 'lucide-react';
import { apiGet } from '@/services/api';
import { Badge } from '@/components/ui/Badge';
import { Skeleton } from '@/components/ui/Skeleton';

interface ProductDetail {
  id: number;
  brand: string;
  model: string;
  price_inr: number;
  category_slug: string;
  release_year: number | null;
  source: string | null;
  spec: Record<string, unknown>;
}

const HIDDEN_KEYS = new Set(['id', 'product_id', 'pc_component_id', 'scores_json']);

const LABELS: Record<string, string> = {
  soc: 'SoC', cpu: 'CPU', gpu: 'GPU', ram_gb: 'RAM (GB)', ram_type: 'RAM type',
  storage_gb: 'Storage (GB)', display_in: 'Display (in)', resolution: 'Resolution',
  refresh_hz: 'Refresh rate (Hz)', panel: 'Panel', battery_wh: 'Battery (Wh)',
  battery_mah: 'Battery (mAh)', battery_h: 'Battery (hours)', charging_w: 'Charging (W)',
  weight_kg: 'Weight (kg)', weight_g: 'Weight (g)', os: 'OS', ip_rating: 'IP rating',
  has_5g: '5G', dedicated_gpu: 'Dedicated GPU', rear_cam_mp: 'Rear camera (MP)',
  front_cam_mp: 'Front camera (MP)', size_in: 'Size (in)', response_ms: 'Response (ms)',
  brightness_nits: 'Brightness (nits)', hdr: 'HDR', srgb_pct: 'sRGB (%)',
  dci_p3_pct: 'DCI-P3 (%)', adaptive_sync: 'Adaptive sync', ports_json: 'Ports',
  connection: 'Connection', driver_mm: 'Driver (mm)', has_anc: 'ANC', codec: 'Codecs',
  latency_ms: 'Latency (ms)', mic_quality: 'Mic quality (/100)', freq_response: 'Frequency response',
  type: 'Type', layout: 'Layout', switches: 'Switches', hot_swappable: 'Hot-swappable',
  actuation_force_g: 'Actuation force (g)', key_rollover: 'Key rollover',
  connectivity: 'Connectivity', rgb: 'RGB lighting', wrist_rest: 'Wrist rest',
  sensor: 'Sensor', max_dpi: 'Max DPI', polling_hz: 'Polling rate (Hz)', shape: 'Shape',
  buttons: 'Buttons', channels: 'Channels', output_w: 'Output (W)', bluetooth: 'Bluetooth',
  wifi: 'Wi-Fi', aux: 'AUX', optical: 'Optical', hdmi_arc: 'HDMI ARC',
  has_subwoofer: 'Subwoofer', room_size: 'Room size', hdr_formats: 'HDR formats',
  hdmi_2_1: 'HDMI 2.1', vrr: 'VRR', allm: 'ALLM', dolby_vision: 'Dolby Vision',
  dolby_atmos: 'Dolby Atmos', smart_os: 'Smart OS', component_type: 'Component type',
  socket: 'Socket', cores: 'Cores', threads: 'Threads', base_clock_ghz: 'Base clock (GHz)',
  boost_clock_ghz: 'Boost clock (GHz)', tdp_w: 'TDP (W)', vram_gb: 'VRAM (GB)',
  length_mm: 'Length (mm)', recommended_psu_w: 'Recommended PSU (W)',
  perf_1080p: '1080p perf class', perf_1440p: '1440p perf class', perf_4k: '4K perf class',
  chipset: 'Chipset', form_factor: 'Form factor', ram_generation: 'RAM generation',
  ram_slots: 'RAM slots', max_ram_gb: 'Max RAM (GB)', generation: 'Generation',
  capacity_gb: 'Capacity (GB)', speed_mhz: 'Speed (MHz)', modules: 'Modules',
  interface: 'Interface', read_mbps: 'Read (MB/s)', write_mbps: 'Write (MB/s)',
  wattage: 'Wattage (W)', efficiency: 'Efficiency', modular: 'Modularity',
  connectors_json: 'Connectors', form_factor_support: 'Form factor support',
  max_gpu_length_mm: 'Max GPU length (mm)', max_cooler_height_mm: 'Max cooler height (mm)',
  socket_support: 'Socket support', height_mm: 'Height (mm)', tdp_rating_w: 'TDP rating (W)',
};

function fmtValue(v: unknown): string {
  if (v === null || v === undefined || v === '') return '—';
  if (typeof v === 'boolean') return v ? 'Yes' : 'No';
  if (typeof v === 'number') return v.toLocaleString('en-IN');
  const s = String(v);
  if (s.startsWith('{') || s.startsWith('[')) {
    try {
      const obj = JSON.parse(s);
      return Object.entries(obj).map(([k, val]) => `${k}: ${val}`).join(', ');
    } catch {
      return s;
    }
  }
  return s;
}

export function ProductDetailModal({ productId, onClose }: { productId: number | null; onClose: () => void }) {
  const detail = useQuery({
    queryKey: ['product-detail', productId],
    queryFn: () => apiGet<ProductDetail>(`/products/${productId}`),
    enabled: productId !== null,
    staleTime: 300_000,
  });

  useEffect(() => {
    if (productId === null) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [productId, onClose]);

  if (productId === null) return null;

  const d = detail.data;
  const specEntries = d
    ? Object.entries(d.spec).filter(([k, v]) => !HIDDEN_KEYS.has(k) && v !== null && v !== '')
    : [];

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Product details"
    >
      <div
        className="max-h-[85vh] w-full max-w-lg overflow-y-auto rounded-2xl border border-white/10 bg-bg-elevated p-6 shadow-card"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-4">
          <div>
            <div className="text-[11px] font-medium uppercase tracking-wider text-fg-muted">{d?.brand ?? 'Loading'}</div>
            <h2 className="mt-0.5 font-display text-lg font-semibold tracking-tight">{d?.model ?? ''}</h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-white/10 text-fg-muted transition hover:bg-white/5 hover:text-fg-primary"
          >
            <X size={15} />
          </button>
        </div>

        {detail.isPending && <div className="mt-4 space-y-2">{Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-6" />)}</div>}
        {detail.isError && <p className="mt-4 text-sm text-rose-300">Could not load product details.</p>}

        {d && (
          <>
            <div className="mt-3 flex flex-wrap items-center gap-2">
              <Badge tone="accent">{d.category_slug}</Badge>
              {d.release_year && <Badge tone="neutral">{d.release_year}</Badge>}
              <span className="ml-auto font-display text-lg font-semibold">
                ₹{Number(d.price_inr).toLocaleString('en-IN')}
              </span>
            </div>
            <dl className="mt-4 divide-y divide-white/[0.04] text-sm">
              {specEntries.map(([k, v]) => (
                <div key={k} className="flex items-baseline justify-between gap-4 py-1.5">
                  <dt className="shrink-0 text-fg-muted">{LABELS[k] ?? k.replace(/_/g, ' ')}</dt>
                  <dd className="text-right font-medium">{fmtValue(v)}</dd>
                </div>
              ))}
            </dl>
            <p className="mt-4 text-[11px] text-fg-muted">
              Source: {d.source ?? 'catalog'} · Prices are indicative catalog snapshots, not live retailer quotes.
            </p>
          </>
        )}
      </div>
    </div>
  );
}
