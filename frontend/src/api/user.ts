import api from './index';

export interface UserStats {
  observations_count: number;
  species_count: number;
  countries_count: number;
  total_xp: number;
  level: number;
  xp_to_next_level: number;
  impact_score: number;
  streak_days: number;
}

export interface Achievement {
  id: string;
  title: string;
  description: string;
  icon: string;
  unlocked_at: string | null;
  category: string;
  rarity: 'common' | 'uncommon' | 'rare' | 'epic' | 'legendary';
}

export interface ObservationHistory {
  id: string;
  species_name: string;
  species_image: string;
  location: string;
  date: string;
}

export const userApi = {
  getStats: () => api.get<UserStats>('/user/stats'),
  getAchievements: () => api.get<Achievement[]>('/user/achievements'),
  getObservationHistory: (params?: { page?: number; page_size?: number }) => {
    const query = new URLSearchParams();
    if (params) {
      Object.entries(params).forEach(([key, val]) => {
        if (val !== undefined) query.set(key, String(val));
      });
    }
    return api.get<ObservationHistory[]>(`/user/observations?${query.toString()}`);
  },
};

export const mockStats: UserStats = {
  observations_count: 247,
  species_count: 89,
  countries_count: 12,
  total_xp: 15600,
  level: 11,
  xp_to_next_level: 4400,
  impact_score: 8.7,
  streak_days: 23,
};

export const mockAchievements: Achievement[] = [
  { id: 'a1', title: 'First Steps', description: 'Submit your first observation', icon: '🌱', unlocked_at: '2026-01-15T00:00:00Z', category: 'milestone', rarity: 'common' },
  { id: 'a2', title: 'Century Club', description: 'Record 100 observations', icon: '💯', unlocked_at: '2026-04-20T00:00:00Z', category: 'milestone', rarity: 'uncommon' },
  { id: 'a3', title: 'Bird Whisperer', description: 'Identify 50 bird species', icon: '🐦', unlocked_at: '2026-05-10T00:00:00Z', category: 'species', rarity: 'rare' },
  { id: 'a4', title: 'Globe Trotter', description: 'Make observations in 10 countries', icon: '🌍', unlocked_at: null, category: 'exploration', rarity: 'epic' },
  { id: 'a5', title: 'Night Owl', description: 'Submit 10 nocturnal observations', icon: '🦉', unlocked_at: '2026-03-05T00:00:00Z', category: 'special', rarity: 'uncommon' },
  { id: 'a6', title: 'Conservation Hero', description: 'Document 5 endangered species', icon: '🦸', unlocked_at: null, category: 'conservation', rarity: 'legendary' },
  { id: 'a7', title: 'Macro Master', description: 'Photograph 30 insect species', icon: '🦋', unlocked_at: '2026-06-01T00:00:00Z', category: 'species', rarity: 'rare' },
  { id: 'a8', title: 'Deep Diver', description: 'Record 10 marine species', icon: '🐠', unlocked_at: null, category: 'exploration', rarity: 'uncommon' },
];

export const mockHistory: ObservationHistory[] = [
  { id: 'h1', species_name: 'Monarch Butterfly', species_image: '', location: 'Central Park, NYC', date: '2026-06-19' },
  { id: 'h2', species_name: 'Red-tailed Hawk', species_image: '', location: 'Hudson River, NY', date: '2026-06-18' },
  { id: 'h3', species_name: 'Eastern Chipmunk', species_image: '', location: 'Bear Mountain, NY', date: '2026-06-17' },
  { id: 'h4', species_name: 'Common Milkweed', species_image: '', location: 'Prospect Park, Brooklyn', date: '2026-06-16' },
  { id: 'h5', species_name: 'Great Blue Heron', species_image: '', location: 'Jamaica Bay, NY', date: '2026-06-15' },
];
