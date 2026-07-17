import api from './index';

export interface Post {
  id: string;
  user_id: string;
  user_name: string;
  user_avatar: string;
  user_level: number;
  content: string;
  images: string[];
  species_tags: string[];
  location: string;
  likes_count: number;
  comments_count: number;
  shares_count: number;
  isLiked: boolean;
  created_at: string;
}

export interface PostListResponse {
  items: Post[];
  total: number;
  page: number;
  page_size: number;
}

export interface LeaderboardEntry {
  rank: number;
  user_id: string;
  display_name: string;
  avatar_url: string;
  level: number;
  xp: number;
  observations_count: number;
  species_count: number;
}

export interface Mission {
  id: string;
  title: string;
  description: string;
  icon: string;
  target_count: number;
  current_count: number;
  xp_reward: number;
  difficulty: 'easy' | 'medium' | 'hard';
  ends_at: string;
  species_focus: string[];
  participants_count: number;
}

export interface Challenge {
  id: string;
  title: string;
  description: string;
  image_url: string;
  participants_count: number;
  ends_at: string;
  prize: string;
}

export const communityApi = {
  getFeed: (params?: { page?: number; page_size?: number }) => {
    const query = new URLSearchParams();
    if (params) {
      Object.entries(params).forEach(([key, val]) => {
        if (val !== undefined) query.set(key, String(val));
      });
    }
    return api.get<PostListResponse>(`/community/feed?${query.toString()}`);
  },
  createPost: (data: { content: string; images?: string[]; species_tags?: string[] }) =>
    api.post<Post>('/community/posts', data),
  likePost: (id: string) => api.post(`/community/posts/${id}/like`, {}),
  unlikePost: (id: string) => api.delete(`/community/posts/${id}/like`),
  getLeaderboard: (scope: 'global' | 'regional' = 'global') =>
    api.get<LeaderboardEntry[]>(`/community/leaderboard?scope=${scope}`),
  getMissions: () => api.get<Mission[]>('/community/missions'),
  getChallenges: () => api.get<Challenge[]>('/community/challenges'),
};

export const mockPosts: Post[] = [
  {
    id: 'p1',
    user_id: 'u1',
    user_name: 'Elena Rodriguez',
    user_avatar: '',
    user_level: 12,
    content: 'Just spotted an incredible Harpy Eagle in the Darien Gap! The power and majesty of this bird is unmatched. Conservation efforts are making a difference.',
    images: ['https://images.unsplash.com/photo-1611689342806-0f0e93d561e4?w=600'],
    species_tags: ['Harpy Eagle'],
    location: 'Darien Gap, Panama',
    likes_count: 234,
    comments_count: 45,
    shares_count: 12,
    isLiked: false,
    created_at: '2026-06-19T16:00:00Z',
  },
  {
    id: 'p2',
    user_id: 'u2',
    user_name: 'Kenji Tanaka',
    user_avatar: '',
    user_level: 8,
    content: 'The bioluminescent plankton at Vaadhoo Island is a sight to behold. Nature never stops amazing me!',
    images: ['https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600'],
    species_tags: ['Bioluminescent Plankton'],
    location: 'Vaadhoo Island, Maldives',
    likes_count: 189,
    comments_count: 32,
    shares_count: 8,
    isLiked: true,
    created_at: '2026-06-18T20:15:00Z',
  },
];

export const mockLeaderboard: LeaderboardEntry[] = [
  { rank: 1, user_id: 'u1', display_name: 'Elena Rodriguez', avatar_url: '', level: 15, xp: 24500, observations_count: 847, species_count: 312 },
  { rank: 2, user_id: 'u2', display_name: 'Kenji Tanaka', avatar_url: '', level: 14, xp: 22100, observations_count: 723, species_count: 289 },
  { rank: 3, user_id: 'u3', display_name: 'Sarah Chen', avatar_url: '', level: 13, xp: 19800, observations_count: 654, species_count: 267 },
  { rank: 4, user_id: 'u4', display_name: 'Marcus Thompson', avatar_url: '', level: 12, xp: 17200, observations_count: 589, species_count: 234 },
  { rank: 5, user_id: 'u5', display_name: 'Aisha Patel', avatar_url: '', level: 11, xp: 15600, observations_count: 512, species_count: 198 },
];

export const mockMissions: Mission[] = [
  {
    id: 'm1',
    title: 'Forest Guardian',
    description: 'Document 10 different tree species in your local area',
    icon: '🌲',
    target_count: 10,
    current_count: 6,
    xp_reward: 500,
    difficulty: 'medium',
    ends_at: '2026-07-01T00:00:00Z',
    species_focus: ['Trees'],
    participants_count: 1234,
  },
  {
    id: 'm2',
    title: 'Bird Watcher',
    description: 'Identify 20 different bird species',
    icon: '🦅',
    target_count: 20,
    current_count: 14,
    xp_reward: 800,
    difficulty: 'hard',
    ends_at: '2026-07-15T00:00:00Z',
    species_focus: ['Birds'],
    participants_count: 856,
  },
  {
    id: 'm3',
    title: 'Pollinator Patrol',
    description: 'Record 5 pollinator species to help track ecosystem health',
    icon: '🦋',
    target_count: 5,
    current_count: 3,
    xp_reward: 300,
    difficulty: 'easy',
    ends_at: '2026-06-30T00:00:00Z',
    species_focus: ['Insects', 'Pollinators'],
    participants_count: 2341,
  },
];

export const mockChallenges: Challenge[] = [
  {
    id: 'ch1',
    title: 'Global Biodiversity Week',
    description: 'Contribute the most observations during World Biodiversity Day celebrations',
    image_url: '',
    participants_count: 5678,
    ends_at: '2026-06-28T00:00:00Z',
    prize: '5000 XP + Exclusive Badge',
  },
  {
    id: 'ch2',
    title: 'Micro Safari',
    description: 'Document the smallest creatures in your neighborhood',
    image_url: '',
    participants_count: 3421,
    ends_at: '2026-07-05T00:00:00Z',
    prize: '3000 XP + Limited Edition Frame',
  },
];
