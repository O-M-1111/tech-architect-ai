export type PrimaryUsage = 'Gaming' | 'Streaming' | 'AI/ML' | 'Video Editing' | 'Programming' | 'Office' | 'General';
export type Resolution = '1080p' | '1440p' | '4K';
export type RamOption = '16GB' | '32GB' | '64GB';
export type StorageOption = '512GB SSD' | '1TB SSD' | '2TB SSD' | '1TB SSD + 2TB HDD';
export type UpgradePriority = 'Low' | 'Medium' | 'High';
export type Brand = 'AMD' | 'Intel' | 'NVIDIA' | 'ASUS' | 'MSI' | 'Gigabyte' | 'Corsair' | 'No preference';

export interface PCRequirements {
  budget: number;
  primaryUsage: PrimaryUsage[];
  resolution: Resolution;
  ram: RamOption;
  storage: StorageOption;
  upgradePriority: UpgradePriority;
  brands: Brand[];
}

export const defaultPCRRequirements: PCRequirements = {
  budget: 100000,
  primaryUsage: ['Gaming'],
  resolution: '1440p',
  ram: '32GB',
  storage: '1TB SSD',
  upgradePriority: 'High',
  brands: ['No preference'],
};
