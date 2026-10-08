import type { Brand, PrimaryUsage, RamOption, Resolution, StorageOption, UpgradePriority } from '@/types/pcWizard';

export const BUDGET_MIN = 30000;
export const BUDGET_MAX = 500000;
export const BUDGET_STEP = 5000;

export const USAGE_OPTIONS: PrimaryUsage[] = ['Gaming', 'Streaming', 'AI/ML', 'Video Editing', 'Programming', 'Office', 'General'];
export const RESOLUTION_OPTIONS: Resolution[] = ['1080p', '1440p', '4K'];
export const RAM_OPTIONS: RamOption[] = ['16GB', '32GB', '64GB'];
export const STORAGE_OPTIONS: StorageOption[] = ['512GB SSD', '1TB SSD', '2TB SSD', '1TB SSD + 2TB HDD'];
export const UPGRADE_OPTIONS: UpgradePriority[] = ['Low', 'Medium', 'High'];
export const BRAND_OPTIONS: Brand[] = ['AMD', 'Intel', 'NVIDIA', 'ASUS', 'MSI', 'Gigabyte', 'Corsair', 'No preference'];

export const formatINR = (n: number): string =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n);
